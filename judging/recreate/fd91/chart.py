"""UpSet plot of the continents sharing Summer Olympic podiums, then and now (from prompt.md)."""

import altair as alt
import pandas as pd

from src import slipstream as ss

ss.enable()

ROWS = ["Europe", "Americas", "Asia", "Oceania", "Africa"]
GROUPS = ["All European", "Europeans and others", "No European"]
COLOR = dict(zip(GROUPS, [ss.INK, ss.SLATE, ss.BLUE]))
LEFT = dict(zip(GROUPS, [330, 520, 1094]))
RIGHT, TOP, BOTTOM = 1472, -472, 222
PITCH, BAR, PX = 54, 23, 9
ROW0, ROW_H = 42, 36

# ---------------------------------------------------------------- data
o = pd.read_parquet("data/olympics.parquet")
noc = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False)
o = o[(o.season == "Summer") & o.medal.notna() & (o.sport != "Art Competitions")]
o = o[o.year.between(1948, 1976) | (o.year >= 2008)].copy()
o["era"] = o.year.le(1976).map({True: "then", False: "now"})
o["continent"] = o.noc.map(noc.set_index("noc").continent)
o.loc[(o.noc == "AIN") & (o.year == 2024), "continent"] = "Europe"
o.loc[(o.noc == "IOA") & (o.year == 2016), "continent"] = "Asia"
o = o[o.continent.isin(ROWS)]

KEY = ["year", "sport", "event"]
pod = (
    o.groupby(["era", *KEY])
    .continent.agg(lambda s: tuple(c for c in ROWS if c in set(s)))
    .rename("mix")
    .reset_index()
)


def group_of(mix):
    if mix == ("Europe",):
        return GROUPS[0]
    return GROUPS[1] if "Europe" in mix else GROUPS[2]


pod["group"] = pod.mix.map(group_of)
n = pod.groupby("era").size()


def group_share(d):
    return (pd.crosstab(d.era, d.group, normalize="index") * 100).round(1)


# checks quoted in the text
sizes = o.groupby([*KEY, "noc", "medal"]).id.nunique().groupby(level=[0, 1, 2]).min()
solo = pod.set_index(KEY).join(sizes.rename("smallest")).reset_index()
horse = (solo.year == 1948) & solo.event.str.contains("Men's Pommelled Horse")
solo = solo[(solo.smallest == 1) | horse]
medals = o.drop_duplicates(["year", "event", "noc", "medal"])
print(n.to_dict(), "2008-2016:", int(pod.year.between(2008, 2016).sum()))
print(group_share(pod))
print(group_share(pod[pod.year.between(2008, 2016)]))
print(solo.groupby("era").size().to_dict())
print(group_share(solo))
print((pd.crosstab(medals.continent, medals.era, normalize="columns") * 100).round(1))

row_share = {
    c: {e: 100 * pod[pod.era == e].mix.map(lambda m: c in m).mean() for e in n.index} for c in ROWS
}
grp = pd.crosstab(pod.group, pod.era, normalize="columns") * 100

# ---------------------------------------------------------------- columns
mix = pod.groupby(["mix", "era"]).size().unstack(fill_value=0)
mix = pd.DataFrame({e: 100 * mix[e] / n[e] for e in ["then", "now"]})
mix["group"] = mix.index.map(group_of)
cols = []
for g in GROUPS:
    d = mix[mix.group == g]
    big = d[["then", "now"]].max(axis=1) >= 1
    own = d[big].sort_values(["now", "then"], ascending=False)
    items = [(m, r.then, r.now, 0) for m, r in zip(own.index, own.itertuples())]
    rest = d[~big]
    if len(rest):
        items.append((None, rest.then.sum(), rest.now.sum(), len(rest)))
    for i, (m, then, now, k) in enumerate(items):
        cols.append(dict(group=g, mix=m, then=then, now=now, k=k, cx=LEFT[g] + PITCH * i + 24))
print(pd.DataFrame(cols).round(2).to_string())

bars, vals, clears = [], [], []
for c in cols:
    for era, x in (("then", c["cx"] - 1 - BAR), ("now", c["cx"] + 1)):
        v = c[era]
        y = -v * PX
        bars.append(dict(x=x, x2=x + BAR, y=0, y2=y, group=c["group"], era=era))
        label = "<1%" if v < 0.5 else f"{v:.0f}%"
        ly = y - 9
        vals.append(dict(x=x + BAR / 2, y=ly, t=label, era=era))
        if any(abs(ly + g * PX) < 7 for g in (10, 20, 30, 40)):
            clears.append(dict(x=x, x2=x + BAR, y=ly - 7, y2=ly + 7))
bars = pd.DataFrame(bars)
vals = pd.DataFrame(vals)

dots, links = [], []
for c in cols:
    if c["mix"] is None:
        continue
    ys = []
    for i, r in enumerate(ROWS):
        y = ROW0 + ROW_H * i + ROW_H / 2
        dots.append(dict(x=c["cx"], y=y, on=r in c["mix"], group=c["group"]))
        if r in c["mix"]:
            ys.append(y)
    if len(ys) > 1:
        links.append(dict(x=c["cx"], y=min(ys), y2=max(ys), group=c["group"]))
dots = pd.DataFrame(dots)

# ---------------------------------------------------------------- drawing helpers
X = alt.X("x:Q", scale=alt.Scale(domain=[0, RIGHT], nice=False, zero=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[BOTTOM, TOP], nice=False, zero=False), axis=None)
GROUP_COLOR = alt.Color(
    "group:N", scale=alt.Scale(domain=GROUPS, range=list(COLOR.values())), legend=None
)


def base(rows):
    return alt.Chart(pd.DataFrame(rows))


def rects(rows, color):
    return base(rows).mark_rect(color=color).encode(x=X, x2="x2:Q", y=Y, y2="y2:Q")


def text(rows, size, color, align="left", weight="normal"):
    mark = base(rows).mark_text(
        fontSize=size, color=color, align=align, baseline="middle", fontWeight=weight
    )
    return mark.encode(x=X, y=Y, text="t:N")


def block(x, y, lines, size=13, color=ss.SLATE, align="left", weight="normal"):
    rows = [dict(x=x, y=y + 18 * i, t=t) for i, t in enumerate(lines)]
    return text(rows, size, color, align, weight)


layers = []

# matrix bands, gridlines, scale labels
bands = [dict(x=0, x2=RIGHT, y=ROW0 + ROW_H * i, y2=ROW0 + ROW_H * (i + 1)) for i in (0, 2, 4)]
layers.append(rects(bands, ss.CLOUD))
grid = [dict(x=322, x2=RIGHT, y=-g * PX) for g in (10, 20, 30, 40)]
layers.append(base(grid).mark_rule(color=ss.MIST, strokeWidth=1).encode(x=X, x2="x2:Q", y=Y))
ticks = [dict(x=316, y=-g * PX, t=f"{g}%") for g in (0, 10, 20, 30, 40)]
layers.append(text(ticks, 12, ss.SLATE, "right"))

# bars
layers.append(rects(bars[bars.era == "then"], ss.WHITE))
layers.append(
    alt.Chart(bars)
    .mark_rect()
    .encode(
        x=X,
        x2="x2:Q",
        y=Y,
        y2="y2:Q",
        color=GROUP_COLOR,
        opacity=alt.Opacity(
            "era:N", scale=alt.Scale(domain=["then", "now"], range=[0.3, 1]), legend=None
        ),
    )
)
zero = [dict(x=322, x2=RIGHT, y=0)]
layers.append(base(zero).mark_rule(color=ss.SLATE, strokeWidth=1).encode(x=X, x2="x2:Q", y=Y))
if clears:
    layers.append(rects(clears, ss.WHITE))
layers.append(text(vals[vals.era == "then"], 11, ss.SLATE, "center"))
layers.append(text(vals[vals.era == "now"], 11, ss.INK, "center", "bold"))

# matrix
off = alt.Chart(dots[~dots.on]).mark_circle(size=150, color=ss.MIST, opacity=1)
layers.append(off.encode(x=X, y=Y))
layers.append(
    base(links).mark_rule(strokeWidth=3.5).encode(x=X, y=Y, y2="y2:Q", color=GROUP_COLOR)
)
on = alt.Chart(dots[dots.on]).mark_circle(size=190, opacity=1)
layers.append(on.encode(x=X, y=Y, color=GROUP_COLOR))
asia_y = ROW0 + ROW_H * 2.5
for c in cols:
    if c["mix"] is None:
        words = [str(c["k"]), "rarer", "mixes"]
        layers.append(block(c["cx"], asia_y - 18, words, 12, align="center"))

# row labels
for i, r in enumerate(ROWS):
    y = ROW0 + ROW_H * i + ROW_H / 2
    color, weight = (ss.PINE, "bold") if r == "Asia" else (ss.INK, "normal")
    layers.append(text([dict(x=8, y=y, t=r)], 15, color, weight="bold"))
    pct = [dict(x=x, y=y, t=f"{row_share[r][e]:.0f}%") for x, e in ((212, "then"), (280, "now"))]
    layers.append(text(pct, 14, color, "right", weight))
layers.append(text([dict(x=8, y=24, t="On the podium")], 12, ss.SLATE))
heads = [dict(x=212, y=24, t="Then"), dict(x=280, y=24, t="Now")]
layers.append(text(heads, 12, ss.SLATE, "right"))

# group headings
for g in GROUPS:
    change = f"{grp.loc[g, 'then']:.0f}% → {grp.loc[g, 'now']:.0f}%"
    layers.append(text([dict(x=LEFT[g], y=-460, t=g)], 17, COLOR[g], weight="bold"))
    layers.append(text([dict(x=LEFT[g], y=-430, t=change)], 26, COLOR[g], weight="bold"))

# annotations
layers.append(block(360, -346, ["Pale: then,", "1948-1976"]))
layers.append(block(385, -54, ["Dark: now,", "2008-2024"], color=ss.INK))
layers.append(block(736, -252, ["Asia rose the most"], 15, ss.PINE, weight="bold"))
layers.append(
    block(
        736,
        -234,
        [
            "An Asian medallist stood on 14% of podiums then, 48% now.",
            "Its share of medals rose from 6% to 23%,",
            "while Europe's fell from 67% to 46%.",
        ],
    )
)
layers.append(block(1202, -153, ["Same reversal in solo events"], 15, ss.BLUE, weight="bold"))
layers.append(
    block(
        1202, -135, ["No European: 11% then, 21% now.", "All European: 38% then, 12% now."]
    )
)

chart = alt.layer(*layers).properties(width=RIGHT, height=BOTTOM - TOP)
chart = ss.finish(
    chart,
    title=[
        "Olympic podiums with no European now outnumber all-European ones,",
        "20% to 13%; it used to be 9% to 40%",
    ],
    subtitle=[
        "Share of Summer Olympic podiums by the mix of continents on them. Then: 1,311 podiums, "
        "1948-1976. Now: 1,418 podiums with recorded medallists, 2008-2024.",
        "Each pair of bars is one mix; the joined dots below it show which continents shared "
        "the podium.",
    ],
    note=[
        "One podium is one event, with tied and shared medals included. The Games of 1980-2004 "
        "are left out: they span the big boycotts and the break-up of the Soviet Union.",
        "The data names no medallists for 160 of the 668 podiums of 2020 and 2024, 80 at each "
        "Games: relays, doubles, crews and most small-team events.",
        "The lead does not depend on that gap: 2008-2016 alone, where every event has its "
        "medallists, gives 19% no European to 15% all European.",
        "New sports are not the reason: in sports held in both periods, podiums with no European "
        "still lead now, 19% to 14%.",
        "Continents follow the Olympic associations, so Turkey, Israel and the Soviet Union count "
        "as Europe. So do neutral athletes from Russia and Belarus in 2024.",
        "Two independent medallists in 2016 count as Asia, because they had competed for Kuwait. "
        "One refugee medallist (2024) is left unplaced. Art Competitions are excluded.",
    ],
)
ss.save(chart, "judging/recreate/fd91")
