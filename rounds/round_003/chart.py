"""Do returning Olympians improve, or do the better ones return? Medal rate split into two moves."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STAGES = ["First", "Second", "Third", "Fourth"]


def careers():
    """One row per athlete per Games, for athletes who debuted 1948-1996, followed to 2016."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.sport != "Art Competitions") & (o.year <= 2016) & (o.year != 1906)]
    o = o.assign(won=o.medal.notna())
    g = o.groupby(["id", "sex", "year", "season"], as_index=False).won.max()
    g = g.sort_values(["id", "year"])
    g["n"] = g.groupby("id").cumcount() + 1
    g["total"] = g.groupby("id").n.transform("max")
    first = g.groupby("id")[["year", "season"]].transform("first")
    g["debut"], g["debut_season"] = first.year, first.season
    return g[g.debut.between(1948, 1996)]


def split(g):
    """Rates at Games 1 and 2: everyone, then the same returners twice."""
    one, two = g[g.n == 1], g[g.n == 2]
    a, b, c = one.won.mean(), one[one.total > 1].won.mean(), two.won.mean()
    return {
        "all_first": round(100 * a, 1),
        "returners_first": round(100 * b, 1),
        "returners_second": round(100 * c, 1),
        "share_from_who_returns": round(100 * (b - a) / (c - a)),
    }


def main():
    ss.enable()
    g = careers()
    stages = []
    for n in range(1, 5):
        now = g[g.n == n]
        back = now[now.total > n]
        stages.append(
            {
                "n": n,
                "athletes": len(now),
                "rate": 100 * now.won.mean(),
                "returners": len(back),
                "returner_rate": 100 * back.won.mean(),
            }
        )
    s = pd.DataFrame(stages)
    ret = g[(g.total > 1) & (g.n <= 2)].pivot(index="id", columns="n", values="won").astype(int)
    diff = (ret[2] - ret[1]).to_numpy()
    half = 1.96 * diff.std(ddof=1) / np.sqrt(len(diff))
    main_split = split(g)
    facts = {
        "stages": s.round(1).to_dict("records"),
        **main_split,
        "gain_total": round(100 * (g[g.n == 2].won.mean() - g[g.n == 1].won.mean()), 1),
        "gain_from_who_returns": round(s.returner_rate[0] - s.rate[0], 1),
        "same_athlete_change": round(100 * diff.mean(), 1),
        "same_athlete_change_ci95": [
            round(100 * (diff.mean() - half), 1),
            round(100 * (diff.mean() + half), 1),
        ],
        "return_pct_after_medal": round(100 * (g[(g.n == 1) & g.won].total > 1).mean(), 1),
        "return_pct_after_no_medal": round(100 * (g[(g.n == 1) & ~g.won].total > 1).mean(), 1),
        "by_group": {
            **{k: split(d) for k, d in g.groupby("sex")},
            **{k: split(d) for k, d in g.groupby("debut_season")},
            "debut_1948_1972": split(g[g.debut <= 1972]),
            "debut_1976_1996": split(g[g.debut > 1972]),
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    sx = alt.Scale(domain=[0.72, 4.35], nice=False, zero=False)
    sy = alt.Scale(domain=[0, 38], nice=False)

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=None)

    def ey(field):
        axis = alt.Axis(values=[0, 10, 20, 30], labelExpr="datum.value + '%'", title=None)
        return alt.Y(field, type="quantitative", scale=sy, axis=axis)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    p = s[s.n < 4].assign(x2=lambda d: d.n + 1, next_rate=s.rate.shift(-1))

    def step(rows, *, shaft, tip, line, gap, stop, opacity):
        """One arrow (who returns) and one line (same athletes, next Games) per row."""
        rows = rows.assign(
            tip=lambda d: d.returner_rate - gap, end=lambda d: d.returner_rate - stop
        )
        base = alt.Chart(rows).encode(x=ex("n"))
        return [
            base.mark_rule(color=ss.BLUE, strokeWidth=line, opacity=opacity).encode(
                x2="x2", y=ey("returner_rate"), y2="next_rate"
            ),
            base.mark_rule(color=ss.PINE, strokeWidth=shaft, opacity=opacity).encode(
                y=ey("rate"), y2="end"
            ),
            base.mark_point(shape="triangle-up", color=ss.PINE, size=tip, opacity=opacity).encode(
                y=ey("tip")
            ),
        ]

    # The headline is the first step, so it is heavy and solid; later steps are thin and faded.
    # The faded shaft stops at the base of its head, so the two do not overlap and darken.
    later = step(p[p.n > 1], shaft=4, tip=180, line=2.5, gap=0.55, stop=0.94, opacity=0.4)
    key = step(p[p.n == 1], shaft=12, tip=900, line=7, gap=1.15, stop=1.15, opacity=1)
    dots = (
        alt.Chart(s).mark_point(color=ss.INK, size=150, opacity=1).encode(x=ex("n"), y=ey("rate"))
    )
    r = s.set_index("n")
    everyone = [(n + 0.05, r.rate[n], f"{r.rate[n]:.1f}%") for n in r.index]
    returners = [(n, r.returner_rate[n] + 1.6, f"{r.returner_rate[n]:.1f}%") for n in (1, 2, 3)]
    names = [(n, -2.0, f"{STAGES[n - 1]} Games") for n in r.index]
    counts = [(n, -4.0, f"{r.athletes[n]:,} athletes") for n in r.index]
    f = facts
    w = {k: f["by_group"][k]["share_from_who_returns"] for k in ("Summer", "Winter")}
    bold = {"fontSize": 15, "fontWeight": "bold"}
    head = {"fontSize": 18, "fontWeight": "bold"}
    body = {"fontSize": 14, "color": ss.SLATE}
    who = (
        f"{f['gain_from_who_returns']} of the {f['gain_total']}-point gain "
        f"({f['share_from_who_returns']}%). The {r.returners[1]:,}\n"
        f"who returned had already won more often at\n"
        f"their first Games: {f['returners_first']}%, against {f['all_first']}% overall"
    )
    same = (
        f"{f['same_athlete_change']} of the {f['gain_total']} points: the same people went\n"
        f"from {f['returners_first']}% to {f['returners_second']}%"
    )
    slip = (
        f"From {r.returner_rate[3]:.1f}% at their third Games\nto {r.rate[4]:.1f}% at their fourth"
    )
    chart = alt.layer(
        *later,
        *key,
        dots,
        text(everyone[:2], **bold),
        text(everyone[2:], **bold, color=ss.SLATE),
        text(returners[:1], align="center", fontSize=18, fontWeight="bold", color=ss.PINE),
        text(returners[1:], align="center", fontSize=14, color=ss.PINE),
        text(names, align="center", **bold),
        text(counts, align="center", fontSize=13, color=ss.SLATE),
        text([(0.76, 28.7, "Who comes back")], **head, color=ss.PINE),
        text([(0.76, 27.2, who)], **body),
        text([(1.3, 18.6, "Same athletes, next Games")], **head, color=ss.BLUE),
        text([(1.3, 17.0, same)], **body),
        text(
            [(3.5, 33.4, "Later returners slip back")],
            fontSize=14,
            fontWeight="bold",
            color=ss.SLATE,
        ),
        text([(3.5, 32.1, slip)], fontSize=13, color=ss.SLATE),
    ).properties(width=1120, height=560)
    chart = ss.finish(
        chart,
        title=(
            "Second-time Olympians win medals more often, but "
            f"{f['share_from_who_returns']}% of the gain is who comes back"
        ),
        subtitle=[
            "Share of athletes winning at least one medal at their first, second, third and fourth "
            "Olympics. Athletes who debuted 1948-1996, followed to 2016.",
            "Black dots: everyone competing at that stage. Green arrows: the jump when only those "
            "who will return are counted. Blue lines: those same athletes at their next Games.",
        ],
        note=[
            "A medal in any event counts, team events included. Art Competitions are excluded. "
            f"By season of debut, the share from who comes back is {w['Summer']}% for Summer and "
            f"{w['Winter']}% for Winter.",
            "Medallists are likelier to return, so some lucky first results fade; that can hide a "
            "real gain from experience. The split describes averages, not causes.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
