"""Height gap between the two partners in Olympic pairs skating and ice dance, by Games."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STEP = 50  # px per Games
EARLY, LATE = [1964, 1968], [2010, 2014]


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    return o[(o.sport == "Figure Skating") & o.year.between(1964, 2014)].drop_duplicates()


def couples(o):
    """One row per couple per Games: the man and the woman entered under the same team name."""
    f = o[o.event.str.contains("Pairs|Ice Dancing")]
    f = f.assign(disc=np.where(f.event.str.contains("Danc"), "dance", "pairs"))
    keep = ["disc", "year", "team", "name", "height"]
    men, women = f.loc[f.sex == "M", keep], f.loc[f.sex == "F", keep]
    c = men.merge(women, on=["disc", "year", "team"], suffixes=("_m", "_f"), validate="1:1")
    c["gap"] = (c.height_m - c.height_f).astype(float)
    return c


def mean(s):
    return round(float(s.mean()), 1)


def main():
    ss.enable()
    o = load()
    every = couples(o)
    c = every.dropna(subset=["gap"]).copy()
    pairs, dance = c[c.disc == "pairs"], c[c.disc == "dance"]
    p0, p1 = pairs[pairs.year.isin(EARLY)], pairs[pairs.year.isin(LATE)]
    d0, d1 = dance[dance.year.isin([1976, 1980])], dance[dance.year.isin(LATE)]
    solo = o[o.event.str.contains("Singles") & o.height.notna()]

    def solo_gap(years):
        s = solo[solo.year.isin(years)].groupby("sex").height.mean()
        return round(float(s["M"] - s["F"]), 1)

    rng = np.random.default_rng(49)
    boot = [
        np.median(rng.choice(p1.gap, len(p1))) - np.median(rng.choice(p0.gap, len(p0)))
        for _ in range(4000)
    ]
    widest = pairs.loc[pairs.gap.idxmax()]
    level = pairs.loc[pairs.gap.idxmin()]
    facts = {
        "pairs_median_gap_1964_68": float(p0.gap.median()),
        "pairs_median_gap_2010_14": float(p1.gap.median()),
        "pairs_median_rise_ci95": [round(float(v), 1) for v in np.percentile(boot, [2.5, 97.5])],
        "pairs_mean_gap_1964_68": mean(p0.gap),
        "pairs_mean_gap_2010_14": mean(p1.gap),
        "pairs_n_1964_68": len(p0),
        "pairs_n_2010_14": len(p1),
        "pairs_entered_1964_68": int(((every.disc == "pairs") & every.year.isin(EARLY)).sum()),
        "pairs_men_mean_height": [mean(p0.height_m), mean(p1.height_m)],
        "pairs_women_mean_height": [mean(p0.height_f), mean(p1.height_f)],
        "dance_median_gap_1976_80": float(d0.gap.median()),
        "dance_median_gap_2010_14": float(d1.gap.median()),
        "dance_mean_gap": [mean(d0.gap), mean(d1.gap)],
        "dance_n": [len(d0), len(d1)],
        "singles_mean_gap_1964_68": solo_gap(EARLY),
        "singles_mean_gap_2010_14": solo_gap(LATE),
        "pairs_share_under_10cm": [
            round(100 * float((p0.gap < 10).mean())),
            round(100 * float((p1.gap < 10).mean())),
        ],
        "pairs_min_gap_2010_14": float(p1.gap.min()),
        "widest": [widest.name_m, widest.name_f, int(widest.year), float(widest.gap)],
        "widest_heights": [float(widest.height_m), float(widest.height_f)],
        "level": [level.name_m, level.name_f, int(level.year), float(level.gap)],
        "couples_with_heights": {"pairs": len(pairs), "dance": len(dance)},
        "couples_entered": {k: int(v) for k, v in every.disc.value_counts().items()},
        "by_games": {
            d: {
                int(y): {
                    "n": len(g),
                    "entered": int(((every.disc == d) & (every.year == y)).sum()),
                    "median": float(g.gap.median()),
                }
                for y, g in t.groupby("year")
            }
            for d, t in (("pairs", pairs), ("dance", dance))
        },
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(facts, ensure_ascii=False))

    sy = alt.Scale(domain=[0, 54], nice=False)

    def panel(t, color, left):
        years = sorted(t.year.unique())
        pos = {y: i for i, y in enumerate(years)}
        sx = alt.Scale(domain=[-0.6, len(years) - 0.4], nice=False, zero=False)
        t = t.sort_values(["year", "gap", "team"]).assign(i=lambda d: d.year.map(pos))
        # Fixed left-to-right spread so couples with the same gap do not hide each other.
        t["x"] = t.i + ((t.groupby("year").cumcount() * 0.382) % 1 - 0.5) * 0.52
        b = t.groupby("i").gap.describe().reset_index()
        b.columns = ["i", "n", "mean", "sd", "lo", "q1", "med", "q3", "hi"]
        b["a"], b["b"] = b.i - 0.34, b.i + 0.34
        axis = alt.Axis(
            values=[0, 10, 20, 30, 40],
            labelExpr="datum.value + ' cm'" if left else "''",
            title=None,
        )

        def ex(f):
            return alt.X(f, type="quantitative", scale=sx, axis=None)

        def ey(f):
            return alt.Y(f, type="quantitative", scale=sy, axis=axis)

        def text(rows, **mark):
            df = pd.DataFrame(rows, columns=["x", "y", "t"])
            mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
            return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

        def line(rows, **mark):
            df = pd.DataFrame(rows, columns=["x", "x2", "y", "y2"])
            return alt.Chart(df).mark_rule(**mark).encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")

        base = alt.Chart(b)
        marks = [
            base.mark_rule(color=color, strokeWidth=1.5).encode(x=ex("i"), y=ey("lo"), y2="q1"),
            base.mark_rule(color=color, strokeWidth=1.5).encode(x=ex("i"), y=ey("q3"), y2="hi"),
            base.mark_rect(color=ss.WHITE).encode(x=ex("a"), x2="b", y=ey("q1"), y2="q3"),
            base.mark_rect(color=color, fillOpacity=0.2, stroke=color, strokeWidth=1).encode(
                x=ex("a"), x2="b", y=ey("q1"), y2="q3"
            ),
            base.mark_rule(color=color, strokeWidth=4.5).encode(x=ex("a"), x2="b", y=ey("med")),
            # Above the median bar, white-filled, so couples on the median stay visible.
            alt.Chart(t)
            .mark_point(
                shape="circle", fill=ss.WHITE, stroke=color, strokeWidth=1.2, size=24, opacity=1
            )
            .encode(x=ex("x"), y=ey("gap")),
        ]
        labels = [
            text(
                [(i, -1.8, str(y)) for y, i in pos.items()],
                align="center",
                fontSize=13,
                color=ss.INK,
            ),
            text(
                [(r.i, -3.7, f"{int(r.n)}") for r in b.itertuples()],
                align="center",
                fontSize=11,
                color=ss.SLATE,
            ),
        ]
        last = len(years) - 2

        def era(first, final, color):
            """Shaded bands over the first and last two Games, headed by their pooled medians."""
            ends = pd.DataFrame({"x": [-0.5, last - 0.5], "x2": [1.5, last + 1.5]})
            ends = ends.assign(y=0, y2=54)
            mid, top = [0.5, last + 0.5], {"align": "center"}
            band = (
                alt.Chart(ends)
                .mark_rect(color=ss.MIST, opacity=0.55)
                .encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
            )
            return [
                band,
                text(
                    [(mid[0], 52, f"{first[0]} median"), (mid[1], 52, f"{final[0]} median")],
                    fontSize=12,
                    color=ss.SLATE,
                    **top,
                ),
                text(
                    [(mid[0], 49.3, f"{first[1]:g} cm"), (mid[1], 49.3, f"{final[1]:g} cm")],
                    fontSize=24,
                    fontWeight="bold",
                    color=color,
                    **top,
                ),
            ]

        return marks, labels, era, text, line, t, ex, ey, len(years) * STEP

    f = facts
    marks, labels, era, text, line, t, ex, ey, width = panel(pairs, ss.BLUE, True)
    e, g = f["pairs_median_gap_1964_68"], f["pairs_median_gap_2010_14"]
    who = t[t.gap.isin([t.gap.max(), t.gap.min()])]
    ring = (
        alt.Chart(who)
        .mark_point(filled=False, stroke=ss.INK, strokeWidth=1.8, size=90, opacity=1)
        .encode(x=ex("x"), y=ey("gap"))
    )
    wx = float(who.loc[who.gap.idxmax(), "x"])
    lx = float(who.loc[who.gap.idxmin(), "x"])
    small = {"fontSize": 12, "color": ss.SLATE}
    left = (
        alt.layer(
            *era(("1960s", e), ("2010s", g), ss.BLUE),
            *marks,
            ring,
            *labels,
            line([(wx - 0.18, 10.95, 41.3, 44.6)], color=ss.SLATE, strokeWidth=1),
            text(
                [
                    (
                        10.85,
                        45.4,
                        f"Widest gap, {widest.gap:.0f} cm: Simon Shnapir ({widest.height_m:.0f} cm)\n"
                        f"and Marissa Castelli ({widest.height_f:.0f} cm), United States",
                    )
                ],
                **small,
                align="right",
            ),
            line([(lx + 0.18, 1.75, 0.0, 1.6)], color=ss.SLATE, strokeWidth=1),
            text(
                [(1.85, 1.9, "No gap: Vivian and Ronald Joseph, United States, both 159 cm")],
                **small,
            ),
        )
        .properties(width=width, height=600)
        .properties(
            title=alt.TitleParams(
                "Pairs skating",
                subtitle="Partners perform overhead lifts and throws",
                fontSize=18,
                color=ss.BLUE,
                subtitleFontSize=13,
                offset=12,
            )
        )
    )
    marks, labels, era, *_, width = panel(dance, ss.SLATE, False)
    d = f["dance_median_gap_1976_80"], f["dance_median_gap_2010_14"]
    right = (
        alt.layer(
            *era(("1976-80", d[0]), ("2010s", d[1]), ss.SLATE),
            *marks,
            *labels,
        )
        .properties(width=width, height=600)
        .properties(
            title=alt.TitleParams(
                "Ice dance",
                subtitle="Olympic event since 1976; no overhead lifts or throws",
                fontSize=18,
                color=ss.SLATE,
                subtitleFontSize=13,
                offset=12,
            )
        )
    )
    chart = alt.hconcat(left, right, spacing=40)

    def cover(disc, year):
        g = f["by_games"][disc][year]
        return f"{g['n']} of {g['entered']}"

    chart = ss.finish(
        chart,
        title=(
            f"The height gap between Olympic pairs skaters grew from {e:g} cm "
            f"in the 1960s to {g:g} cm in the 2010s"
        ),
        subtitle=[
            "Man's height minus woman's height, in centimetres, for couples at the Winter Olympics, "
            "1964-2014. One dot is one couple. Box: middle half of couples; thick line: median;",
            "thin line: full range. Among singles skaters, the average gap between men and women did "
            f"not grow: {f['singles_mean_gap_1964_68']:.0f} cm in the 1960s, "
            f"{f['singles_mean_gap_2010_14']:.0f} cm in the 2010s.",
        ],
        note=[
            f"Small number under each year: couples with both heights recorded, "
            f"{len(pairs)} of {f['couples_entered']['pairs']} in pairs and {len(dance)} of "
            f"{f['couples_entered']['dance']} in ice dance.",
            f"Coverage is thinner in the 1960s pairs baseline ({len(p0)} of "
            f"{f['pairs_entered_1964_68']} couples; {cover('pairs', 1964)} in 1964), and thinnest for "
            f"pairs in 1980 ({cover('pairs', 1980)}) and ice dance in 1976 ({cover('dance', 1976)}).",
            "1960s = 1964 and 1968; 2010s = 2010 and 2014. Medians pool both Games "
            f"({len(p0)} and {len(p1)} couples in pairs, {len(d0)} and {len(d1)} in ice dance). A couple "
            "counts once at each Games it entered. Stops at 2014: later entries do not say who "
            "skated with whom.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
