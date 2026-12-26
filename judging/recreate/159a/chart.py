"""Pictogram queues: how often Olympic pairs share a surname, by sport and against chance."""

import re

import altair as alt
import pandas as pd

from src import slipstream as ss

ss.enable()

# ---------- data ----------
o = pd.read_parquet("data/olympics.parquet")
noc = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False)
o = o[o.year.between(1948, 2016) & (o.sport != "Art Competitions")].drop_duplicates()

DROP = {"jr", "sr", "ii", "iii", "iv"}


def surname(name):
    s = re.sub(r"\([^)]*\)|\"[^\"]*\"", " ", name).replace(",", " ")
    words = [w for w in s.split() if w.strip(".").lower() not in DROP]
    return words[-1].lower().strip("-") if words else ""


names = pd.Series(o.name.unique())
o["sur"] = o.name.map(dict(zip(names, names.map(surname))))

ev = ["games", "year", "sport", "event"]
gold = o[o.medal == "Gold"].groupby(ev).id.nunique()
team_events = gold[gold > 1].index
t = o.set_index(ev)
t = t[t.index.isin(team_events)].reset_index()
key = ev + ["noc", "team"]
size = t.groupby(key).id.nunique().rename("n").reset_index()
size["med"] = size.groupby(ev).n.transform("median")
pairs = size[(size.med == 2) & (size.n == 2)]
n_all = len(pairs)
asia = set(noc.loc[noc.continent == "Asia", "noc"])
pairs = pairs[~pairs.noc.isin(asia)]

m = t.merge(pairs[key], on=key)
g = m.groupby(key)
e = g.agg(
    n_sur=("sur", "nunique"),
    medal=("medal", lambda s: s.notna().any()),
    ids=("id", lambda s: tuple(sorted(set(s)))),
    who=("name", lambda s: " / ".join(sorted(set(s)))),
).reset_index()
e["shared"] = e.n_sur == 1

# chance of a match between two random members of the same national team
sq = o.drop_duplicates(["games", "noc", "id"]).groupby(["games", "noc", "sur"]).size()
c = sq.rename("c").reset_index()
c["cc"] = c.c * (c.c - 1)
p = c.groupby(["games", "noc"]).agg(cc=("cc", "sum"), N=("c", "sum")).reset_index()
p["p"] = p.cc / (p.N * (p.N - 1))
e = e.merge(p[["games", "noc", "p"]], on=["games", "noc"])
chance = round(1 / e.p.mean())

n, k = len(e), int(e.shared.sum())
overall = round(n / k)
e["ev_rate"] = e.groupby(ev).medal.transform("mean")
med_shared = e[e.shared].medal.mean()
med_exp = e[e.shared].ev_rate.mean()
rates = e.groupby("sport").agg(n=("shared", "size"), k=("shared", "sum")).reset_index()
rates["N_raw"] = rates.n / rates.k
top = rates[rates.k >= 7].sort_values("N_raw")

print("pairs", n_all, "kept", n, "shared", k, "1 in", overall, "chance", chance, 1 / e.p.mean())
print("times", chance / (n / k), "different pairs", e[e.shared].ids.nunique())
print("medal", med_shared, med_exp)
print(top.to_string())
won = e[e.shared & e.medal].sort_values("year")
best = won.groupby(["sport", "ids"]).agg(
    medals=("year", "size"), last=("year", "max"), who=("who", "last"),
    nocs=("noc", lambda s: list(dict.fromkeys(s))),
).reset_index()
best = best[best.medals >= 2].sort_values(["medals", "last"], ascending=False)
print(best.groupby("sport").head(2).sort_values("sport").to_string())

LABEL = {
    "Synchronized Swimming": "Artistic swimming",
    "Figure Skating": "Figure skating",
    "Table Tennis": "Table tennis",
    "Volleyball": "Beach volleyball",
}
NAMED = {
    "Artistic swimming": "Karen and Sarah Josephson, United States",
    "Luge": "Andreas and Wolfgang Linger, Austria",
    "Sailing": "Tõnu and Toomas Tõniste, Soviet Union and Estonia",
    "Figure skating": "László and Marianna Nagy, Hungary",
    "Tennis": "Serena and Venus Williams, United States",
    "Canoeing": "Pavol and Peter Hochschorner, Slovakia",
    "Rowing": "Caroline and Georgina Evers-Swindell, New Zealand",
}
n_medals = best.groupby("sport").medals.first()

# ---------- layout, in pixels ----------
W, H = 1370, 590
X0, STEP = 178, 14.6
glyphs, texts = [], []


def text(x, y, s, size, color="ink", weight="normal"):
    texts.append(dict(x=x, y=y, s=s, size=size, color=color, weight=weight))


def queue(count, y, last, per=10_000, gap=21):
    """Place count glyphs; return the x just after the last one and its y."""
    for i in range(count):
        gx, gy = X0 + (i % per) * STEP, y + (i // per) * gap
        glyphs.append(dict(x=gx, y=gy, kind=last if i == count - 1 else "context"))
    return gx + 14, gy


def rate_width(s, size):
    return len(s) * size * 0.54


y = 20
text(0, y, "All sports", 16, weight="bold")
x, _ = queue(overall, y, "blue")
s = f"1 in {overall}"
text(x, y, s, 20, "blue", "bold")
text(x + rate_width(s, 20) + 12, y, f"{k:,} of {n:,} pairs", 14, "slate")

for i, r in enumerate(top.itertuples()):
    y = 78 + 35 * i
    label = LABEL.get(r.sport, r.sport)
    N = round(r.N_raw)
    text(0, y, label, 15)
    x, _ = queue(N, y, "blue")
    s = f"1 in {N}"
    text(x, y, s, 16, "blue", "bold")
    if label in NAMED:
        medals = f"{NAMED[label]}: {n_medals[r.sport]} medals"
        text(x + rate_width(s, 16) + 12, y, medals, 13, "slate")

LINE_Y = 78 + 35 * 9 + 31
CH_Y = LINE_Y + 32
text(0, CH_Y, "By chance", 16, weight="bold")
text(0, CH_Y + 21, "Two random members", 13, "slate")
text(0, CH_Y + 38, "of the same team", 13, "slate")
x, yy = queue(chance, CH_Y, "ink", per=75)
text(x, yy, f"1 in {chance}", 20, "ink", "bold")

AX = 985
text(AX, 84, "How to read a row", 16, weight="bold")
for i, s in enumerate(
    [
        "Each figure is a pair of Olympic partners.",
        "Walk along the row: on average, the blue pair",
        "is the first whose partners share a surname.",
        "A shorter row means it happens more often.",
    ]
):
    text(AX, 84 + 22 + 19 * i, s, 14, "slate")
text(AX, 212, "Same-surname pairs win no more medals", 16, weight="bold")
for i, s in enumerate(
    [
        f"{med_shared:.0%} of same-surname pairs won a medal.",
        f"The average for all pairs in their events: {med_exp:.0%}.",
    ]
):
    text(AX, 212 + 22 + 19 * i, s, 14, "slate")


# ---------- marks ----------
def person(cx):
    """Round head above a round-shouldered block body, in a -1..1 box."""
    r, w, top_y, sh = 0.25, 0.39, -0.36, 0.26
    head = (
        f"M{cx - r:.3f},-0.72A{r},{r},0,1,1,{cx + r:.3f},-0.72A{r},{r},0,1,1,{cx - r:.3f},-0.72Z"
    )
    body = (
        f"M{cx - w:.3f},0.97L{cx - w:.3f},{top_y + sh:.3f}"
        f"A{sh},{sh},0,0,1,{cx - w + sh:.3f},{top_y}L{cx + w - sh:.3f},{top_y}"
        f"A{sh},{sh},0,0,1,{cx + w:.3f},{top_y + sh:.3f}L{cx + w:.3f},0.97Z"
    )
    return head + body


PAIR = person(-0.45) + person(0.45)
COLORS = {"ink": ss.INK, "slate": ss.SLATE, "blue": ss.BLUE}
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)

gdf = pd.DataFrame(glyphs)
layers = [
    alt.Chart(pd.DataFrame({"x": [0], "x2": [W], "y": [LINE_Y]}))
    .mark_rule(color=ss.MIST, strokeWidth=1.5)
    .encode(x=X, x2="x2:Q", y=Y),
    alt.Chart(gdf[gdf.kind == "context"])
    .mark_point(shape=PAIR, filled=True, size=196, color=ss.SLATE, opacity=0.32, strokeWidth=0)
    .encode(x=X, y=Y),
]
for kind in ("blue", "ink"):
    layers.append(
        alt.Chart(gdf[gdf.kind == kind])
        .mark_point(shape=PAIR, filled=True, size=270, color=COLORS[kind], opacity=1, strokeWidth=0)
        .encode(x=X, y=Y)
    )
for (size_, color, weight), d in pd.DataFrame(texts).groupby(["size", "color", "weight"]):
    layers.append(
        alt.Chart(d)
        .mark_text(
            align="left", baseline="middle", fontSize=size_, color=COLORS[color], fontWeight=weight
        )
        .encode(x=X, y=Y, text="s:N")
    )

chart = alt.layer(*layers).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=f"1 in {overall} Olympic pairs share a surname, "
    f"{chance / (n / k):.0f} times more often than chance",
    subtitle=[
        "Two-person teams in every Summer and Winter event for pairs, 1948-2016, such as doubles "
        "tennis, two-man bobsleigh and double sculls. Asian teams are left out.",
        "Named: the same-surname pair with the most Olympic medals won together in that sport "
        "(at least two; the most recent if tied).",
    ],
    note=[
        "A shared surname suggests siblings, spouses or cousins but does not prove it. Relatives "
        "with different surnames are missed, including Russian couples whose names end "
        "differently.",
        "A pair counts once per event at each Games; the 364 entries are 261 different pairs. "
        "Chance: two random members of the same national team at the same Games, averaged over "
        "all pairs.",
        "Asian teams are left out of every figure because name order varies (19 of 810 pairs "
        "match). Counted in All sports but too few to show: badminton (4 of 224), cycling (2 of "
        "147), cross country skiing (1 of 109), diving (1 of 133).",
        "Stops at 2016 because many later pairs have no team recorded. The data drops accented "
        "letters; they are restored in the names shown.",
    ],
)
ss.save(chart, "judging/recreate/159a")
