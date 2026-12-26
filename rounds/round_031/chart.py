"""Dot donut: at which of their Games Olympic champions won their first gold."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
FIRST, LAST, END = 1948, 1996, 2016
W, H = 1180, 620

o = pd.read_parquet(
    DATA / "olympics.parquet", columns=["id", "year", "sport", "season", "event", "medal"]
)
o = o[(o.sport != "Art Competitions") & (o.year != 1906) & (o.year <= END)]
o = o.assign(gold=(o.medal == "Gold").fillna(False).astype(int))

# One row per athlete and Games year; nth = which of the athlete's Games it was
a = o.groupby(["id", "year"]).agg(gold=("gold", "max"), sport=("sport", "first"))
a = a.join(o[o.gold == 1].groupby(["id", "year"]).sport.first().rename("gold_sport")).reset_index()
a["nth"] = a.groupby("id").cumcount() + 1
a["earlier"] = a.groupby("id").gold.cumsum() - a.gold
a["debut"] = a.groupby("id").year.transform("min")
a = a[a.debut.between(FIRST, LAST)]
a["stage"] = a.nth.clip(upper=4)

tries = a[a.earlier == 0]  # every start by an athlete who did not yet have a gold
wins = tries[tries.gold == 1]
table = tries.groupby("stage").gold.agg(tries="size", champions="sum")
table["share"] = table.champions / table.champions.sum()
table["chance"] = table.champions / table.tries

# Golds won alone: exactly one gold medallist in that event and year
winners = o[o.gold == 1].groupby(["year", "event"]).id.transform("nunique")
solo = o[o.gold == 1][winners == 1].sort_values("year").drop_duplicates("id")
solo = solo.merge(a[["id", "year", "nth"]], on=["id", "year"])

# The same chances, split by whether the event had one gold medallist or several
entries = o.join(
    o[o.gold == 1].groupby(["year", "event"]).id.nunique().rename("winners"), on=["year", "event"]
)


def chances(rows):
    """Tries, golds and chance by attempt for athletes with no earlier gold of any kind."""
    e = rows.groupby(["id", "year"]).agg(won=("gold", "max"), season=("season", "first"))
    e = e.reset_index().merge(tries[["id", "year", "stage"]], on=["id", "year"])
    return e, e.groupby("stage").won.agg(tries="size", champions="sum", chance="mean")


solo_tries, solo_table = chances(entries[entries.winners == 1])
_, shared_table = chances(entries[entries.winners > 1])


def split_facts(t):
    return {
        "tries_by_stage": {str(k): int(v) for k, v in t.tries.items()},
        "champions_by_stage": {str(k): int(v) for k, v in t.champions.items()},
        "chance_pct_by_stage": {str(k): round(100 * v, 1) for k, v in t.chance.items()},
    }


p1, p2 = solo_table.chance[1], solo_table.chance[2]
gap_se = np.sqrt(p1 * (1 - p1) / solo_table.tries[1] + p2 * (1 - p2) / solo_table.tries[2])
by_sport = wins.assign(first=wins.nth == 1).groupby("gold_sport")["first"].agg(["size", "mean"])
season = o.drop_duplicates(["id", "year"]).set_index(["id", "year"]).season
wins = wins.join(season, on=["id", "year"])

missed = int(table.tries[1] - table.champions[1])
f = {
    "athletes": int(table.tries[1]),
    "champions": int(table.champions.sum()),
    "champions_by_stage": {str(k): int(v) for k, v in table.champions.items()},
    "tries_by_stage": {str(k): int(v) for k, v in table.tries.items()},
    "share_pct_by_stage": {str(k): round(100 * v, 1) for k, v in table.share.items()},
    "chance_pct_by_stage": {str(k): round(100 * v, 1) for k, v in table.chance.items()},
    "chance_ci95_halfwidth": {
        str(k): round(196 * float(np.sqrt(r.chance * (1 - r.chance) / r.tries)), 1)
        for k, r in table.iterrows()
    },
    "debut_share_of_tries_pct": round(100 * float(table.tries[1] / table.tries.sum()), 1),
    "missed_gold_on_debut": missed,
    "missed_then_returned": int(table.tries[2]),
    "missed_then_returned_pct": round(100 * float(table.tries[2] / missed), 1),
    "solo_champions": len(solo),
    "solo_first_games_pct": round(100 * float((solo.nth == 1).mean()), 1),
    "solo_events": split_facts(solo_table),
    "shared_gold_events": split_facts(shared_table),
    "solo_second_minus_first_points": round(100 * float(p2 - p1), 1),
    "solo_second_minus_first_ci95_halfwidth": round(196 * float(gap_se), 1),
    "solo_first_share_of_tries_pct": round(
        100 * float(solo_table.tries[1] / solo_table.tries.sum()), 1
    ),
    "solo_chance_pct_by_season": {
        k: {str(s): round(100 * float(v), 1) for s, v in g.groupby("stage").won.mean().items()}
        for k, g in solo_tries.groupby("season")
    },
    "first_games_pct_by_season": {
        k: round(100 * float((g.nth == 1).mean()), 1) for k, g in wins.groupby("season")
    },
    "first_games_pct_by_sport": {
        k: [int(r["size"]), round(100 * r["mean"], 1)]
        for k, r in by_sport[by_sport["size"] >= 50].sort_values("mean").iterrows()
    },
}
(HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")

# Dots on evenly spaced circles, dealt out clockwise from the top
INNER, OUTER, RINGS, CX, CY = 152, 300, 24, 306, 308
radii = np.linspace(INNER, OUTER, RINGS)
n = f["champions"]
counts = np.floor(radii / radii.sum() * n).astype(int)
counts[RINGS - (n - counts.sum()) :] += 1
dots = pd.DataFrame(
    [(r, 2 * np.pi * (i + 0.5) / c) for r, c in zip(radii, counts) for i in range(c)],
    columns=["r", "angle"],
).sort_values(["angle", "r"])
dots["stage"] = np.repeat(table.index.to_numpy(), table.champions)
dots["x"] = CX + dots.r * np.sin(dots.angle)
dots["y"] = CY + dots.r * np.cos(dots.angle)

ss.enable()
alt.data_transformers.disable_max_rows()
COLOR = {1: ss.BLUE, 2: ss.SKY, 3: ss.SLATE, 4: ss.INK}
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[0, H], nice=False), axis=None)


def text(x, y, lines, size=14, color=ss.SLATE, weight="normal", align="left"):
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y]}))
        .mark_text(
            text=lines,
            fontSize=size,
            color=color,
            fontWeight=weight,
            align=align,
            baseline="middle",
            lineHeight=round(size * 1.35),
        )
        .encode(X, Y)
    )


def rule(y, color=ss.MIST, width=1):
    d = pd.DataFrame({"x": [690], "x2": [W], "y": [y]})
    return alt.Chart(d).mark_rule(color=color, strokeWidth=width).encode(X, Y, x2="x2:Q")


layers = [
    alt.Chart(dots)
    .mark_circle(size=19, opacity=1)
    .encode(X, Y, color=alt.Color("stage:N", scale=ss.fixed(COLOR), legend=None)),
    text(CX, CY + 22, f"{table.share[1]:.0%}", 72, ss.BLUE, "bold", "center"),
    text(CX, CY - 34, ["won gold at their", "first Games"], 17, ss.INK, "bold", "center"),
]
NAMES = {1: "First Games", 2: "Second Games", 3: "Third Games", 4: "Fourth or later"}
SHARE_X, TRY_X, WIN_X = 905, 1040, W
layers += [
    text(690, 538, ["When they won", "their first gold"], 13),
    text(SHARE_X, 538, ["Share of", "champions"], 13, align="right"),
    text(TRY_X, 538, ["Competed with", "no gold yet"], 13, align="right"),
    text(WIN_X, 538, ["Won gold", "that time"], 13, ss.INK, "bold", "right"),
    rule(498, ss.SLATE),
]
for k, r in table.iterrows():
    y = 466 - (k - 1) * 58
    layers += [
        alt.Chart(pd.DataFrame({"x": [698], "y": [y]}))
        .mark_circle(size=230, color=COLOR[k], opacity=1)
        .encode(X, Y),
        text(716, y, NAMES[k], 17, ss.INK, "bold"),
        text(SHARE_X, y, f"{r.share:.0%}", 19, ss.BLUE if k == 1 else ss.INK, "bold", "right"),
        text(TRY_X, y, f"{int(r.tries):,}", 16, align="right"),
        text(WIN_X, y, f"{r.chance:.1%}", 22, ss.INK, "bold", "right"),
        rule(y - 29),
    ]
solo_pct = f["solo_events"]["chance_pct_by_stage"]
layers += [
    text(
        690,
        218,
        ["Counting team golds, the odds barely move.", "The chances run out."],
        18,
        ss.INK,
        "bold",
    ),
    text(
        690,
        164,
        [
            "With team golds in, about 1 in 20 athletes without a gold won one",
            f"at each stage. But only {f['missed_then_returned_pct']:.0f}% of those who missed out at their",
            f"first Games got a second try, so {f['debut_share_of_tries_pct']:.0f}% of all tries were first tries.",
        ],
        15,
    ),
    text(
        690,
        88,
        [
            "Events with one gold medallist differ: the second try did best.",
            f"There {solo_pct['1']}% won at their first Games, {solo_pct['2']}% at their second,",
            f"{solo_pct['3']}% at their third and {solo_pct['4']}% at their fourth or later.",
        ],
        15,
        ss.INK,
    ),
]

chart = ss.finish(
    alt.layer(*layers).properties(width=W, height=H),
    title=f"{table.share[1]:.0%} of Olympic champions won gold at their very first Games",
    subtitle=[
        f"Each dot is one of {n:,} Olympic champions, coloured by which of their own Games brought "
        "their first gold.",
        f"Summer and Winter athletes who debuted {FIRST}-{LAST}, followed to {END}.",
    ],
    note=[
        "Team golds count for every member. Counting only golds won alone, "
        f"{f['solo_first_games_pct']:.0f}% of {f['solo_champions']:,} champions won their first "
        "such gold at their first Games.",
        "In the last row an athlete counts once for each Games entered. A Summer and a Winter Games in "
        "the same year count as one.",
        "Athletes who return are not a random sample, so these odds do not show what experience "
        "is worth. Art Competitions are excluded.",
    ],
)
if __name__ == "__main__":
    ss.save(chart, HERE)
