"""Round 094: tug-of-war between the United States and its ten most frequent gold-silver rivals."""

import json
from pathlib import Path

import altair as alt
import pandas as pd
from scipy.stats import binomtest

from src import slipstream as ss

HERE = Path(__file__).parent
RIVALS = 10
GOLDS_PER_FIGURE = 100
# From 2018 the main table lacks the medals of many teams, so both measures stop at 2016.
LAST_YEAR = 2016
# The 1906 Games are unofficial; the medal table omits Australia's golds of 1900.
LEFT_OUT = ["1900 Summer", "1906 Summer"]
KEYS = ["games", "sport", "event"]

# ---------- data ----------
raw = pd.read_parquet("data/olympics.parquet")
table = pd.read_parquet("data/medal_table.parquet")
names = pd.read_csv("data/reference/noc.csv", dtype=str).set_index("noc")["name"]

raw = raw[(raw.year <= LAST_YEAR) & ~raw.games.isin(LEFT_OUT)]
table = table[(table.year <= LAST_YEAR) & ~table.games.isin(LEFT_OUT)]
is_art = raw.sport == "Art Competitions"
sport = raw[~is_art]
art_gold = raw[is_art & (raw.medal == "Gold")].drop_duplicates(["games", "event", "noc"])
medals = sport[sport.medal.notna()].drop_duplicates([*KEYS, "noc", "medal"])


def sole(medal):
    """Events where exactly one nation holds this medal."""
    won = medals[medals.medal == medal]
    return won[~won.duplicated(KEYS, keep=False)].set_index(KEYS)["noc"].astype(str)


pairs = pd.concat([sole("Gold").rename("gold"), sole("Silver").rename("silver")], axis=1)
pairs = pairs.dropna().reset_index()
us = pairs[(pairs.gold == "USA") ^ (pairs.silver == "USA")].copy()
us["us_won"] = us.gold == "USA"
us["rival"] = us.silver.where(us.us_won, us.gold)

present = sport.dropna(subset=["noc"])
games_of = {n: set(g.games) for n, g in present.groupby("noc")}


def golds(noc, games):
    """Medal-table golds at these Games, without Art Competitions."""
    total = table[(table.noc == noc) & table.games.isin(games)].gold.sum()
    return int(total - ((art_gold.noc == noc) & art_gold.games.isin(games)).sum())


rows = []
for rival in us.rival.value_counts().index[:RIVALS]:
    met = us[us.rival == rival]
    shared = games_of["USA"] & games_of[rival]
    n, won = len(met), int(met.us_won.sum())
    us_golds, rival_golds = golds("USA", shared), golds(rival, shared)
    rows.append(
        {
            "noc": rival,
            "rival": names[rival],
            "meetings": n,
            "us_won": won,
            "rival_won": n - won,
            "us_share": won / n,
            "us_share_pct": round(100 * won / n, 1),
            "us_golds": us_golds,
            "rival_golds": rival_golds,
            "us_golds_per_rival_gold": round(us_golds / rival_golds, 1),
            "p_value_vs_even": round(float(binomtest(won, n).pvalue), 4),
        }
    )
d = pd.DataFrame(rows).sort_values("us_share").drop(columns="us_share").reset_index(drop=True)

aus = us[us.rival == "AUS"]
aus_swim = aus[aus.sport == "Swimming"]
shared = games_of["USA"] & games_of["AUS"]
swim_gold = medals[
    (medals.sport == "Swimming") & (medals.medal == "Gold") & medals.games.isin(shared)
].noc.value_counts()
facts = {
    "rivals": d.to_dict("records"),
    "australia": d[d.noc == "AUS"].iloc[0].to_dict(),
    "australia_swimming": {
        "meetings": len(aus_swim),
        "us_won": int(aus_swim.us_won.sum()),
        "rival_won": int((~aus_swim.us_won).sum()),
        "us_golds": int(swim_gold["USA"]),
        "rival_golds": int(swim_gold["AUS"]),
        "us_golds_per_rival_gold": round(swim_gold["USA"] / swim_gold["AUS"], 1),
    },
    "clear_us_leads": d[(d.p_value_vs_even < 0.05) & (d.us_share_pct > 50)].rival.tolist(),
    "rivals_ahead": d[d.us_share_pct < 50].rival.tolist(),
    "golds_per_figure": GOLDS_PER_FIGURE,
    "first_year": int(raw.year.min()),
    "last_year": int(raw.year.max()),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")

# ---------- layout, in pixels ----------
W, TOP, ROW = 1240, 62, 74
H = TOP + ROW * len(d)
CX, PX_PER_POINT = 545, 7
FIRST, STEP = 48, 19  # knot to first puller, puller to puller
COL_NAME, COL_GOLDS, COL_WINS = 740, 985, 1165

limbs, heads, ropes, knots, ribbons, texts = [], [], [], [], [], []


def text(x, y, s, size=13, weight="normal", color=ss.SLATE, align="left"):
    texts.append(dict(x=x, y=y, s=s, size=size, weight=weight, color=color, align=align))


def puller(pid, x, ground, facing, color):
    """One figure leaning away from the knot; facing is +1 (left team) or -1 (right team)."""
    parts = {
        "front leg": [(10, 0), (2, 7), (-4, 13)],
        "back leg": [(1, 0), (-3, 6), (-4, 13)],
        "body": [(-4, 13), (-9, 25)],
        "arms": [(-9, 24), (-1, 18), (6, 19)],
    }
    for part, pts in parts.items():
        for i, (dx, dy) in enumerate(pts):
            limbs.append(
                dict(id=f"{pid} {part}", i=i, x=x + facing * dx, y=ground - dy, color=color)
            )
    heads.append(dict(x=x - facing * 11, y=ground - 32, color=color))


for k, r in d.iterrows():
    ground = TOP + ROW * k + 56
    rope = ground - 19
    knot = CX - (r.us_share_pct - 50) * PX_PER_POINT
    key = r.noc == "AUS"
    # Full hundreds in the team colour, then one lighter figure for the remainder.
    n_us, n_rival = (-(-g // GOLDS_PER_FIGURE) for g in (r.us_golds, r.rival_golds))
    for j in range(n_us):
        full = (j + 1) * GOLDS_PER_FIGURE <= r.us_golds
        puller(f"{k} us {j}", knot - FIRST - STEP * j, ground, 1, ss.BLUE if full else ss.SKY)
    for j in range(n_rival):
        full = (j + 1) * GOLDS_PER_FIGURE <= r.rival_golds
        tone = ss.INK if full else ss.SLATE
        puller(f"{k} rival {j}", knot + FIRST + STEP * j, ground, -1, tone)
    ropes.append(
        dict(
            x=knot - FIRST - STEP * (n_us - 1) - 12,
            x2=knot + FIRST + STEP * (n_rival - 1) + 12,
            y=rope,
        )
    )
    lead = ss.BLUE if r.us_share_pct > 50 else ss.INK
    knots.append(dict(x=knot, y=rope, color=lead))
    ribbons.append(dict(x=knot, y=rope, y2=ground, color=lead))
    strong = ss.BLUE if key else ss.INK
    text(0, rope, f"{r.us_golds:,} golds", 13, "normal")
    text(COL_NAME, rope - 9, r.rival, 16, "bold", ss.INK)
    text(COL_NAME, rope + 11, f"{r.rival_golds:,} golds", 13)
    size = 22 if key else 17
    text(COL_GOLDS, rope, f"{r.us_golds_per_rival_gold:.1f} to 1", size, "bold", strong, "center")
    text(COL_WINS, rope, f"{r.us_won}–{r.rival_won}", size, "bold", strong, "center")

text(0, 14, "United States", 16, "bold", ss.BLUE)
text(COL_NAME, 14, "Rival", 16, "bold", ss.INK)
text(COL_GOLDS, 5, "All golds won,", 13, "bold", ss.INK, "center")
text(COL_GOLDS, 23, "US to rival", 13, "normal", ss.SLATE, "center")
text(COL_WINS, 5, "When they finished 1st", 13, "bold", ss.INK, "center")
text(COL_WINS, 23, "and 2nd, US–rival", 13, "normal", ss.SLATE, "center")
ticks = [
    dict(x=CX - p * PX_PER_POINT, s=s)
    for p, s in ((-10, "60% rival"), (0, "Even"), (10, "60% US"), (20, "70% US"))
]
for t in ticks:
    text(t["x"], 40, t["s"], 12, "bold" if t["s"] == "Even" else "normal", ss.SLATE, "center")
text(CX - 5 * PX_PER_POINT, 14, "Who won more of their gold-silver finishes", 12, align="center")
callouts = {
    "GDR": ["Knot right of the dashed line:", "the rival won more of the finishes"],
    "URS": ["Fewer golds than the Soviets,", "but ahead when they went 1st and 2nd"],
}
for noc, lines in callouts.items():
    y = TOP + ROW * int(d.index[d.noc == noc][0]) + 28
    for i, line in enumerate(lines):
        text(125, y + 17 * i, line, 13, "bold" if i == 0 else "normal", ss.INK)

# ---------- drawing ----------
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)
COLOR = alt.Color("color:N", scale=None)


def frame(records):
    return alt.Chart(pd.DataFrame(records))


key_row = int(d.index[d.noc == "AUS"][0])
band = frame([dict(x=-10, x2=W + 10, y=TOP + ROW * key_row, y2=TOP + ROW * (key_row + 1))])
grid = frame([dict(x=t["x"], y=52, y2=H, even=t["s"] == "Even") for t in ticks])
grounds = frame([dict(x=110, x2=COL_NAME - 25, y=TOP + ROW * k + 57.5) for k in d.index])

layers = [
    band.mark_rect(color=ss.CLOUD).encode(X, Y, x2="x2", y2="y2"),
    grid.transform_filter("!datum.even").mark_rule(color=ss.MIST).encode(X, Y, y2="y2"),
    grid.transform_filter("datum.even")
    .mark_rule(color=ss.SLATE, strokeDash=[4, 4])
    .encode(X, Y, y2="y2"),
    grounds.mark_rule(color=ss.MIST, strokeWidth=2).encode(X, Y, x2="x2"),
    frame(ropes).mark_rule(color=ss.SLATE, strokeWidth=2.5).encode(X, Y, x2="x2"),
    frame(limbs)
    .mark_line(strokeWidth=3.6, strokeCap="round", strokeJoin="round")
    .encode(X, Y, COLOR, detail="id:N", order="i:Q"),
    frame(heads).mark_circle(size=62).encode(X, Y, COLOR),
    frame(ribbons).mark_rule(strokeWidth=5).encode(X, Y, COLOR, y2="y2"),
    frame(knots).mark_circle(size=190).encode(X, Y, COLOR),
]
t = pd.DataFrame(texts)
for (size, weight, align), g in t.groupby(["size", "weight", "align"]):
    layers.append(
        alt.Chart(g)
        .mark_text(fontSize=int(size), fontWeight=weight, align=align, baseline="middle")
        .encode(X, Y, COLOR, text="s:N")
    )

ss.enable()
a = facts["australia"]
s = facts["australia_swimming"]
clear = facts["clear_us_leads"]
chart = ss.finish(
    alt.layer(*layers).properties(width=W, height=H),
    title=[
        f"The US outscored Australia {a['us_golds_per_rival_gold']:.1f} to 1 in Olympic golds,",
        f"but only {a['us_won']}–{a['rival_won']} when they finished first and second",
    ],
    subtitle=[
        "The ten nations that most often shared the top two places with the United States, Summer and Winter Games, 1896-2016.",
        "One figure is 100 golds; a lighter one is part of 100. The knot shows who took gold more often when the two finished first and second.",
    ],
    note=[
        "Gold-silver finishes only cover events where the rival was good enough to reach the top two, so some evening-out is expected.",
        f"Only the US leads over {', '.join(clear[:-1])} and {clear[-1]} are too large to put down to luck (5% level).",
        "Golds: medal table, at Games both nations attended. Finishes: events with one gold and one silver nation. Art competitions and the 1906 Games are left out.",
        "The data stops at 2016 because many team medals are missing from the athlete records after that. 1900 is left out because the medal table omits Australia's golds.",
        "Nations as coded in the data: Germany leaves out East and West Germany (1968-1988) but includes the united team of 1956-1964; the Soviet Union is 1952-1988.",
    ],
)
ss.save(chart, HERE)
