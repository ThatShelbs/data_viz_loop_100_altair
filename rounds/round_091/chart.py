"""Which race distances share athletes: a triangle of pairs for running and for freestyle."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
HALF = 50  # half-diagonal of one cell, in px
WIDTH, Y_MIN, Y_MAX = 1380, -62, 500
FIRST, LAST = 1988, 2016

RUN = [("100 m", ["100 metres"]), ("200 m", ["200 metres"]), ("400 m", ["400 metres"])]
RUN += [("800 m", ["800 metres"]), ("1,500 m", ["1,500 metres"]), ("5,000 m", ["5,000 metres"])]
RUN += [("10,000 m", ["10,000 metres"]), ("Marathon", ["Marathon"])]
SWIM = [(f"{d} m", [f"{d} metres Freestyle"]) for d in (50, 100, 200, 400)]
SWIM += [("800/1,500 m", ["800 metres Freestyle", "1,500 metres Freestyle"])]


def fields(df, sport, distances):
    """The set of athlete ids that raced each distance."""
    rows = df[df.sport == sport]
    out = {}
    for label, names in distances:
        events = [f"{sport} {who} {n}" for who in ("Men's", "Women's") for n in names]
        out[label] = set(rows[rows.event.isin(events)].id)
    return out


def pairs(sets, x0):
    """One row per pair of distances, with its place in the triangle."""
    names, rows = list(sets), []
    for i, a in enumerate(names):
        for j in range(i + 1, len(names)):
            b = names[j]
            both, small = len(sets[a] & sets[b]), min(len(sets[a]), len(sets[b]))
            pct = 100 * both / small
            rows.append(
                {
                    "pair": f"{a} and {b}",
                    "steps": j - i,
                    "both": both,
                    "smaller_field": small,
                    "pct": round(pct, 1),
                    "x": x0 + HALF * (1 + i + j),
                    "y": HALF * (j - i),
                    "size": 4 * HALF**2 * pct / 100,
                    # small diamonds carry their label underneath
                    "y_label": HALF * (j - i) - (0 if both == 0 or pct >= 14 else 24),
                    "label": "0" if both == 0 else "<1%" if pct < 1 else f"{pct:.0f}%",
                }
            )
    return pd.DataFrame(rows)


def base(df):
    return alt.Chart(df).encode(
        x=alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None),
        y=alt.Y("y:Q", scale=alt.Scale(domain=[Y_MIN, Y_MAX], nice=False), axis=None),
    )


def text(x, y, lines, size=13, color=ss.SLATE, weight="normal", align="left"):
    mark = base(pd.DataFrame({"x": [x], "y": [y]})).mark_text(
        text=lines, fontSize=size, color=color, fontWeight=weight, align=align,
        baseline="top", lineHeight=size + 6,
    )  # fmt: skip
    return mark


olympics = pd.read_parquet("data/olympics.parquet")
summer = olympics[(olympics.season == "Summer") & olympics.year.between(FIRST, LAST)]
earlier = olympics[(olympics.season == "Summer") & olympics.year.between(1948, 1984)]
run, swim = fields(summer, "Athletics", RUN), fields(summer, "Swimming", SWIM)
old = fields(earlier, "Athletics", RUN)
SWIM_X = 880
run_pairs, swim_pairs = pairs(run, 0), pairs(swim, SWIM_X)
cells = pd.concat([run_pairs, swim_pairs])

short = set().union(*[run[k] for k in ("100 m", "200 m", "400 m")])
long = set().union(*[v for k, v in run.items() if k not in ("100 m", "200 m", "400 m")])
wall = run_pairs[run_pairs.pair == "400 m and 800 m"].iloc[0]
next_run = run_pairs[(run_pairs.steps == 1) & (run_pairs.pair != wall.pair)]
next_swim = swim_pairs[swim_pairs.steps == 1]
# The key label goes above its small diamond, where the outlined block is wide
cells.loc[cells.pair == wall.pair, "y_label"] = wall.y + 23
crossers = run["400 m"] & run["800 m"]
# Held only in 1988 and 1992, so it has no cell; counted here to disclose what is left out
w3000 = summer[summer.event == "Athletics Women's 3,000 metres"]
w3000_ids = set(w3000.id)
assert set(w3000.year) == {1988, 1992} and not w3000_ids & short
old_either = old["400 m"] | old["800 m"]
won = summer[(summer.sport == "Athletics") & summer.id.isin(crossers) & summer.medal.notna()]
won = won[won.event.str.fullmatch(r"Athletics (Men|Women)'s (400|800) metres")]
assert won.empty and (short & long) == crossers  # both are stated on the chart
facts = {
    "medals_at_400_or_800_by_those_17": len(won),
    "runners_400_or_800": len(run["400 m"] | run["800 m"]),
    "runners_400_and_800": int(wall.both),
    "share_of_800_field_pct": float(wall.pct),
    "sprinters_100_200_400": len(short),
    "distance_runners_800_up": len(long),
    "runners_any_distance": len(short | long),
    "crossed_between_groups": len(short & long),
    "sprinters_100_200_who_ran_800": len((run["100 m"] | run["200 m"]) & run["800 m"]),
    "lowest_other_neighbour_running_pct": float(next_run.pct.min()),
    "lowest_neighbour_swimming_pct": float(next_swim.pct.min()),
    "highest_neighbour_swimming_pct": float(next_swim.pct.max()),
    "womens_3000_runners_left_out": len(w3000_ids),
    "womens_3000_runners_at_no_other_distance": len(w3000_ids - short - long),
    "runners_any_distance_with_womens_3000": len(short | long | w3000_ids),
    "runners_400_or_800_in_1948_1984": len(old_either),
    "games_in_1948_1984": int(earlier.year.nunique()),
    "games_in_1988_2016": int(summer.year.nunique()),
    "both_400_800_in_1948_1984": len(old["400 m"] & old["800 m"]),
    "share_400_800_in_1948_1984_pct": round(
        100 * len(old["400 m"] & old["800 m"]) / min(len(old["400 m"]), len(old["800 m"])), 1
    ),
    "field_sizes_running": {k: len(v) for k, v in run.items()},
    "field_sizes_swimming": {k: len(v) for k, v in swim.items()},
    "pairs_running": run_pairs[["pair", "both", "smaller_field", "pct"]].to_dict("records"),
    "pairs_swimming": swim_pairs[["pair", "both", "smaller_field", "pct"]].to_dict("records"),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8", newline="\n")

nodes = pd.DataFrame(
    [
        {"x": x0 + HALF * (1 + 2 * i), "y": 0, "name": k, "n": f"{len(v):,}"}
        for x0, sets in ((0, run), (SWIM_X, swim))
        for i, (k, v) in enumerate(sets.items())
    ]
)
# The block of cells that pair a sprint (100-400 m) with a longer race (800 m and up)
block = pd.DataFrame({"x": [300, 150, 400, 550, 300], "y": [0, 150, 400, 250, 0], "o": range(5)})

ss.enable()
label_y = alt.Y("y_label:Q", scale=alt.Scale(domain=[Y_MIN, Y_MAX], nice=False), axis=None)
outline = base(cells).mark_point(shape="diamond", size=4 * HALF**2, filled=True)
layers = [
    outline.encode(color=alt.value(ss.CLOUD), stroke=alt.value(ss.MIST)),
    base(cells[cells.both > 0])
    .mark_point(shape="diamond", filled=True, color=ss.SKY, opacity=1)
    .encode(size=alt.Size("size:Q", scale=None)),
    base(block).mark_line(color=ss.BLUE, strokeWidth=3, strokeJoin="round").encode(order="o:Q"),
    base(cells[cells.pair != wall.pair])
    .mark_text(fontSize=14, color=ss.INK)
    .encode(y=label_y, text="label"),
    base(cells[cells.pair == wall.pair])
    .mark_text(fontSize=20, fontWeight="bold", color=ss.BLUE)
    .encode(y=label_y, text="label"),
    base(nodes).mark_text(fontSize=14, fontWeight="bold", color=ss.INK, dy=20).encode(text="name"),
    base(nodes).mark_text(fontSize=12, color=ss.SLATE, dy=40).encode(text="n"),
    text(0, 490, ["On the track"], 18, ss.INK, "bold"),
    text(0, 462, ["Each diamond pairs the two distances", "at the foot of its diagonals"]),
    text(520, 440, ["The wall between 400 m and 800 m"], 15, ss.BLUE, "bold"),
    text(
        520,
        416,
        [
            f"Only {facts['crossed_between_groups']} of {facts['runners_any_distance']:,} "
            "runners at these eight distances raced",
            "on both sides of it. None won a medal at 400 m or 800 m.",
            f"The wall was lower in 1948-1984: {facts['both_400_800_in_1948_1984']} of "
            f"{facts['runners_400_or_800_in_1948_1984']:,} runners at",
            f"400 m or 800 m raced both, or {facts['share_400_800_in_1948_1984_pct']}% of the "
            "smaller field",
            f"against {facts['share_of_800_field_pct']}% in {FIRST}-{LAST} (ten Games against eight).",
        ],
    ),
    text(SWIM_X + 50, 490, ["In the pool (freestyle)"], 18, ss.INK, "bold"),
    text(
        SWIM_X + 50,
        462,
        [
            f"No wall: neighbouring distances share {next_swim.pct.min():.0f}% to "
            f"{next_swim.pct.max():.0f}%",
            "of the smaller field",
        ],
    ),
]
chart = alt.layer(*layers).properties(width=WIDTH, height=Y_MAX - Y_MIN)
chart = ss.finish(
    chart,
    title=f"Of {facts['runners_400_or_800']:,} Olympic 400 m and 800 m runners in "
    f"{FIRST}-{LAST}, only {facts['runners_400_and_800']} raced both",
    subtitle=[
        "How many athletes at one distance also raced the other, at any Summer Games "
        f"{FIRST}-{LAST}. Men and women, individual events.",
        "The more of a diamond is filled, the more athletes the two distances share "
        "(a full diamond would be 100%).",
    ],
    note=[
        "Shares are of whichever distance had fewer athletes; the number under each distance is "
        "how many athletes raced it.",
        "Left out: relays, hurdles, steeplechase, walks and the women's 3,000 m, a flat race held "
        "only in 1988 and 1992.",
        "The longest pool race was 800 m for women and 1,500 m for men. "
        "The women's 5,000 m began in 1996.",
        "The window opens in 1988, when the 50 m freestyle joined the programme, and closes in 2016 "
        "because event names and some athlete ids change after that.",
    ],
)
ss.save(chart, HERE)
