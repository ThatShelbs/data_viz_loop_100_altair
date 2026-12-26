"""ROC curves: how well four clues separate Olympic medallists from rivals in the same event."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

OUT = Path(__file__).parent
GAMES = [1996, 2000, 2004, 2008, 2012, 2016]
MERGE = {
    "URS": "RUS",
    "EUN": "RUS",
    "FRG": "GER",
    "GDR": "GER",
    "TCH": "CZE",
    "YUG": "SRB",
    "SCG": "SRB",
}
GROUP_WORDS = "Team|Relay|Doubles|Pairs|Synchronized|Two Person|Fours|Eights"


def load():
    """Entries in individual events with the four clues, using only earlier Games."""
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[d.season.eq("Summer") & d.year.le(2016) & d.year.ne(1906)]
    d = d[d.sport.ne("Art Competitions")].copy()
    d["won"] = d.medal.notna()
    d["nation"] = d.noc.replace(MERGE)
    won = d[d.won]
    # Individual events: normally one athlete per nation and medal
    size = won.groupby(["year", "event", "medal", "nation"]).size()
    typical = size.groupby(["year", "event"]).median()
    solo = typical[typical.eq(1)].reset_index()[["year", "event"]]
    solo = solo[~solo.event.str.contains(GROUP_WORDS)]
    parts = []
    for y in GAMES:
        e = d[d.year.eq(y)].merge(solo, on=["year", "event"])
        recent = won[won.year.isin([y - 4, y - 8])]
        # Medals of compatriots in this sport: team medals once, the athlete's own left out
        keys = ["nation", "sport", "year", "event", "medal"]
        medals = recent.groupby(keys).id.agg(["nunique", "min"]).reset_index()
        total = medals.groupby(["nation", "sport"]).size()
        own = recent.merge(medals[medals["nunique"].eq(1)][keys], on=keys)
        own = own.groupby(["id", "nation", "sport"]).size()
        e["flag"] = [
            total.get((n, s), 0) - own.get((i, n, s), 0) for i, n, s in zip(e.id, e.nation, e.sport)
        ]
        before = d[d.year.lt(y)]
        past_medals = e.id.map(before[before.won].groupby("id").size()).fillna(0)
        past_games = e.id.map(before.groupby("id").year.nunique()).fillna(0)
        e["record"] = past_medals * 100 + past_games
        e["newcomer"] = past_games.eq(0)
        parts.append(e)
    return pd.concat(parts, ignore_index=True)


def place(e, clue):
    """Per medallist: share of the event's non-medallists ranked above, and level."""
    rows = []
    for (year, event), g in e.dropna(subset=[clue]).groupby(["year", "event"]):
        yes = g.loc[g.won, clue].to_numpy(float)
        no = g.loc[~g.won, clue].to_numpy(float)
        if len(no):
            rows += [(year, event, g.sport.iat[0], (no > v).mean(), (no == v).mean()) for v in yes]
    return pd.DataFrame(rows, columns=["year", "event", "sport", "above", "level"])


def hit(p):
    """Chance the clue picks the medallist over a random beaten rival; ties count half."""
    return float(100 * (1 - (p.above + p.level / 2).mean()))


def curve(p):
    """Share of medallists found once a given share of non-medallists has been passed."""
    x = np.linspace(0, 1, 101)
    a, t = p.above.to_numpy()[:, None], p.level.to_numpy()[:, None]
    found = np.where(t > 0, np.clip((x - a) / np.where(t > 0, t, 1), 0, 1), x >= a - 1e-12)
    y = found.mean(axis=0)
    return pd.DataFrame({"x": np.r_[0, x] * 100, "y": np.r_[0, y] * 100})


e = load()
CLUES = {"flag": ss.BLUE, "record": ss.INK, "height": ss.SLATE, "age": ss.SLATE}
placed = {c: place(e, c) for c in CLUES}
rate = {c: hit(p) for c, p in placed.items()}
curves = pd.concat([curve(p).assign(clue=c, order=range(102)) for c, p in placed.items()])
at20 = {c: float(curves[(curves.clue == c) & (curves.order == 21)].y.iat[0]) for c in CLUES}

# 95% intervals: resample whole events
rng = np.random.default_rng(88)
ci = {}
for c, p in placed.items():
    s = (1 - p.above - p.level / 2).groupby([p.year, p.event]).agg(["sum", "size"]).to_numpy()
    pick = rng.integers(0, len(s), (2000, len(s)))
    boot = 100 * s[pick, 0].sum(axis=1) / s[pick, 1].sum(axis=1)
    ci[c] = [round(float(v), 1) for v in np.percentile(boot, [2.5, 97.5])]

by_games = {c: {str(y): round(hit(p[p.year == y]), 1) for y in GAMES} for c, p in placed.items()}
sports = {c: placed[c].groupby("sport")[["above", "level"]].apply(hit) for c in ["flag", "record"]}
n_sport = placed["flag"].groupby("sport").size()
big = n_sport[n_sport >= 30].index
new = place(e[e.newcomer], "flag")
facts = {
    "hit_rate_pct": {c: round(v, 2) for c, v in rate.items()},
    "hit_rate_ci95": ci,
    "found_after_passing_20pct": {c: round(v, 1) for c, v in at20.items()},
    "flag_hit_rate_first_timers_pct": round(hit(new), 1),
    "first_timer_medallists": len(new),
    "level_pairs_pct": {c: round(100 * p.level.mean(), 1) for c, p in placed.items()},
    "hit_rate_by_games": by_games,
    "sports_with_30_medals": len(big),
    "sports_flag_beats_record": int((sports["flag"][big] > sports["record"][big]).sum()),
    "sport_hit_rate_flag": sports["flag"][big].round(1).to_dict(),
    "sport_hit_rate_record": sports["record"][big].round(1).to_dict(),
    "events": int(e.groupby(["year", "event"]).ngroups),
    "entries": len(e),
    "medals": int(e.won.sum()),
    "height_known_pct": round(100 * float(e.height.notna().mean()), 1),
    "age_known_pct": round(100 * float(e.age.notna().mean()), 1),
}
(OUT / "facts.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")

ss.enable()
SIDE = 660
WIDE = 1180  # one plane: the square runs 0-100, the list sits to its right
X = alt.X(
    "x:Q",
    scale=alt.Scale(domain=[0, 100 * WIDE / SIDE], nice=False),
    axis=alt.Axis(
        values=[0, 20, 40, 60, 80, 100],
        labelExpr="datum.value + '%'",
        title="Share of non-medallists passed on the way down the list",
        titleAnchor="start",
        grid=False,
    ),
)
Y = alt.Y(
    "y:Q",
    scale=alt.Scale(domain=[0, 100], nice=False),
    axis=alt.Axis(
        values=[0, 20, 40, 60, 80, 100],
        labelExpr="datum.value + '%'",
        title="Share of medallists found",
        grid=False,
    ),
)


def text(rows, size=13, color=ss.SLATE, weight="normal", align="left", line=18):
    df = pd.DataFrame(rows, columns=["x", "y", "t"])
    return (
        alt.Chart(df)
        .mark_text(
            align=align,
            baseline="middle",
            fontSize=size,
            color=color,
            fontWeight=weight,
            lineBreak="\n",
            lineHeight=line,
        )
        .encode(x=X, y=Y, text="t:N")
    )


ticks = pd.DataFrame({"y": [0, 20, 40, 60, 80, 100], "x": 0, "x2": 100})
grid = alt.Chart(ticks).mark_rule(color=ss.MIST).encode(x=X, x2="x2:Q", y=Y)
flag = curves[curves.clue == "flag"]
gain = (
    alt.Chart(flag[flag.order > 0].assign(base=lambda f: f.x))
    .mark_area(color=ss.BLUE, fill=ss.BLUE, fillOpacity=0.1, line=False)
    .encode(x=X, y=Y, y2="base:Q")
)
toss = (
    alt.Chart(pd.DataFrame({"x": [0, 100], "y": [0, 100]}))
    .mark_line(color=ss.SLATE, strokeDash=[3, 4], strokeWidth=1.5)
    .encode(x=X, y=Y)
)
lines = [
    alt.Chart(curves[curves.clue == c])
    .mark_line(color=CLUES[c], strokeWidth=w)
    .encode(x=X, y=Y, order="order:Q")
    for c, w in [("age", 2), ("height", 2), ("record", 3.5), ("flag", 6)]
]
mark20 = (
    alt.Chart(pd.DataFrame({"x": [20], "y": [at20["flag"]], "y2": [0]}))
    .mark_rule(color=ss.BLUE, strokeDash=[2, 3], strokeWidth=1.5)
    .encode(x=X, y=Y, y2="y2:Q")
)
dot20 = (
    alt.Chart(pd.DataFrame({"x": [20], "y": [at20["flag"]]}))
    .mark_point(size=150, color=ss.BLUE, stroke=ss.WHITE, strokeWidth=2, opacity=1)
    .encode(x=X, y=Y)
)

N = 111
NAMES = {
    "flag": ("The flag", "Medals compatriots won in the sport\nat the last two Games"),
    "record": ("The athlete's own Olympic record", "Past medals, then past Games"),
    "height": ("Height", "Taller first"),
    "age": ("Age", "Older first"),
}
YS = {"flag": 78, "record": 58, "height": 41, "age": 27}
layers = [
    grid,
    gain,
    toss,
    *lines,
    mark20,
    dot20,
    text([(N, 96, "Which of two rivals won a medal?")], 16, ss.INK, "bold"),
    text([(N, 91.5, "How often each clue picks the right one")], 13),
]
for c, y in YS.items():
    big_one = c == "flag"
    layers += [
        text([(N, y, f"{rate[c]:.0f}%")], 46 if big_one else 30, CLUES[c], "bold"),
        text([(N + 20, y + 2.4, NAMES[c][0])], 15, CLUES[c], "bold"),
        text([(N + 20, y - 1.4, NAMES[c][1])], 13),
    ]
layers += [
    text([(N, 15, "50%")], 30, ss.SLATE, "normal"),
    text([(N + 20, 17.4, "A coin toss")], 15, ss.SLATE, "bold"),
    text([(N + 20, 13.6, "The dotted diagonal")], 13),
    text(
        [
            (
                22,
                9,
                f"Pass 20% of the non-medallists\nand the flag has found {at20['flag']:.0f}% of the medallists",
            )
        ],
        13,
        ss.INK,
    ),
    text(
        [
            (
                N + 20,
                68.6,
                f"Among first-time Olympians: {facts['flag_hit_rate_first_timers_pct']:.0f}%",
            )
        ],
        13,
        ss.INK,
    ),
    text([(28, 64, "The flag")], 16, ss.BLUE, "bold", "right"),
    text([(55.5, 78, "Own record")], 13, ss.INK, "bold"),
    text([(28.5, 38.3, "Height")], 13, ss.SLATE, "bold", "right"),
    text([(48, 44, "Age")], 13, ss.SLATE, "bold"),
    text([(71, 66, "Coin toss")], 13),
]
chart = alt.layer(*layers).properties(width=WIDE, height=SIDE)
chart = ss.finish(
    chart,
    title=[
        "The flag is a better clue to an Olympic medallist than the athlete's",
        f"own record: right {rate['flag']:.0f}% of the time, against {rate['record']:.0f}%",
    ],
    subtitle=[
        "Each clue ranks everyone in an event from most to least promising. The faster its curve climbs, the sooner it finds the medallists.",
        f"{facts['medals']:,} medals in {facts['events']:,} individual events, Summer Games 1996-2016. Clues use only what was known before each Games.",
    ],
    note=[
        "Each medallist is compared with every non-medallist in the same event; when a clue rates the two level, it counts as half right.",
        "The flag clue leaves out the athlete's own individual medals and counts a team medal once. Past Games are Summer only.",
        "Soviet and 1992 Unified Team medals count for Russia, East and West German for Germany, Czechoslovak for the Czech Republic, Yugoslav for Serbia.",
        f"Height is known for {facts['height_known_pct']:.0f}% of entries. Stops at 2016 because many later rows have no country code.",
    ],
)
ss.save(chart, OUT)
print(json.dumps(facts, indent=1))
