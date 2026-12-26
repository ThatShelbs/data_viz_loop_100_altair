"""Riding is mixed: do women win the medals their numbers predict? Running surplus by discipline."""

import json
from math import comb
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
START = {"Dressage": 1952, "Eventing": 1964, "Jumping": 1956}  # first Games with a woman entered
RUN = 2000
# Two riders carry a second, shorter name from 2020 on.
SAME = {
    "Isabell Werth": "Isabelle Regina Werth",
    "Charlotte Dujardin": "Charlotte Susan Jane Dujardin",
}


def riders():
    """One row per rider per individual equestrian event, from the first Games with a woman."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.sport.str.contains("Equest") & (o.year >= 1952) & ~o.event.str.contains("Team")]
    name = o.event.str.extract("(Dressage|Jumping|Three-Day|Eventing)")[0]
    o = o.assign(discipline=name.replace("Three-Day", "Eventing"), woman=o.sex == "F")
    first = o[o.woman].groupby("discipline").year.min()
    assert first.to_dict() == START
    return o[o.year >= o.discipline.map(START)].drop_duplicates(["id", "games", "event"])


def balance(r):
    """Per discipline and Games: riders, medals to women, medals expected, running difference."""
    r = r.assign(won=r.medal.notna(), womens=r.medal.notna() & r.woman)
    g = r.groupby(["discipline", "year"], as_index=False).agg(
        riders=("id", "size"), women=("woman", "sum"), medals=("won", "sum"), won=("womens", "sum")
    )
    assert (g.medals == 3).all()
    g["expected"] = 3 * g.women / g.riders
    g["running"] = (g.won - g.expected).groupby(g.discipline).cumsum()
    return g


def main():
    ss.enable()
    r = riders()
    g = balance(r)
    d = g[g.discipline == "Dressage"]
    run, early = d[d.year >= RUN], d[d.year <= 1984]
    winners = r[(r.discipline == "Dressage") & (r.year >= RUN) & r.medal.notna()]
    odds = 1.0
    for row in run.itertuples():
        odds *= comb(row.riders, 3) / comb(int(row.women), 3)
    totals = g.groupby("discipline")[["riders", "women", "medals", "won", "expected"]].sum()
    facts = {
        "run_medals": int(run.medals.sum()),
        "run_won_by_women": int(run.won.sum()),
        "run_riders": int(run.riders.sum()),
        "run_men": int((run.riders - run.women).sum()),
        "run_men_pct": round(100 * (1 - run.women.sum() / run.riders.sum())),
        "run_expected": round(run.expected.sum(), 1),
        "run_different_women": int(winners.name.replace(SAME).nunique()),
        "run_medals_by_noc": winners.noc.value_counts().to_dict(),
        "run_one_in_by_lot": round(odds, -3),
        "last_man_year": int(d[d.won < 3].year.max()),
        "early_medals": int(early.medals.sum()),
        "early_won": int(early.won.sum()),
        "early_expected": round(early.expected.sum(), 1),
        "low_1984": round(early.running.iloc[-1], 1),
        "by_discipline": totals.round(1).to_dict("index"),
        "end_balance": g.groupby("discipline").running.last().round(1).to_dict(),
        "women_pct_of_riders": (100 * totals.women / totals.riders).round().to_dict(),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))
    f, t = facts, facts["by_discipline"]

    xs = alt.Scale(domain=[1942, 2044], nice=False, zero=False)
    ys = alt.Scale(domain=[-4.4, 6], nice=False)

    def ex(field):
        return alt.X(field, type="quantitative", scale=xs, axis=None)

    signed = (
        "datum.value > 0 ? '+' + datum.value : datum.value < 0 ? '\u2212' + abs(datum.value) : '0'"
    )

    def ey(field):
        axis = alt.Axis(values=[-4, -2, 0, 2, 4, 6], labelExpr=signed, title=None, grid=False)
        return alt.Y(field, type="quantitative", scale=ys, axis=axis)

    def text(rows, y=ey, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", "fontSize": 14, **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=y("y"), text="t:N")

    def line(name, color, width, size):
        rows = g[g.discipline == name][["year", "running"]]
        base = alt.Chart(rows).encode(x=ex("year"), y=ey("running"))
        return base.mark_line(color=color, strokeWidth=width) + base.mark_point(
            color=color, size=size, opacity=1
        )

    band = pd.DataFrame({"a": [RUN - 2], "b": [2026]})
    shade = alt.Chart(band).mark_rect(color=ss.CLOUD).encode(x=ex("a"), x2="b")
    levels = pd.DataFrame({"y": [-4, -2, 2, 4, 6], "a": 1942, "b": 2026})
    grid = alt.Chart(levels).mark_rule(color=ss.MIST).encode(x=ex("a"), x2="b", y=ey("y"))
    zero = (
        alt.Chart(pd.DataFrame({"y": [0], "a": 1942, "b": 2026}))
        .mark_rule(color=ss.SLATE, strokeWidth=1.5)
        .encode(x=ex("a"), x2="b", y=ey("y"))
    )

    def ends(name, y, color):
        k = t[name]
        body = f"Women won {k['won']:.0f} of {k['medals']:.0f}\nTheir numbers predict {k['expected']:.1f}"
        return [
            text([(2027, y, name)], fontSize=17, fontWeight="bold", color=color),
            text([(2027, y - 0.45, body)], fontSize=13, color=ss.SLATE, baseline="top", dy=-6),
        ]

    top = alt.layer(
        shade,
        grid,
        zero,
        line("Jumping", ss.SLATE, 2.5, 35),
        line("Eventing", ss.SKY, 2.5, 35),
        line("Dressage", ss.PINE, 5, 90),
        *ends("Dressage", f["end_balance"]["Dressage"] + 0.3, ss.PINE),
        *ends("Eventing", f["end_balance"]["Eventing"] + 0.5, ss.INK),
        *ends("Jumping", f["end_balance"]["Jumping"], ss.SLATE),
        text(
            [(1943, 5.6, "Above zero: more medals so far than their numbers predict")],
            fontSize=13,
            color=ss.SLATE,
        ),
        text(
            [(1943, -3.72, "Below zero: fewer medals so far than their numbers predict")],
            fontSize=13,
            color=ss.SLATE,
        ),
        text(
            [(1981, 5.25, f"{RUN}-2024: a clean sweep")],
            fontSize=16,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text(
            [
                (
                    1981,
                    4.8,
                    f"Women won all {f['run_medals']} medals.\nTheir numbers predict {f['run_expected']}.",
                )
            ],
            baseline="top",
            dy=-6,
            color=ss.SLATE,
        ),
        text(
            [(1953, -2.35, "1952-1984: the reverse")], fontSize=16, fontWeight="bold", color=ss.PINE
        ),
        text(
            [
                (
                    1953,
                    -2.8,
                    f"Women won {f['early_won']} of {f['early_medals']} medals.\nTheir numbers predict {f['early_expected']}.",
                )
            ],
            baseline="top",
            dy=-6,
            color=ss.SLATE,
        ),
    ).properties(width=1220, height=470)

    # Strip: every individual medal, gold-silver-bronze from left to right within each Games.
    rows = {"Dressage": 3, "Eventing": 2, "Jumping": 1}
    m = r[r.medal.notna()].copy()
    m["x"] = m.year + m.medal.map({"Gold": -1.1, "Silver": 0.0, "Bronze": 1.1})
    m["row"] = m.discipline.map(rows)
    m["who"] = m.woman.map({True: "Women", False: "Men"})

    def ry(field):
        scale = alt.Scale(domain=[-0.1, 3.6], nice=False)
        return alt.Y(field, type="quantitative", scale=scale, axis=None)

    dots = (
        alt.Chart(m[["x", "row", "who"]])
        .mark_point(size=125, opacity=1)
        .encode(
            x=ex("x"),
            y=ry("row"),
            color=alt.Color(
                "who:N", scale=ss.fixed({"Women": ss.PINE, "Men": ss.BLUE}), legend=None
            ),
        )
    )
    years = sorted(g.year.unique())
    strip = alt.layer(
        shade,
        dots,
        text([(1949, v, k) for k, v in rows.items()], y=ry, align="right", fontWeight="bold"),
        text(
            [(int(y), 0.15, str(y)) for y in years],
            y=ry,
            align="center",
            fontSize=12,
            color=ss.SLATE,
        ),
        text(
            [(2027, 3, f"{f['run_medals']} in a row")],
            y=ry,
            fontSize=16,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text(
            [(2027, 2.0, "\u25cf Won by a woman")],
            y=ry,
            fontSize=13,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text(
            [(2027, 1.4, "\u25cf Won by a man")],
            y=ry,
            fontSize=13,
            fontWeight="bold",
            color=ss.BLUE,
        ),
    ).properties(width=1220, height=130)

    chart = ss.finish(
        alt.vconcat(top, strip, spacing=10),
        title=[
            f"Women have won the last {f['run_medals']} individual dressage medals,",
            f"though {f['run_men_pct']}% of the riders were men",
        ],
        subtitle=[
            "Individual riding events at the Summer Games, 1952-2024, where men and women compete "
            "against each other.",
            f"The {f['run_men_pct']}% is {f['run_men']} of the {f['run_riders']} dressage riders in "
            f"{RUN}-2024, counting each rider once per Games.",
            "Lines: running total of medals won by women, minus the number their share of the riders "
            "predicts. Dots: every medal, in the order gold, silver, bronze.",
        ],
        note=[
            "Each discipline starts at the first Games with a woman entered (dressage 1952, jumping "
            "1956, eventing 1964). Team events are left out.",
            "Event names change after 2016; the three disciplines were matched by name across the "
            "change.",
            f"The {f['run_medals']} medals went to {f['run_different_women']} different women, most of "
            "them from Germany, Britain and the Netherlands. The gap is a pattern, not proof of a cause.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
