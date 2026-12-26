"""Percentile fan chart: body weight in the heaviest class, with and without an upper limit."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H, TOP = 560, 470, 175
SPORTS = {
    "Wrestling": [
        "Wrestling Men's Super-Heavyweight, Freestyle",
        "Wrestling Men's Super-Heavyweight, Greco-Roman",
    ],
    "Weightlifting": ["Weightlifting Men's Super-Heavyweight"],
}

ss.enable()
o = pd.read_parquet("data/olympics.parquet")
o = o[(o.season == "Summer") & o.year.between(1972, 2016)]

stats, raw = {}, {}
for sport, events in SPORTS.items():
    d = o[o.event.isin(events)].drop_duplicates(["id", "year"])
    raw[sport] = d
    g = d.groupby("year").weight
    q = g.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).unstack()
    q.columns = ["p10", "p25", "p50", "p75", "p90"]
    q["entered"], q["n"] = g.size(), g.count()
    q["at_120"] = d[d.weight == 120].groupby("year").size()
    q["over_120"] = d[d.weight > 120].groupby("year").size()
    q["spread"] = q.p90 - q.p10
    q["spread_text"] = [f"{int(v + 0.5)}" for v in q.spread]
    stats[sport] = q.fillna(0).reset_index()

wr, wl = (stats[s].set_index("year") for s in SPORTS)
YEARS = list(range(1972, 2017, 4))
X = alt.X(
    "year:Q",
    title=None,
    scale=alt.Scale(domain=[1970, 2018], nice=False),
    axis=alt.Axis(values=YEARS, format="d", grid=False),
)
YS = alt.Scale(domain=[0, TOP], nice=False)


def text(x, y, s, color=ss.SLATE, size=13, weight="normal", align="left"):
    return (
        alt.Chart(pd.DataFrame({"year": [x], "y": [y]}))
        .mark_text(
            text=s, color=color, fontSize=size, fontWeight=weight, align=align, lineHeight=18
        )
        .encode(X, alt.Y("y:Q", scale=YS))
    )


def panel(sport, color, heading, sub, extras, behind=()):
    d = stats[sport]
    base = alt.Chart(d).encode(X)
    y_axis = alt.Axis(values=list(range(0, 151, 25)), labelExpr="datum.value + ' kg'", title=None)
    outer = base.mark_area(color=color, opacity=0.22).encode(
        alt.Y("p10:Q", scale=YS, axis=y_axis), alt.Y2("p90:Q")
    )
    inner = base.mark_area(color=color, opacity=0.45).encode(alt.Y("p25:Q"), alt.Y2("p75:Q"))
    mid = base.mark_line(color=color, strokeWidth=3.5).encode(alt.Y("p50:Q"))
    main = alt.layer(outer, inner, *behind, mid, *extras).properties(
        width=W,
        height=H,
        title=alt.TitleParams(
            heading,
            subtitle=sub,
            fontSize=17,
            color=color,
            subtitleFontSize=13,
            subtitleLineHeight=18,
            subtitlePadding=4,
            frame="group",
            offset=8,
        ),
    )
    row = (
        base.mark_text(fontSize=14, fontWeight="bold", color=color)
        .encode(X.axis(None), text="spread_text:N")
        .properties(
            width=W,
            height=24,
            title=alt.TitleParams(
                "Weight gap in kg between the edges of the pale band",
                fontSize=12,
                color=ss.SLATE,
                fontWeight="normal",
                frame="group",
                offset=4,
            ),
        )
    )
    return alt.vconcat(main, row, spacing=14)


# Limits by Games: 130 kg in 1988-2000, 120 kg in 2004-2012.
# Drawn behind the median and wider than it, so the median stays visible where they coincide.
limits = pd.DataFrame({"x1": [1986.6, 2002.6], "x2": [2001.4, 2013.4], "y": [130, 120]})
limit = (
    alt.Chart(limits)
    .mark_rule(color=ss.INK, strokeWidth=5.5)
    .encode(alt.X("x1:Q"), alt.X2("x2:Q"), alt.Y("y:Q", scale=YS))
)
hit = int(wr.at_120[2004])
n04 = int(wr.n[2004])
wl_over, wl_n = int(wl.over_120[2004]), int(wl.n[2004])
drop = (
    alt.Chart(pd.DataFrame({"year": [2004], "y": [94], "y2": [112]}))
    .mark_rule(color=ss.SLATE, strokeWidth=1)
    .encode(X, alt.Y("y:Q", scale=YS), alt.Y2("y2:Q"))
)
wrestling_extras = [
    drop,
    text(1973, 68, ["Line: the middle athlete", "Dark band: middle half", "Pale band: middle 80%"]),
    text(1994, 137, "Limit 130 kg", ss.INK, 13, "bold", "center"),
    text(2008, 137, "Limit 120 kg", ss.INK, 13, "bold", "center"),
    text(1972, 157, "No limit", ss.INK, 13, "bold"),
    text(2004, 84, f"{hit} of {n04}", ss.BLUE, 28, "bold", "center"),
    text(
        2004,
        68,
        ["wrestlers in Athens were listed", "at exactly 120 kg"],
        ss.INK,
        13,
        "normal",
        "center",
    ),
]
lifting_extras = [
    text(1972, 168, "No limit, 1972-2016", ss.INK, 13, "bold"),
    text(2004, 84, f"{wl_over} of {wl_n}", ss.SLATE, 28, "bold", "center"),
    text(
        2004,
        68,
        ["lifters in Athens were listed", "at more than 120 kg"],
        ss.INK,
        13,
        "normal",
        "center",
    ),
]

body = alt.hconcat(
    panel(
        "Wrestling",
        ss.BLUE,
        "Wrestling: a limit arrives",
        "Super-heavyweight, freestyle and Greco-Roman together",
        wrestling_extras,
        [limit],
    ),
    panel(
        "Weightlifting",
        ss.SLATE,
        "Weightlifting: no limit",
        "Super-heavyweight",
        lifting_extras,
    ),
    spacing=56,
)

cover = {s: (int(stats[s].n.sum()), int(stats[s].entered.sum())) for s in SPORTS}
chart = ss.finish(
    body,
    title=[
        "Olympic wrestling limited its heaviest men to 120 kg.",
        f"In 2004, {hit} of the {n04} were listed at exactly that",
    ],
    subtitle="Body weight of men in the heaviest class at each Summer Games, 1972-2016, in kilograms.",
    note=[
        f"Weight is recorded for {cover['Wrestling'][0]} of {cover['Wrestling'][1]} wrestlers and "
        f"all {cover['Weightlifting'][0]} lifters. Weights per Games: wrestling "
        f"{wr.n.min()} to {wr.n.max()}, weightlifting {wl.n.min()} to {wl.n.max()}.",
        "The records often repeat one weight for an athlete's whole career, so some wrestlers appear "
        "above the limit. Some may list the limit itself, not a scale reading.",
        "In 2016 the limits were 125 kg (freestyle) and 130 kg (Greco-Roman). "
        "Limits come from the sport's rules, not from the data.",
    ],
)

facts = {
    "athens_wrestlers_at_120": hit,
    "athens_wrestlers_with_weight": n04,
    "athens_wrestlers_at_120_pct": round(100 * hit / n04, 1),
    "sydney_wrestlers_with_weight": int(wr.n[2000]),
    "beijing_wrestlers_at_120": int(wr.at_120[2008]),
    "beijing_wrestlers_with_weight": int(wr.n[2008]),
    "athens_lifters_over_120": wl_over,
    "athens_lifters_at_120": int(wl.at_120[2004]),
    "athens_lifters_with_weight": wl_n,
    "wrestlers_at_120_by_games": {int(y): int(v) for y, v in wr.at_120.items()},
    "wrestlers_over_120_by_games": {int(y): int(v) for y, v in wr.over_120.items()},
    "spread_p10_p90_wrestling": {int(y): round(v, 1) for y, v in wr.spread.items()},
    "spread_p10_p90_weightlifting": {int(y): round(v, 1) for y, v in wl.spread.items()},
    "median_wrestling": {int(y): float(v) for y, v in wr.p50.items()},
    "median_weightlifting": {int(y): float(v) for y, v in wl.p50.items()},
    "heaviest_wrestler_1972_1984_kg": float(raw["Wrestling"].query("year <= 1984").weight.max()),
    "heaviest_wrestler_1996_2016_kg": float(raw["Wrestling"].query("year >= 1996").weight.max()),
    "coverage": {s: {"with_weight": a, "entered": b} for s, (a, b) in cover.items()},
    "n_range": {s: [int(stats[s].n.min()), int(stats[s].n.max())] for s in SPORTS},
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
ss.save(chart, HERE)
