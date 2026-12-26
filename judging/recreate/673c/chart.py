"""Butterfly chart: medal strength missing from the 1980 and 1984 Summer Games."""

import altair as alt
import pandas as pd

from src import slipstream as ss

ss.enable()

W, H = 1094, 794
COL = 184  # central name column
SCALE = 500  # px per 100%
PITCH, BAR, TOTAL_BAR = 29, 19, 34
YEARS = [1976, 1980, 1984, 1988]

# ---------- data ----------
o = pd.read_parquet("data/olympics.parquet")
o = o[(o.season == "Summer") & o.year.isin(YEARS)]
nocs = {y: set(o.loc[o.year == y, "noc"].dropna()) for y in YEARS}
sports = set.intersection(*(set(o.loc[o.year == y, "sport"]) for y in YEARS))
m = o[o.year.isin([1976, 1988]) & o.medal.notna() & o.sport.isin(sports)]
m = m.drop_duplicates(["year", "event", "noc", "medal"]).copy()
m["moscow"] = ~m.noc.isin(nocs[1980])
m["la"] = ~m.noc.isin(nocs[1984])

t = m.groupby("sport").agg(n=("medal", "size"), moscow=("moscow", "mean"), la=("la", "mean"))
t = t.reset_index()
t["gap"] = (t.la - t.moscow).round(9)  # so exact ties are not split by float noise
t = t.sort_values(["gap", "n"], ascending=[False, False]).reset_index(drop=True)
print(len(sports), len(m), m.moscow.mean(), m.la.mean())
print(m.groupby("year")[["moscow", "la"]].mean())
print({y: len(nocs[y]) for y in YEARS})
print(t.to_string())

# ---------- layout ----------
RENAME = {
    "Athletics": "Track and field",
    "Hockey": "Field hockey",
    "Modern Pentathlon": "Modern pentathlon",
    "Water Polo": "Water polo",
}
XL = 418  # inner edge of the Moscow side
XR = XL + COL
XC = XL + COL / 2
TOP = H - PITCH * len(t)  # top of the first sport row
TOTAL_Y = 72

rows = [("All sports", m.moscow.mean(), m.la.mean(), TOTAL_Y, TOTAL_BAR, True)]
for i, r in t.iterrows():
    y = TOP + PITCH * (i + 0.5)
    rows.append((RENAME.get(r.sport, r.sport), r.moscow, r.la, y, BAR, False))

bars, labels, names = [], [], []
for name, mos, la, y, h, total in rows:
    names.append({"x": XC, "y": y, "text": name, "total": total})
    for side, v, other in (("Moscow", mos, la), ("Los Angeles", la, mos)):
        left = side == "Moscow"
        edge = XL - v * SCALE if left else XR + v * SCALE
        longer = v >= other
        bars.append(
            {
                "x": min(edge, XL) if left else XR,
                "x2": XL if left else edge,
                "y": y - h / 2,
                "y2": y + h / 2,
                "side": side,
                "op": 1.0 if longer else 0.3,
            }
        )
        labels.append(
            {
                "x": edge + (-6 if left else 6),
                "y": y,
                "text": f"{v * 100:.0f}%",
                "side": side,
                "longer": longer,
                "total": total,
            }
        )
bars, labels, names = pd.DataFrame(bars), pd.DataFrame(labels), pd.DataFrame(names)

X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False, zero=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False, zero=False), axis=None)
HUE = {"Moscow": ss.INK, "Los Angeles": ss.BLUE}


def text(df, **mark):
    return alt.Chart(df).mark_text(**{"baseline": "middle", **mark}).encode(x=X, y=Y, text="text:N")


def one(x, y, s, **mark):
    return text(pd.DataFrame([{"x": x, "y": y, "text": s}]), **mark)


layers = [
    alt.Chart(bars)
    .mark_rect()
    .encode(
        x=X,
        x2="x2:Q",
        y=Y,
        y2="y2:Q",
        color=alt.Color("side:N", scale=ss.fixed(HUE), legend=None),
        opacity=alt.Opacity("op:Q", scale=None, legend=None),
    )
]

zero = pd.DataFrame(
    [
        {"x": x, "y": a, "y2": b}
        for x in (XL, XR)
        for a, b in ((TOTAL_Y - TOTAL_BAR / 2 - 4, TOTAL_Y + TOTAL_BAR / 2 + 4), (TOP, H))
    ]
)
layers.append(
    alt.Chart(zero).mark_rule(color=ss.SLATE, strokeWidth=1).encode(x=X, y=Y, y2="y2:Q")
)

for side, align in (("Moscow", "right"), ("Los Angeles", "left")):
    d = labels[labels.side == side]
    s = d[~d.total]
    layers += [
        text(d[d.total], align=align, fontSize=26, fontWeight="bold", color=HUE[side]),
        text(s[s.longer], align=align, fontSize=13, fontWeight="bold", color=HUE[side]),
        text(s[~s.longer], align=align, fontSize=13, color=ss.SLATE),
    ]

layers += [
    text(names[names.total], align="center", fontSize=17, fontWeight="bold", color=ss.INK),
    text(names[~names.total], align="center", fontSize=13, color=ss.INK),
]

counts = pd.DataFrame(
    {"x": W, "y": [TOP + PITCH * (i + 0.5) for i in range(len(t))], "text": t.n.astype(str)}
)
layers += [
    text(counts, align="right", fontSize=12, color=ss.SLATE),
    one(W, TOP - 8, "Medals counted", align="right", fontSize=12, color=ss.SLATE),
    one(XL, 10, "Missing from Moscow 1980", align="right", fontSize=17, fontWeight="bold"),
    one(
        XL,
        32,
        "80 nations came; the United States led the boycott",
        align="right",
        fontSize=13,
        color=ss.SLATE,
    ),
    one(
        XR,
        10,
        "Missing from Los Angeles 1984",
        align="left",
        fontSize=17,
        fontWeight="bold",
        color=ss.BLUE,
    ),
    one(
        XR,
        32,
        "140 nations came; the Soviet Union led the boycott",
        align="left",
        fontSize=13,
        color=ss.SLATE,
    ),
]

chart = alt.layer(*layers).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=[
        "The smaller Olympic boycott hurt more: nations missing in 1984",
        "normally won 47% of medals, those missing in 1980, 31%",
    ],
    subtitle=[
        "Share of medals at the 1976 and 1988 Summer Games, just before and after the boycotts, "
        "won by nations that sent no athletes in 1980 or in 1984.",
        "The boycott that cost each sport more is in solid colour. "
        "Sorted by the gap between the two.",
    ],
    note=[
        "The order holds at either Games: 51% against 30% of 1976 medals, 44% against 32% of "
        "1988 medals. A team medal counts once.",
        "Absent means no athletes entered, whatever the reason. China, absent in 1980, did not "
        "compete in 1976. Cuba skipped 1988 and most African nations skipped 1976, so their "
        "strength is understated.",
        "West and East Germany are counted separately. Only sports held at all four Games, "
        "1976-1988, are included, so tennis, table tennis and synchronized swimming are left out.",
    ],
)
ss.save(chart, "judging/recreate/673c")
