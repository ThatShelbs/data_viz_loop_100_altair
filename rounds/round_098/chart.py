"""Parallel coordinates: Olympic nations on five measures, from team size to success rate."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST, MIN_MEDALS = 2004, 2016, 20
WIDTH, HEIGHT = 1200, 560
# measure: (x position, header lines, axis maximum, suffix, decimals in the value rows)
AXES = {
    "athletes": (250, ["Athletes", "sent"], 2400, "", 0),
    "entered": (440, ["Events", "entered"], 1200, "", 0),
    "medals": (630, ["Medals", "won"], 480, "", 0),
    "per100": (820, ["Medals per", "100 athletes"], 28, "", 1),
    "rate": (1010, ["Entered events", "that ended in a medal"], 48, "%", 0),
}
HIGHLIGHT = {"ETH": "Ethiopia", "KEN": "Kenya", "USA": "United States"}
COLOURS = {"ETH": ss.BLUE, "KEN": ss.SKY, "USA": ss.INK}
CONTEXT = {
    "CHN": "China",
    "RUS": "Russia",
    "JAM": "Jamaica",
    "GBR": "Great Britain",
    "ARG": "Argentina",
}
DISTANCE = [f"Athletics {s}'s {d} metres" for s in ("Men", "Women") for d in ("5,000", "10,000")]
# the same four races as the 2020 and 2024 rows spell them
DISTANCE_LATE = [
    f"Athletics {d} metres, {s}" for s in ("Men", "Women") for d in ("5,000", "10,000")
]
LATE = (2020, 2024)


def load():
    cols = ["id", "noc", "year", "season", "sport", "event", "medal"]
    d = pd.read_parquet("data/olympics.parquet", columns=cols).drop_duplicates()
    return d[(d.season == "Summer") & (d.sport != "Art Competitions")]


def fill_nations(d):
    """Blank nations taken from the same athlete's other rows at the same Games, if they agree."""
    known = d.dropna(subset=["noc"]).groupby(["id", "year"]).noc.agg(["nunique", "first"])
    known = known.loc[known["nunique"] == 1, "first"].rename("other").reset_index()
    filled = d.merge(known, on=["id", "year"], how="left")
    return filled.assign(noc=filled.noc.fillna(filled.other)).drop(columns="other")


def entries(d, first, last):
    """One row per nation, Games and event, with whether it won any medal there."""
    d = d[d.year.between(first, last)].assign(won=lambda f: f.medal.notna())
    return d.groupby(["noc", "year", "sport", "event"]).won.any().reset_index()


def measures(d, first, last):
    e = entries(d, first, last).groupby("noc").won
    d = d[d.year.between(first, last)]
    medals = d[d.medal.notna()].drop_duplicates(["year", "event", "medal", "noc"])
    t = pd.DataFrame(
        {
            "athletes": d.drop_duplicates(["id", "year", "noc"]).groupby("noc").size(),
            "entered": e.size(),
            "events_won": e.sum(),
            "medals": medals.groupby("noc").size(),
        }
    ).dropna()
    t["per100"] = 100 * t.medals / t.athletes
    t["rate"] = 100 * t.events_won / t.entered
    return t


def main():
    ss.enable()
    d = load()
    t = measures(d, FIRST, LAST)
    t = t[t.medals >= MIN_MEDALS]
    e = entries(d, FIRST, LAST)
    eth = e[e.noc == "ETH"]
    dist = eth[eth.event.isin(DISTANCE)]
    rest = eth[~eth.event.isin(DISTANCE)]
    usa = e[e.noc == "USA"]
    swim = usa[usa.sport == "Swimming"].won
    dry = usa[usa.sport != "Swimming"].won
    longer = measures(d, 1996, LAST)
    longer = longer[longer.medals >= 25]
    full = fill_nations(d)
    raw_late, full_late = (f[f.year.between(*LATE)] for f in (d, full))
    late, whole = measures(full, *LATE), measures(full, FIRST, LATE[1])
    coded_late, coded_whole = measures(d, *LATE), measures(d, FIRST, LATE[1])
    late_eth = entries(full, *LATE).query("noc == 'ETH'")
    late_dist = late_eth[late_eth.event.isin(DISTANCE_LATE)].won
    facts = {
        "nations": len(t),
        "ethiopia_share_of_us_entries_pct": round(100 * t.entered["ETH"] / t.entered["USA"], 1),
        "highlighted": {
            n: {k: round(float(v), 1) for k, v in t.loc[c].items()} for c, n in HIGHLIGHT.items()
        },
        "rank_by_rate": {n: int(t.rate.rank(ascending=False)[c]) for c, n in HIGHLIGHT.items()},
        "rank_by_medals": {
            n: int(t.medals.rank(ascending=False, method="min")[c]) for c, n in HIGHLIGHT.items()
        },
        "ethiopia_distance_entered": len(dist),
        "ethiopia_distance_won": int(dist.won.sum()),
        "ethiopia_other_entered": len(rest),
        "ethiopia_other_won": int(rest.won.sum()),
        "ethiopia_entries_in_athletics": int((eth.sport == "Athletics").sum()),
        "ethiopia_medal_wins_in_athletics": int(eth[eth.sport == "Athletics"].won.sum()),
        "usa_swimming_entered": len(swim),
        "usa_swimming_won": int(swim.sum()),
        "usa_swimming_rate": round(100 * swim.mean(), 1),
        "usa_without_swimming_rate": round(100 * dry.mean(), 1),
        "usa_sports_entered": int(usa.sport.nunique()),
        "median_rate": round(t.rate.median(), 1),
        "rate_1996_2016": {n: round(longer.rate[c], 1) for c, n in HIGHLIGHT.items()},
        "top_rate_1996_2016": longer.rate.idxmax(),
        "nations_1996_2016": len(longer),
        "late_2020_2024": {
            n: {
                "entered": int(late.entered[c]),
                "events_won": int(late.events_won[c]),
                "rate": round(late.rate[c], 1),
            }
            for c, n in HIGHLIGHT.items()
        },
        "rate_2004_2024": {n: round(whole.rate[c], 1) for c, n in HIGHLIGHT.items()},
        "as_coded_rate_2020_2024": {n: round(coded_late.rate[c], 1) for c, n in HIGHLIGHT.items()},
        "as_coded_rate_2004_2024": {n: round(coded_whole.rate[c], 1) for c, n in HIGHLIGHT.items()},
        "as_coded_usa_entered_2020_2024": int(coded_late.entered["USA"]),
        "as_coded_ethiopia_entered_2020_2024": int(coded_late.entered["ETH"]),
        "ethiopia_distance_entered_2020_2024": len(late_dist),
        "ethiopia_distance_won_2020_2024": int(late_dist.sum()),
        "blank_nation_rows_2020_2024_pct": round(100 * raw_late.noc.isna().mean(), 1),
        "blank_nation_medal_rows_2020_2024": int(raw_late[raw_late.noc.isna()].medal.notna().sum()),
        "blank_nation_rows_filled_pct": round(
            100 * (1 - full_late.noc.isna().sum() / raw_late.noc.isna().sum()), 1
        ),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=1), encoding="utf-8")

    x = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)
    y = alt.Y("share:Q", scale=alt.Scale(domain=[0, 1], nice=False), axis=None)
    long = t[list(AXES)].reset_index().melt("noc", var_name="measure")
    long["x"] = long.measure.map(lambda m: AXES[m][0])
    long["share"] = long.value / long.measure.map(lambda m: AXES[m][2])
    left, right = AXES["athletes"][0], AXES["rate"][0]

    def text(rows, **kw):
        kw = {"align": "left", "baseline": "middle", "fontSize": 13, "color": ss.INK} | kw
        frame = pd.DataFrame(rows, columns=["x", "share", "t"])
        return alt.Chart(frame).mark_text(**kw).encode(x=x, y=y, text="t:N")

    posts = pd.DataFrame({"x": [a[0] for a in AXES.values()], "share": 0, "top": 1})
    base = pd.DataFrame({"x": [left], "x2": [right], "share": [0]})
    ticks = [
        # labels sit just above their tick, except 21, which drops below Kenya's dot
        (pos + 6, q / 4 + (-10 if top * q / 4 == 21 else 8) / HEIGHT, f"{top * q / 4:,.0f}{suffix}")
        for pos, _, top, suffix, _ in AXES.values()
        for q in range(1, 5)
    ]
    marks = pd.DataFrame(
        [(p - 4, p + 4, q / 4) for p, *_ in AXES.values() for q in range(1, 5)],
        columns=["x", "x2", "share"],
    )
    layers = [
        alt.Chart(base).mark_rule(color=ss.SLATE).encode(x=x, x2="x2", y=y),
        alt.Chart(long[~long.noc.isin(HIGHLIGHT)])
        .mark_line(color=ss.SLATE, strokeWidth=1.2, opacity=0.28)
        .encode(x=x, y=y, detail="noc:N"),
        alt.Chart(posts).mark_rule(color=ss.SLATE).encode(x=x, y=y, y2="top"),
        alt.Chart(marks).mark_rule(color=ss.SLATE).encode(x=x, x2="x2", y=y),
    ]
    for code in ("USA", "KEN", "ETH"):
        one = long[long.noc == code]
        layers += [
            alt.Chart(one).mark_line(color=COLOURS[code], strokeWidth=4).encode(x=x, y=y),
            alt.Chart(one).mark_circle(color=COLOURS[code], size=110).encode(x=x, y=y),
        ]
    patches = pd.DataFrame(
        [(a - 1, a + 6.5 * len(s) + 1, v - 7 / HEIGHT, v + 7 / HEIGHT) for a, v, s in ticks],
        columns=["x", "x2", "share", "top"],
    )
    layers.insert(
        2, alt.Chart(patches).mark_rect(color=ss.WHITE).encode(x=x, x2="x2", y=y, y2="top")
    )
    layers.append(text(ticks, fontSize=11, color=ss.SLATE))
    end = t.rate / AXES["rate"][2]
    nudge = {"KEN": 0.014, "USA": -0.018, "CHN": 0.012, "RUS": -0.018}
    for code, name in {**HIGHLIGHT, **CONTEXT}.items():
        strong = code in HIGHLIGHT
        layers.append(
            text(
                [(right + 46, end[code] + nudge.get(code, 0), f"{name} {t.rate[code]:.0f}%")],
                fontWeight="bold" if strong else "normal",
                fontSize=14 if strong else 12,
                color=ss.BLUE if code == "ETH" else ss.INK if strong else ss.SLATE,
            )
        )
    f, after = facts, facts["late_2020_2024"]
    layers += [
        text([(0, 0.97, "One line, one nation")], fontWeight="bold"),
        text(
            [
                (0, 0.97 - 0.033 * (i + 1), s)
                for i, s in enumerate(
                    [
                        "Follow it from left to",
                        "right. Every scale",
                        "starts at zero.",
                        f"Grey: the other {len(t) - 3} nations",
                        f"with {MIN_MEDALS} or more medals.",
                    ]
                )
            ],
            color=ss.SLATE,
            fontSize=12,
        ),
        text([(0, 0.62, "Where Ethiopia won")], fontWeight="bold", color=ss.BLUE),
        text(
            [
                (0, 0.62 - 0.033 * (i + 1), s)
                for i, s in enumerate(
                    [
                        "It won a medal in all",
                        f"{f['ethiopia_distance_won']} of its 5,000 m and",
                        "10,000 m events, men's",
                        "and women's. In all its",
                        f"other events: {f['ethiopia_other_won']} of {f['ethiopia_other_entered']}.",
                    ]
                )
            ],
            color=ss.SLATE,
            fontSize=12,
        ),
        text([(0, 0.35, "The lead did not last")], fontWeight="bold"),
        text(
            [
                (0, 0.35 - 0.033 * (i + 1), s)
                for i, s in enumerate(
                    [
                        "At the 2020 and 2024",
                        "Games Ethiopia won a",
                        f"medal in {after['Ethiopia']['events_won']} of {after['Ethiopia']['entered']} events",
                        f"({after['Ethiopia']['rate']:.0f}%), the US in {after['United States']['events_won']}",
                        f"of {after['United States']['entered']} ({after['United States']['rate']:.0f}%).",
                    ]
                )
            ],
            color=ss.SLATE,
            fontSize=12,
        ),
    ]
    plot = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)

    def strip(rows, height):
        frame = pd.DataFrame(rows, columns=["x", "row", "t", "color", "weight", "align"])
        row = alt.Y("row:Q", scale=alt.Scale(domain=[height, 0], nice=False), axis=None)
        parts = [
            alt.Chart(g)
            .mark_text(align=a, baseline="middle", fontSize=14, fontWeight=w, color=c)
            .encode(x=x, y=row, text="t:N")
            for (c, w, a), g in frame.groupby(["color", "weight", "align"])
        ]
        return alt.layer(*parts).properties(width=WIDTH, height=height)

    heads = [
        (pos, 10 + 18 * i, s, ss.INK, "bold", "center")
        for pos, lines, *_ in AXES.values()
        for i, s in enumerate(lines)
    ]
    table = []
    for i, (code, name) in enumerate(HIGHLIGHT.items()):
        colour = ss.BLUE if code == "ETH" else ss.INK
        table.append((0, 14 + 25 * i, name, colour, "bold", "left"))
        for k, (pos, _, _, suffix, dec) in AXES.items():
            value = f"{t.loc[code, k]:,.{dec}f}{suffix}"
            table.append(
                (pos, 14 + 25 * i, value, colour, "bold" if k == "rate" else "normal", "center")
            )
    chart = alt.vconcat(strip(heads, 40), plot, strip(table, 80), spacing=10)
    h = f["highlighted"]
    chart = ss.finish(
        chart,
        title=[
            f"In {FIRST}-{LAST} Ethiopia won a medal in {h['Ethiopia']['rate']:.0f}% of the Olympic events it entered,",
            f"more often than the US ({h['United States']['rate']:.0f}%)",
        ],
        subtitle=[
            f"The {len(t)} nations with {MIN_MEDALS} or more medals, totals for the four Summer Games of 2004-2016.",
            f"The US led on size and total medals. Ethiopia, with {h['Ethiopia']['entered']:.0f} entries to its {h['United States']['entered']:,.0f}, led on success rate.",
        ],
        note=[
            "Events entered: one per nation, event and Games, however many athletes it had there. A team medal counts once. "
            "Medals are as recorded in the athlete data, so some later stripped may remain.",
            f"Why the lines stop at 2016: {f['blank_nation_rows_2020_2024_pct']:.0f}% of the 2020 and 2024 rows name no nation, and none of those rows has a medal, "
            "so leaving them out inflates success rates.",
            "The 2020 and 2024 figures fill blanks from the same athlete's other rows at those Games "
            f"({f['blank_nation_rows_filled_pct']:.0f}% of blanks could be filled). Ethiopia's figures are the same without this.",
            f"Over 2004-2024 Ethiopia and Kenya are level at {f['rate_2004_2024']['Ethiopia']:.0f}%, the US at {f['rate_2004_2024']['United States']:.0f}%. "
            f"Over 1996-2016: Ethiopia {f['rate_1996_2016']['Ethiopia']:.0f}%, the US {f['rate_1996_2016']['United States']:.0f}%. "
            f"With only {h['Ethiopia']['entered']:.0f} entries, a few results would move Ethiopia's rate.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
