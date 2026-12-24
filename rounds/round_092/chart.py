"""Do more nations win Olympic medals only because there are more medals? A rarefaction test."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.special import gammaln

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
BREAKUPS = {
    "URS": "AIN RUS UKR BLR KAZ UZB GEO ARM AZE KGZ TJK TKM MDA EST LAT LTU".split(),
    "YUG": "SRB CRO SLO BIH KOS MKD MNE".split(),
    "TCH": "CZE SVK".split(),
}
WHOLE = {new: old for old, parts in BREAKUPS.items() for new in parts}


def log_choose(a, b):
    return gammaln(a + 1) - gammaln(b + 1) - gammaln(a - b + 1)


def expected_nations(counts, n):
    """Mean number of different nations among n medals drawn at random without replacement."""
    total = counts.sum()
    rest = counts[total - counts >= n]
    return float(len(counts) - np.exp(log_choose(total - rest, n) - log_choose(total, n)).sum())


def curve(counts, name):
    n = np.unique(np.append(np.arange(0, counts.sum(), 6), counts.sum()))
    return pd.DataFrame({"n": n, "nations": [expected_nations(counts, k) for k in n], "g": name})


m = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
m = m[(m.season == "Summer") & m.year.ge(1952)]
by_year = {y: g.groupby("noc").total.sum().astype(int) for y, g in m.groupby("year")}
seoul, paris = by_year[1988], by_year[2024]
whole = paris.groupby(paris.index.map(lambda c: WHOLE.get(c, c))).sum()
cut, last = int(seoul.sum()), int(paris.sum())
paris_cut, whole_cut = (expected_nations(c.values, cut) for c in (paris, whole))

rng = np.random.default_rng(92)
pool = np.repeat(np.arange(len(paris)), paris.values)
draws = [len(np.unique(rng.choice(pool, cut, replace=False))) for _ in range(4000)]
low, high = np.percentile(draws, [2.5, 97.5])

facts = {
    "nations_1988": len(seoul),
    "medals_1988": cut,
    "nations_2024": len(paris),
    "medals_2024": last,
    "extra_medals": last - cut,
    "extra_nations": len(paris) - len(seoul),
    "nations_2024_at_equal_medals": round(paris_cut, 1),
    "range95_2024_at_equal_medals": [int(low), int(high)],
    "nations_2024_old_borders": len(whole),
    "nations_2024_old_borders_at_equal_medals": round(whole_cut, 1),
    "from_extra_medals": round(len(paris) - paris_cut, 1),
    "from_breakups": round(paris_cut - whole_cut, 1),
    "from_wider_spread": round(whole_cut - len(seoul), 1),
    "pct_from_extra_medals": round(100 * (len(paris) - paris_cut) / (len(paris) - len(seoul))),
    "at_450_medals_by_games": {
        str(y): round(expected_nations(c.values, 450), 1) for y, c in by_year.items()
    },
    "extra_medals_part_by_games": {
        str(y): round(len(c) - expected_nations(c.values, cut), 1)
        for y, c in by_year.items()
        if y > 1988
    },
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
f = facts

ss.enable()
XMAX = 1330
x = alt.X(
    "n:Q",
    scale=alt.Scale(domain=[0, XMAX], nice=False),
    axis=alt.Axis(
        values=[0, 200, 400, 600, 800, 1000],
        format=",d",
        grid=False,
        title="Medals handed out, in random order",
        titleAnchor="start",
    ),
)
y = alt.Y(
    "nations:Q",
    scale=alt.Scale(domain=[0, 100], nice=False),
    axis=alt.Axis(
        values=[0, 20, 40, 60, 80, 100],
        grid=False,
        title=["Different nations", "holding a medal"],
        titleAngle=0,
        titleAlign="left",
        titleAnchor="end",
        titleX=-34,
        titleY=-34,
    ),
)


def line(data, **mark):
    return alt.Chart(data).mark_line(**mark).encode(x=x, y=y, detail="g:N")


def segment(x1, y1, x2, y2, **mark):
    d = pd.DataFrame({"n": [x1], "nations": [y1], "n2": [x2], "nations2": [y2]})
    return alt.Chart(d).mark_rule(**mark).encode(x=x, y=y, x2="n2:Q", y2="nations2:Q")


def text(px, py, label, **mark):
    d = pd.DataFrame({"n": [px], "nations": [py], "t": [label]})
    style = {"align": "left", "baseline": "middle", "fontSize": 13, "color": ss.SLATE, **mark}
    return alt.Chart(d).mark_text(**style).encode(x=x, y=y, text="t:N")


grid = pd.DataFrame({"nations": [0, 20, 40, 60, 80, 100], "n": 0, "n2": 1050})
older = pd.concat([curve(by_year[y_].values, str(y_)) for y_ in range(1952, 1988, 4)])
ends = pd.DataFrame({"n": [cut, last], "nations": [len(seoul), len(paris)], "g": ["a", "b"]})
bold = {"fontWeight": "bold", "color": ss.INK}
big = {"fontWeight": "bold", "fontSize": 22}
layers = [
    alt.Chart(grid).mark_rule(color=ss.MIST).encode(x=x, x2="n2:Q", y=y),
    line(older, color=ss.SLATE, opacity=0.3, strokeWidth=1.2),
    segment(cut, 0, cut, len(seoul), color=ss.SLATE, strokeDash=[3, 4], strokeWidth=1.2),
    segment(cut, paris_cut, last, paris_cut, color=ss.SLATE, strokeDash=[3, 4], strokeWidth=1.2),
    line(curve(whole.values, "whole"), color=ss.BLUE, strokeWidth=2, strokeDash=[7, 4]),
    line(curve(paris.values, "2024"), color=ss.BLUE, strokeWidth=4),
    line(curve(seoul.values, "1988"), color=ss.INK, strokeWidth=4),
    segment(cut, len(seoul), cut, whole_cut, color=ss.SLATE, strokeWidth=6, opacity=0.55),
    segment(cut, whole_cut, cut, paris_cut, color=ss.SLATE, strokeWidth=6),
    segment(last, paris_cut, last, len(paris), color=ss.PINE, strokeWidth=9),
    alt.Chart(ends)
    .mark_point(size=130, opacity=1)
    .encode(
        x=x, y=y, color=alt.Color("g:N", scale=ss.fixed({"a": ss.INK, "b": ss.BLUE}), legend=None)
    ),
    text(
        last,
        97.5,
        f"Paris 2024: {len(paris)} nations, {last:,} medals",
        **bold | {"align": "right", "color": ss.BLUE, "fontSize": 15},
    ),
    text(
        cut + 16, 50.5, f"Seoul 1988: {len(seoul)} nations, {cut} medals", **bold | {"fontSize": 15}
    ),
    text(last + 18, 90.8, f"+{f['from_extra_medals']}", color=ss.PINE, **big),
    text(last + 78, 91.8, "from the extra", **bold | {"color": ss.PINE}),
    text(last + 78, 88.9, f"{f['extra_medals']} medals", **bold | {"color": ss.PINE}),
    text(cut + 16, 83, f"+{f['from_breakups']}", color=ss.INK, **big),
    text(cut + 88, 84.4, "from three countries", **bold),
    text(cut + 88, 81.5, "breaking up", **bold),
    text(cut + 16, 65.5, f"+{f['from_wider_spread']}", color=ss.INK, **big),
    text(cut + 88, 66.9, "from medals spreading", **bold),
    text(cut + 88, 64, "to more of the world", **bold),
    text(last + 18, 79, "2024 if the Soviet Union,"),
    text(last + 18, 76.1, "Yugoslavia and Czechoslovakia"),
    text(last + 18, 73.2, "were still one team each"),
    text(cut + 12, 4, f"Equal footing: {cut} medals from each Games"),
    text(400, 28, "Thin lines: the nine Games of 1952-1984"),
]
chart = alt.layer(*layers).properties(width=1240, height=640)
chart = ss.finish(
    chart,
    title=[
        f"{f['extra_medals']} extra medals explain only {f['from_extra_medals']:.0f} of the {f['extra_nations']} nations",
        "added to the Summer Olympic medal table since 1988",
    ],
    subtitle=[
        "Imagine handing out each Games' medals in random order. Each curve shows how many different nations hold one so far, on average.",
        f"Stop Paris 2024 at the {cut} medals of Seoul 1988, and about {paris_cut:.0f} nations would still have one, not {len(seoul)}.",
    ],
    note=[
        f"The rise of {f['extra_nations']} is net, and the three parts add up to it. In 95% of random draws of {cut} Paris medals, {int(low)} to {int(high)} nations held one.",
        "One medal per event, as in the official table. Nations are the teams listed there: Paris includes the refugee team and the neutral athletes (counted with the Soviet Union in the dashed line).",
        "East and West Germany were two teams in 1988 and are one in 2024; that loss is inside the wider-spread part.",
    ],
)
ss.save(chart, HERE)
