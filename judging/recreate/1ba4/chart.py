"""Height lineup: 19 human figures as tall as the average athlete of their group."""

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

ss.enable()
alt.data_transformers.disable_max_rows()

W, H, N = 1480, 616, 19
SLOT, PX = W / N, 2

# ---------- data ----------
o = pd.read_parquet("data/olympics.parquet")
o = o[o.year.between(2000, 2016) & o.height.notna()]
by_sport = o.groupby(["id", "sex", "sport"], as_index=False)[["height", "weight"]].mean()
by_person = o.groupby(["id", "sex"], as_index=False)[["height", "weight"]].mean()

wb = by_sport[(by_sport.sex == "F") & (by_sport.sport == "Basketball")]
her = wb.height.mean()
men = by_sport[by_sport.sex == "M"].assign(below=lambda d: d.height < her)
g = (
    men.groupby("sport")
    .agg(n=("id", "size"), h=("height", "mean"), w=("weight", "mean"), pct=("below", "mean"))
    .reset_index()
)
all_m, all_w = by_person[by_person.sex == "M"], by_person[by_person.sex == "F"]
print("her", her, len(wb), "men", len(all_m), (all_m.height < her).mean())
print("sports", len(g), (g.h < her).sum(), "all women", all_w.height.mean(), all_m.height.mean())
g = g[g.n >= 500].copy()
g["kind"] = np.where(g.h < her, "men_below", "men_above")
g["label"] = g.sport.str.capitalize()
women = pd.DataFrame(
    [
        dict(sport="wb", h=her, w=wb.weight.mean(), kind="wb", label="Women's\nbasketball"),
        dict(
            sport="aw",
            h=all_w.height.mean(),
            w=all_w.weight.mean(),
            kind="aw",
            label="All women\nOlympians",
        ),
    ]
)
g = pd.concat([g, women]).sort_values("h", kind="stable").reset_index(drop=True)
g["x"] = g.index + 0.5
g["pct_label"] = [f"{100 * p:.0f}%" if pd.notna(p) else "" for p in g.pct]
g["num"] = g.h.round().astype(int).astype(str)
g["chest"] = 0.76 * g.h
print(g[["label", "n", "h", "w", "pct_label", "kind"]].to_string())

# ---------- figures ----------
BODY = [
    (0, 0.47), (0.05, 0.47), (0.08, 0.40), (0.10, 0.20), (0.10, 0.05), (0.08, 0), (0.08, 0),
    (0.50, 0), (0.58, 0), (0.57, 0.02), (0.46, 0.045), (0.42, 0.08),
    (0.50, 0.19), (0.48, 0.28), (0.60, 0.40), (0.63, 0.49),
    (0.57, 0.60), (0.63, 0.695), (0.67, 0.695), (0.73, 0.62), (0.76, 0.50), (0.72, 0.44),
    (0.74, 0.395), (0.84, 0.378), (0.95, 0.395), (0.97, 0.45),
    (0.95, 0.51), (1.0, 0.61), (1.0, 0.71), (1.0, 0.79), (0.88, 0.825), (0.62, 0.838),
]  # fmt: skip
NECK = [(0.031, 0.848), (0.027, 0.865), (0.028, 0.880)]
ang = np.radians(np.arange(-32, 89, 12))
HEAD = list(zip(0.048 * np.cos(ang), 0.935 + 0.065 * np.sin(ang)))


def figure(h, half):
    """Closed outline (x offsets in x units, y in cm) for mean height h and body half width."""
    k = h * PX / SLOT
    right = np.array([(u * half, v) for u, v in BODY] + [(s * k, v) for s, v in NECK + HEAD])
    left = right[::-1] * [-1, 1]
    p = np.vstack([right, left[:-1]])  # the crotch point on the axis is not repeated
    for _ in range(4):
        q = np.roll(p, -1, axis=0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], axis=1).reshape(-1, 2)
    y = (p[:, 1] - p[:, 1].min()) / np.ptp(p[:, 1]) * h
    return p[:, 0], y


def area(h, half):
    x, y = figure(h, half)
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


big = g.loc[g.w.idxmax()]
per_kg = area(big.h, 0.465) / big.w
parts = []
for r in g.itertuples():
    a1, a2 = area(r.h, 0.3), area(r.h, 0.5)
    half = 0.3 + (per_kg * r.w - a1) * 0.2 / (a2 - a1)
    x, y = figure(r.h, half)
    parts.append(pd.DataFrame(dict(g=r.sport, kind=r.kind, i=range(len(x)), x=x + r.x, y=y)))
poly = pd.concat(parts)
print("heaviest", big.label, "points", len(poly))

# ---------- layers ----------
X = alt.X("x:Q", scale=alt.Scale(domain=[0, N], nice=False), axis=None)
Y = alt.Y(
    "y:Q",
    scale=alt.Scale(domain=[-46, 262], nice=False),
    axis=alt.Axis(values=[0, 50, 100, 150, 200], labelExpr="datum.value + ' cm'", title=None),
)


def body(kind, color, opacity=1.0):
    return (
        alt.Chart(poly[poly.kind.isin(kind)])
        .mark_line(filled=True, fill=color, strokeWidth=0, opacity=opacity)
        .encode(x=X, y=Y, detail="g:N", order="i:Q")
    )


def text(rows, color, size, weight="normal", align="center", line=18):
    return (
        alt.Chart(pd.DataFrame(rows, columns=["x", "y", "t"]))
        .mark_text(
            color=color, fontSize=size, fontWeight=weight, align=align,
            baseline="middle", lineBreak="\n", lineHeight=line,
        )
        .encode(x=X, y=Y, text="t:N")
    )  # fmt: skip


def rows(mask, ycol, tcol):
    d = g[mask]
    ys = d[ycol] if isinstance(ycol, str) else [ycol] * len(d)
    return list(zip(d.x, ys, d[tcol]))


strong = g.kind.isin(["men_below", "wb"])
is_men = g.kind.str.startswith("men")
cx = g.loc[g.kind == "wb", "x"].iloc[0]

level = (
    alt.Chart(pd.DataFrame({"y": [her]}))
    .mark_rule(color=ss.PINE, strokeWidth=1.5, strokeDash=[6, 4])
    .encode(y=Y)
)
leader = (
    alt.Chart(pd.DataFrame({"x": [cx], "y": [her + 3], "y2": [258]}))
    .mark_rule(color=ss.PINE, strokeWidth=1)
    .encode(x=X, y=Y, y2="y2:Q")
)

chart = alt.layer(
    body(["men_above", "aw"], ss.WHITE),
    body(["men_below"], ss.BLUE),
    body(["men_above"], ss.BLUE, 0.35),
    body(["wb"], ss.PINE),
    body(["aw"], ss.PINE, 0.45),
    level,
    leader,
    text(rows(strong, "chest", "num"), ss.WHITE, 18, "bold"),
    text(rows(~strong, "chest", "num"), ss.INK, 18, "bold"),
    text(rows(is_men, -8.5, "label"), ss.INK, 12.5, "bold", line=15),
    text(rows(~is_men, -8.5, "label"), ss.PINE, 12.5, "bold", line=15),
    text(
        [(0.05, -28, "Share of men in each sport who are shorter than the average woman in basketball")],
        ss.SLATE, 13, "bold", "left",
    ),
    text(rows(is_men, -38, "pct_label"), ss.SLATE, 14),
    text([(0.05, 254, "At the extreme, sport can matter as much as sex")], ss.INK, 17, "bold", "left"),
    text(
        [(0.05, 242, "Basketball has the tallest average of any women's sport:\n"
          "13 cm above the average woman Olympian.\nMen average 12 cm more than women.")],
        ss.SLATE, 14, "normal", "left",
    ),
    text([(cx - 0.1, 254, "The average woman in Olympic basketball")], ss.PINE, 17, "bold", "right"),
    text(
        [(cx - 0.1, 242, "183 cm: taller than the average man in 11 of these 17 sports,\n"
          "and in 35 of all 46 men's sports")],
        ss.SLATE, 14, "normal", "right",
    ),
).properties(width=W, height=H)  # fmt: skip

chart = ss.finish(
    chart,
    title="The average woman in Olympic basketball is taller than 55% of Olympic men",
    subtitle=[
        "Average height in cm, Summer and Winter Games 2000-2016. Blue: men in the 17 sports with at "
        "least 500 male athletes, shortest to tallest. Green: women.",
        "Dark blue: shorter than the average woman in basketball. Pale blue: taller. Figure height "
        "shows average height; figure area shows average weight.",
    ],
    note=[
        "The 55% covers 26,172 men across all sports, each counted once; 98% of male athletes have a "
        "recorded height. Women's basketball: 543 players, average 182.8 cm.",
        "Heights are recorded in whole centimetres. Counting men listed at exactly 183 cm as shorter "
        "would make it 60%. Stops at 2016 because few heights are recorded after that.",
    ],
)
ss.save(chart, "judging/recreate/1ba4")
