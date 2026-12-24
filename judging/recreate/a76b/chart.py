import altair as alt
import pandas as pd

from src import slipstream as ss

ss.enable()

# ---------- data ----------
df = pd.read_parquet("data/olympics.parquet")
df = df[
    (df.season == "Summer") & df.year.between(1960, 1988) & (df.sport != "Art Competitions")
].drop_duplicates()
df = df[~df.event.str.contains("Mixed")]
ev = (
    df.groupby(["year", "sport", "event"])
    .agg(
        entrants=("id", "nunique"),
        medals=("medal", "count"),
        nations=("noc", "nunique"),
        sex=("sex", "first"),
    )
    .reset_index()
)
ev = ev[ev.medals <= 5]
g = ev.groupby(["sport", "sex"])[["entrants", "medals"]].sum().reset_index()
g["odds"] = 100 * g.medals / g.entrants
both = g.groupby("sport").sex.nunique().loc[lambda s: s == 2].index.tolist()


def pooled(d):
    s = d.groupby("sex")[["entrants", "medals"]].sum()
    return (100 * s.medals / s.entrants).to_dict()


p12, p20 = pooled(g[g.sport.isin(both)]), pooled(g)
print(g.to_string())
print(len(both), g.sport.nunique(), p12, p20)
print(g.groupby("sex")[["entrants", "medals"]].sum())
print(ev[ev.sport.isin(both)].groupby("sex")[["entrants", "nations"]].mean())

# ---------- shared ----------
H, WL, WR = 690, 960, 330
YS = alt.Scale(type="linear", domain=[0, 25], nice=False)
XS = alt.Scale(type="sqrt", domain=[0, 7500], nice=False)
XR = alt.Scale(domain=[0, 1], nice=False)
GRID = [0, 5, 10, 15, 20, 25]


def y_enc(labels):
    return alt.Y(
        "y:Q", scale=YS, axis=alt.Axis(values=GRID, title=None, labels=labels, grid=True)
    )


X_LEFT = alt.X(
    "x:Q",
    scale=XS,
    axis=alt.Axis(
        values=[0, 100, 500, 1000, 2500, 5000, 7500],
        labelExpr="format(datum.value, ',.0f')",
        grid=False,
        title="Entries in individual events, 1960-1988 (square-root scale)",
    ),
)
X_RIGHT = alt.X("x:Q", scale=XR, axis=None)


def trail(rows, x, y, wmax):
    return (
        alt.Chart(pd.DataFrame(rows))
        .mark_trail(color=ss.PINE, opacity=0.35)
        .encode(
            x=x,
            y=y,
            detail="c:N",
            order="k:Q",
            size=alt.Size("w:Q", scale=alt.Scale(domain=[0, wmax], range=[0, wmax]), legend=None),
        )
    )


def dots(rows, x, y, color, size):
    return (
        alt.Chart(pd.DataFrame(rows))
        .mark_point(filled=True, color=color, size=size, opacity=1)
        .encode(x=x, y=y)
    )


def text(px, py, s, x, y, color=ss.INK, size=13, bold=True, align="left", dx=0, dy=0, base="middle"):
    return (
        alt.Chart(pd.DataFrame([{"x": px, "y": py, "t": s}]))
        .mark_text(
            color=color,
            fontSize=size,
            fontWeight="bold" if bold else "normal",
            align=align,
            baseline=base,
            dx=dx,
            dy=dy,
        )
        .encode(x=x, y=y, text="t:N")
    )


# ---------- left panel ----------
YL = y_enc(True)
men = g[g.sex == "M"].set_index("sport")
women = g[g.sex == "F"].set_index("sport")
tr, md, wd = [], [], []
for s in both:
    m = {"x": men.entrants[s], "y": men.odds[s]}
    w = {"x": women.entrants[s], "y": women.odds[s]}
    tr += [{"c": s, "k": 0, "w": 1.5, **m}, {"c": s, "k": 1, "w": 13.0, **w}]
    md.append(m)
    wd.append(w)

ABOVE = {"align": "center", "dy": -17}
LEFT = {"align": "right", "dx": -13}
UPRIGHT = {"align": "left", "dx": 9, "dy": -11}
PLACE = {
    "Athletics": ("Track and field", ABOVE),
    "Cycling": ("Cycling", ABOVE),
    "Diving": ("Diving", ABOVE),
    "Tennis": ("Tennis", LEFT),
    "Table Tennis": ("Table tennis", LEFT),
    "Gymnastics": ("Gymnastics", LEFT),
    "Swimming": ("Swimming", LEFT),
    "Rowing": ("Rowing", UPRIGHT),
    "Canoeing": ("Canoeing", UPRIGHT),
    "Shooting": ("Shooting", UPRIGHT),
    "Archery": ("Archery", {"align": "right", "dx": -9, "dy": 11}),
    "Fencing": ("Fencing", {"align": "center", "dy": 18}),
}
left = [trail(tr, X_LEFT, YL, 13), dots(md, X_LEFT, YL, ss.BLUE, 60), dots(wd, X_LEFT, YL, ss.PINE, 210)]
for s, (name, kw) in PLACE.items():
    left.append(text(women.entrants[s], women.odds[s], name, X_LEFT, YL, **kw))

four = ["Boxing", "Judo", "Weightlifting", "Wrestling"]
left.append(
    dots([{"x": men.entrants[s], "y": men.odds[s]} for s in four], X_LEFT, YL, ss.BLUE, 150)
)
for s in four:
    kw = {"align": "center", "dy": -16} if s == "Judo" else {"dx": 12}
    left.append(text(men.entrants[s], men.odds[s], s, X_LEFT, YL, color=ss.BLUE, **kw))

f = men.loc[four]
print("four", 100 * f.medals.sum() / f.entrants.sum(), f.medals.sum() / men.medals.sum())
left += [
    text(1000, 18.9, "Closed to women until 1992 or later", X_LEFT, YL, color=ss.BLUE, size=16),
    text(1000, 18.0, "These four sports gave men 15 medals per 100", X_LEFT, YL, color=ss.SLATE, bold=False),
    text(1000, 17.3, "entries, and 45% of their individual medals", X_LEFT, YL, color=ss.SLATE, bold=False),
]

# key
ky = 23.2
left += [
    text(600, 24.2, "How to read a comet", X_LEFT, YL),
    trail(
        [{"c": "k", "k": 0, "w": 1.5, "x": 810, "y": ky}, {"c": "k", "k": 1, "w": 13.0, "x": 1330, "y": ky}],
        X_LEFT, YL, 13,
    ),
    dots([{"x": 810, "y": ky}], X_LEFT, YL, ss.BLUE, 60),
    dots([{"x": 1330, "y": ky}], X_LEFT, YL, ss.PINE, 210),
    text(810, ky, "Men", X_LEFT, YL, color=ss.BLUE, align="right", dx=-10),
    text(1330, ky, "Women in the same sport", X_LEFT, YL, color=ss.PINE, dx=14),
]


def panel(layers, width):
    return (
        alt.layer(*layers)
        .resolve_scale(size="independent")
        .properties(
            width=width,
            height=H,
        )
    )


# ---------- right panel ----------
YR = y_enc(False)
rt, rm, rw, right_text = [], [], [], []
SPEC = [
    (0.10, 0.40, p12, "Women ahead", ["The 12 sports with", "individual events", "for each sex"], -24),
    (0.60, 0.90, p20, "Women behind", ["All 20 sports, 8 with", "individual events", "for one sex only"], 26),
]
for i, (x0, x1, p, head, sub, wdy) in enumerate(SPEC):
    rt += [
        {"c": str(i), "k": 0, "w": 1.5, "x": x0, "y": p["M"]},
        {"c": str(i), "k": 1, "w": 20.0, "x": x1, "y": p["F"]},
    ]
    rm.append({"x": x0, "y": p["M"]})
    rw.append({"x": x1, "y": p["F"]})
    mid = (x0 + x1) / 2
    right_text += [
        text(x0, p["M"], f"{p['M']:.1f}", X_RIGHT, YR, color=ss.BLUE, size=18, align="center", dy=20),
        text(x1, p["F"], f"{p['F']:.1f}", X_RIGHT, YR, color=ss.PINE, size=18, align="center", dy=wdy),
        text(mid, 14, head, X_RIGHT, YR, size=16, align="center"),
    ]
    right_text += [
        text(mid, 14, t, X_RIGHT, YR, color=ss.SLATE, bold=False, align="center", dy=22 + 17 * j)
        for j, t in enumerate(sub)
    ]
right = [
    trail(rt, X_RIGHT, YR, 20),
    dots(rm, X_RIGHT, YR, ss.BLUE, 110),
    dots(rw, X_RIGHT, YR, ss.PINE, 500),
    *right_text,
]

# panel titles as text marks at the top-left corner of each view, so they sit level
left.append(text(0, 25, "Medals per 100 entries, sport by sport", X_LEFT, YL, size=15, dy=-24))
right.append(text(0, 25, "Added together", X_RIGHT, YR, size=15, dy=-24))

chart = alt.hconcat(
    panel(left, WL),
    panel(right, WR),
    spacing=40,
)
chart = ss.finish(
    chart,
    title=[
        "Women had better medal odds than men in all 12 Olympic sports with",
        "individual events for both, but worse overall",
    ],
    subtitle=[
        "Medals won per 100 entries in individual events, Summer Games 1960-1988. One entry is one athlete in one event.",
        "In those 12 sports a women's event drew 39 entrants from 19 nations on average; a men's event drew 49 from 25.",
    ],
    note=[
        "Only events named men's or women's count. Pairs, teams and open (\"Mixed\") events are left out, even where only men entered. Most equestrian and sailing events were open, and women competed in both.",
        "The 20-sport totals also include men's modern pentathlon, equestrian (1960 only) and sailing (1984 only): 522 entries, 30 medals. They include women's solo synchronized swimming: 96 entries, 6 medals.",
        "Counting athletes instead of entries, the overall odds are about level: 10.8% of women and 10.7% of men won an individual medal at a Games.",
        "The result in all 12 sports also holds when only Games with events for both sexes are compared. By 1992-2016 women were ahead overall, 8.6 to 8.4.",
    ],
)
ss.save(chart, "judging/recreate/a76b")
