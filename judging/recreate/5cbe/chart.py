"""Slopegraph: the gap in average age between men and women by sport, 1976-84 v 2008-16."""

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

ss.enable()

W, H = 1060, 800
XL, XR = 300, 720
SEP, FLOOR = 0.155, 0.04
P1, MID, P2 = "1976-84", "1996-2004", "2008-16"
PERIODS = {P1: [1976, 1980, 1984], MID: [1996, 2000, 2004], P2: [2008, 2012, 2016]}

# ---------- data ----------
raw = pd.read_parquet("data/olympics.parquet")
year_to_period = {y: p for p, ys in PERIODS.items() for y in ys}
d = raw[(raw.season == "Summer") & raw.year.isin(list(year_to_period))]
d = d[(d.sport != "Art Competitions") & ~d.event.str.contains("Beach")]
d = d.drop_duplicates(["year", "id", "sport"]).copy()
d["period"] = d.year.map(year_to_period)
main = d[d.period != MID]
known_all = main.age.notna().mean() * 100

g = d.dropna(subset=["age"]).groupby(["sport", "period", "sex"]).age.agg(["mean", "count", "var"])
t = g.unstack(["period", "sex"])
counts = pd.concat([t[("count", p, s)] for p in (P1, P2) for s in "MF"], axis=1).fillna(0)
t = t[(counts >= 30).all(axis=1)]
known_15 = main[main.sport.isin(t.index)].age.notna().mean() * 100


def gap(p):
    return t[("mean", p, "M")] - t[("mean", p, "F")]


s = pd.DataFrame({"g1": gap(P1), "g2": gap(P2)})
s["change"] = s.g2 - s.g1
s["se"] = np.sqrt(sum(t[("var", p, x)] / t[("count", p, x)] for p in (P1, P2) for x in "MF"))
s["clear"] = s.change.abs() > 1.96 * s.se
s["kind"] = np.where(s.change <= -0.1, "narrowed", np.where(s.change >= 0.1, "widened", "same"))
s = s.reset_index()
s["key"] = s.sport == "Athletics"
s["name"] = s.sport.replace({"Athletics": "Track and field"})
rise = {x: (t[("mean", P2, x)] - t[("mean", P1, x)]).mean() for x in "FM"}

print(s.round(3).to_string())
print("sports", len(s), s.kind.value_counts().to_dict())
print("clear", s[s.clear].kind.value_counts().to_dict())
print("avg gap", s.g1.mean(), gap(MID).mean(), s.g2.mean(), "rise", rise)
print("known age %", known_all, known_15)


# ---------- label positions: least-squares shift with a minimum separation ----------
def spread(values):
    v = np.asarray(values, float)
    order = np.argsort(v, kind="stable")
    offset = np.arange(len(v)) * SEP
    blocks = []
    for x in v[order] - offset:
        blocks.append([x, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            (b, nb), (a, na) = blocks.pop(), blocks.pop()
            blocks.append([(a * na + b * nb) / (na + nb), na + nb])
    fitted = np.concatenate([[m] * n for m, n in blocks])
    out = np.empty(len(v))
    out[order] = np.maximum(fitted, FLOOR) + offset
    return out


s["ly1"], s["ly2"] = spread(s.g1), spread(s.g2)


def num(v):
    return f"{v:.1f}".replace("-0.0", "0.0")


s["t1"] = s["name"] + "  " + s.g1.map(num)
s["t2"] = s.g2.map(num) + "  " + s["name"]
s.loc[s.sport == "Cycling", "t2"] += " (women slightly older)"

# ---------- chart ----------
xs = alt.Scale(domain=[0, W], nice=False, zero=False)
ys = alt.Scale(domain=[0, 6], nice=False)


def X(f="x"):
    return alt.X(f"{f}:Q", scale=xs, axis=None)


def Y(f="y"):
    return alt.Y(f"{f}:Q", scale=ys, axis=None)


def rules(df, **kw):
    return alt.Chart(df).mark_rule(**kw).encode(x=X(), x2="x2:Q", y=Y(), y2="y2:Q")


def text(df, **kw):
    return alt.Chart(df).mark_text(baseline="middle", **kw).encode(x=X(), y=Y(), text="t:N")


grid = pd.DataFrame(
    [{"x": a, "x2": b, "y": y, "y2": y} for y in range(7) for a, b in ((XL, XR), (0, 60))]
)
stations = pd.DataFrame(
    [{"x": XL, "x2": XL, "y": 0, "y2": 6}, {"x": XR, "x2": XR, "y": min(0, s.g2.min()), "y2": 6}]
)
ticks = pd.DataFrame(
    {
        "x": 0,
        "y": [y + 0.08 for y in range(7)],
        "t": ["Same age", "1 year"] + [f"{y} years" for y in range(2, 7)],
    }
)
layers = [
    rules(grid, color=ss.MIST, strokeWidth=1),
    rules(stations, color=ss.SLATE, strokeWidth=1),
    text(ticks, align="left", color=ss.SLATE, fontSize=12),
]

leaders = pd.concat(
    [
        pd.DataFrame({"x": XL - 8, "x2": XL - 28, "y": s.g1, "y2": s.ly1}),
        pd.DataFrame({"x": XR + 8, "x2": XR + 28, "y": s.g2, "y2": s.ly2}),
    ]
)
layers.append(rules(leaders, color=ss.SLATE, strokeWidth=1, opacity=0.4))

narrowed = s.kind == "narrowed"
styles = [
    (s[~narrowed], ss.SLATE, 2, 0.6, 60, ss.SLATE, 13, "normal"),
    (s[narrowed & ~s.key], ss.PINE, 2, 0.45, 60, ss.INK, 13, "normal"),
    (s[s.key], ss.PINE, 6, 1, 180, ss.PINE, 16, "bold"),
]
for sub, color, width, opacity, size, label, fs, weight in styles:
    seg = pd.DataFrame({"x": XL, "x2": XR, "y": sub.g1, "y2": sub.g2})
    dots = pd.concat(
        [pd.DataFrame({"x": XL, "y": sub.g1}), pd.DataFrame({"x": XR, "y": sub.g2})]
    )
    left = pd.DataFrame({"x": XL - 33, "y": sub.ly1, "t": sub.t1})
    right = pd.DataFrame({"x": XR + 33, "y": sub.ly2, "t": sub.t2})
    layers += [
        rules(seg, color=color, strokeWidth=width, opacity=opacity),
        alt.Chart(dots)
        .mark_point(filled=True, color=color, size=size, opacity=1)
        .encode(x=X(), y=Y()),
        text(left, align="right", color=label, fontSize=fs, fontWeight=weight),
        text(right, align="left", color=label, fontSize=fs, fontWeight=weight),
    ]

bold = pd.DataFrame(
    {
        "x": 745,
        "y": [3.18, 3.0],
        "t": [
            "Average of these 15 sports:",
            f"{s.g1.mean():.1f} years, then {s.g2.mean():.1f}",
        ],
    }
)
plain = pd.DataFrame(
    {
        "x": 745,
        "y": [2.78, 2.63, 2.41, 2.26],
        "t": [
            "The drop came early: the average was already",
            f"{gap(MID).mean():.1f} in 1996-2004 and has barely moved since.",
            "In these sports women's average age rose",
            f"{rise['F']:.1f} years, men's {rise['M']:.1f}.",
        ],
    }
)
layers += [
    text(bold, align="left", color=ss.INK, fontSize=17, fontWeight="bold"),
    text(plain, align="left", color=ss.SLATE, fontSize=14),
]
panel = alt.layer(*layers).properties(width=W, height=H)

heads = pd.DataFrame({"x": [XL, XR], "t": [P1, P2]})
strip = (
    alt.Chart(heads)
    .mark_text(baseline="middle", align="center", color=ss.INK, fontSize=18, fontWeight="bold")
    .encode(x=X(), y=alt.value(15), text="t:N")
    .properties(width=W, height=30)
)

chart = ss.finish(
    alt.vconcat(strip, panel, spacing=4),
    title=[
        "The age gap between men and women narrowed in 12 of 15",
        "Olympic sports, almost vanishing in track and field",
    ],
    subtitle=[
        "How many years younger the average woman was than the average man in the same sport.",
        "Green lines: the gap narrowed. Grey lines: it did not. "
        "Each period pools three Summer Games.",
    ],
    note=[
        "The 15 sports with at least 30 men and 30 women of known age in both periods. "
        "Each athlete counts once per Games and sport. Beach volleyball is left out.",
        "7 of the 12 falls are larger than chance would explain (95% level); neither of the 2 "
        "rises is. Changes under 0.1 years count as none. Age is known for 99.3% of entrants.",
        "Starts at 1976-84, the earliest three Games in a row in which all 15 sports qualify. "
        "Averages give every sport equal weight.",
        "Stops at 2016 because the 2020 and 2024 records list some team coaches as competitors, "
        "which inflates men's ages.",
    ],
)
ss.save(chart, "judging/recreate/5cbe")
