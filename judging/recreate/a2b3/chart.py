"""Diverging stacked bars: medals in shorter and taller people's events, by nation."""

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

W, H = 1190, 1287
ROW, BAR, Y0, GAP = 19, 15, 112, 46

# ---------------------------------------------------------------- data
raw = pd.read_parquet("data/olympics.parquet").drop_duplicates()
raw = raw[(raw.season == "Summer") & raw.year.between(1960, 2016)]
noc = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False).set_index("noc")


def analyse(d):
    """One row per nation with 25+ medals: height gap and medal counts by category."""
    known = d.dropna(subset=["height"])
    mean = known.drop_duplicates(["games", "sex", "id"]).groupby(["games", "sex"]).height.mean()
    m = known.join(mean.rename("avg"), on=["games", "sex"])
    m["dev"] = m.height - m.avg
    ev = m.groupby(["games", "event"]).dev.agg(["mean", "size", "sum"])
    ev = ev[ev["size"] >= 8].rename(columns={"mean": "ev_dev", "size": "n", "sum": "s"})
    m = m.join(ev, on=["games", "event"], how="inner")
    own = m.groupby(["games", "event", "noc"]).dev.agg(own_n="size", own_s="sum")
    m = m.join(own, on=["games", "event", "noc"])
    m = m[m.n > m.own_n]
    m["gap"] = m.dev - (m.s - m.own_s) / (m.n - m.own_n)
    gap = m.groupby("noc").gap.mean()

    md = d.dropna(subset=["medal"]).drop_duplicates(["games", "event", "noc", "medal"])
    md = md.join(ev[["ev_dev"]], on=["games", "event"], how="inner")
    e = md.ev_dev
    md["cat"] = np.select([e < -5, e <= 0, e < 5], ["much_shorter", "shorter", "taller"], "much_taller")
    t = pd.crosstab(md.noc, md.cat)
    t = t.reindex(columns=["much_shorter", "shorter", "taller", "much_taller"], fill_value=0)
    t["total"] = t.sum(axis=1)
    t = t[t.total >= 25].join(gap)
    t["tall_share"] = (t.taller + t.much_taller) / t.total
    return t, md


t, md = analyse(raw)
t = t.sort_values("gap").reset_index()
t["name"] = t.noc.map(noc["name"])
t["group"] = np.arange(len(t)) // 19
t["y"] = Y0 + ROW * np.arange(len(t)) + GAP * t.group
t["gap_label"] = [("+" if g > 0 else "\u2212") + f"{abs(g):.1f}" for g in t.gap]

# ---------------------------------------------------------------- checks against the prompt
grp = t.groupby("group")[["taller", "much_taller", "total"]].sum()
grp["tall"] = grp.taller + grp.much_taller
grp["pct"] = 100 * grp.tall / grp.total
print(len(t), grp.to_string())
print(t[["name", "gap_label", "tall_share"]].to_string())


def corr(x):
    return round(x.gap.corr(x.tall_share), 3)


WEIGHT = ["Boxing", "Judo", "Wrestling", "Weightlifting", "Taekwondo"]
print("all", corr(t), "ex Asia", corr(t[t.noc.map(noc["continent"]) != "Asia"]))
print("no weight classes", corr(analyse(raw[~raw.sport.isin(WEIGHT)])[0]))
print("men", corr(analyse(raw[raw.sex == "M"])[0]), "women", corr(analyse(raw[raw.sex == "F"])[0]))

# ---------------------------------------------------------------- segments
COLOURS = {
    "much_shorter": (ss.INK, 1),
    "shorter": (ss.SLATE, 0.45),
    "taller": (ss.SKY, 0.70),
    "much_taller": (ss.BLUE, 1),
}
share = {c: 100 * t[c] / t.total for c in COLOURS}
edges = {
    "shorter": (-share["shorter"], 0 * share["shorter"]),
    "much_shorter": (-share["shorter"] - share["much_shorter"], -share["shorter"]),
    "taller": (0 * share["taller"], share["taller"]),
    "much_taller": (share["taller"], share["taller"] + share["much_taller"]),
}
seg = pd.concat(
    pd.DataFrame({"cat": c, "x0": a, "x1": b, "y0": t.y - BAR / 2, "y1": t.y + BAR / 2})
    for c, (a, b) in edges.items()
)
seg = seg[seg.x1 > seg.x0]

# ---------------------------------------------------------------- chart
ss.enable()
XS = alt.Scale(domain=[-100, 100], range=[290, 890], nice=False, zero=True)
YS = alt.Scale(domain=[0, H], range=[0, H], nice=False)
axis = alt.Axis(
    values=[-100, -50, 0, 50, 100],
    labelExpr="abs(datum.value) + '%'",
    title="Share of the nation's medals",
    grid=False,
    orient="bottom",
)


def Y(field):
    return alt.Y(f"{field}:Q", scale=YS, axis=None)


def text(rows, size, colour, weight="normal", align="left"):
    """Text at pixel positions; rows are (x, y, string) and x is shared by the layer."""
    out = []
    df = pd.DataFrame(rows, columns=["px", "y", "label"])
    for px, d in df.groupby("px"):
        out.append(
            alt.Chart(d)
            .mark_text(align=align, baseline="middle", fontSize=size, color=colour, fontWeight=weight)
            .encode(x=alt.value(int(px)), y=Y("y"), text="label:N")
        )
    return out


def rule(xs, colour, width):
    d = pd.DataFrame({"x": xs, "y0": 76, "y1": H})
    return (
        alt.Chart(d)
        .mark_rule(color=colour, strokeWidth=width)
        .encode(x=alt.X("x:Q", scale=XS, axis=axis), y=Y("y0"), y2="y1:Q")
    )


def rects(d, colour, opacity):
    return (
        alt.Chart(d)
        .mark_rect(color=colour, opacity=opacity)
        .encode(x=alt.X("x0:Q", scale=XS, axis=axis), x2="x1:Q", y=Y("y0"), y2="y1:Q")
    )


layers = [rule([-100, -50, 50, 100], ss.MIST, 1), rects(seg, ss.WHITE, 1)]
layers += [rects(seg[seg.cat == c], col, op) for c, (col, op) in COLOURS.items()]
layers.append(rule([0], ss.INK, 1.5))

# Row labels
layers += text([(0, y, n) for y, n in zip(t.y, t.name)], 12, ss.INK)
layers += text([(262, y, g) for y, g in zip(t.y, t.gap_label)], 12, ss.SLATE, align="right")

# Header
layers += text([(576, 14, "Medals in shorter people's events")], 14, ss.INK, "bold", "right")
layers += text([(604, 14, "Medals in taller people's events")], 14, ss.BLUE, "bold")
layers += text([(262, 14, "Height against"), (262, 31, "rivals, cm")], 12, ss.SLATE, align="right")
SWATCHES = [
    (300, "much_shorter", "5 cm or more shorter"),
    (460, "shorter", "up to 5 cm shorter"),
    (610, "taller", "up to 5 cm taller"),
    (745, "much_taller", "5 cm or more taller"),
]
for px, c, label in SWATCHES:
    col, op = COLOURS[c]
    layers.append(
        alt.Chart(pd.DataFrame({"y": [38]}))
        .mark_square(color=col, opacity=op, size=130)
        .encode(x=alt.value(px), y=Y("y"))
    )
    layers += text([(px + 11, 38, label)], 12, ss.SLATE)

# Groups
HEADS = [
    "The 19 shortest against rivals",
    "The 19 in the middle",
    "The 19 tallest against rivals",
]
md = md.merge(t[["noc", "group"]], on="noc")
for g, head in enumerate(HEADS):
    y = int(t[t.group == g].y.min())
    r = grp.loc[g]
    top = md[md.group == g].sport.replace("Athletics", "Track and field").value_counts().head(3)
    layers += text([(0, y - 26, head)], 14, ss.INK, "bold")
    layers += text([(930, y + 26, f"{r.pct:.0f}%")], 46, ss.BLUE, "bold")
    lines = [
        "of these 19 nations' medals",
        "came in taller people's events",
        f"({int(r.tall):,} of {int(r.total):,})",
        "",
        "Top sports by medals",
        *[f"{s} ({n})" for s, n in top.items()],
    ]
    print(lines)
    rows = [(930, y + 62 + 18 * i, s) for i, s in enumerate(lines) if s]
    layers += text(rows, 13, ss.SLATE)

chart = alt.layer(*layers).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=[
        "The 19 nations tallest for their events win 53% of their medals",
        "in tall people's events; the 19 shortest, 26%",
    ],
    subtitle=[
        "Summer Olympics 1960-2016: the 57 nations with 25 or more medals, ordered by how their "
        "athletes' height compares with rivals in the same event.",
        "An event is a taller people's event if its competitors stand above the average for all "
        "athletes of their sex at those Games.",
    ],
    note=[
        "One medal per event and medal colour. Height is known for 96% of athletes. Teams appear "
        "as they competed; Germany is 1960-64 and 1992-2016.",
        "Correlation of height gap and taller-event share: 0.76 for all 57; 0.64 outside Asia; "
        "0.54 without sports that have weight classes; men 0.70, women 0.30.",
        "A pattern, not proof of cause: funding and tradition also shape which sports a nation "
        "wins.",
    ],
)
ss.save(chart, "judging/recreate/a2b3")
