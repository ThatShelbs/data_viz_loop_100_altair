"""How much heavier did Olympians get, from the lightest to the heaviest? A shift function."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.stats import norm

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
THEN, NOW = [1960, 1964, 1968, 1972], [2004, 2008, 2012, 2016]
P = np.arange(5, 96)  # percentiles drawn
GRID = np.arange(20, 260, 0.4)
SMOOTH = 1.5  # kg, evens out weights recorded as round numbers


def percentiles(weight, w):
    """Weighted percentiles of a lightly smoothed distribution. w = weight of each value."""
    kg = pd.Series(np.asarray(w, float)).groupby(np.asarray(weight, float)).sum()
    cdf = norm.cdf((GRID[:, None] - kg.index.values) / SMOOTH) @ (kg.values / kg.sum())
    return np.interp(P / 100, cdf, GRID)


def compare(d):
    a, b = d[d.year.isin(THEN)], d[d.year.isin(NOW)]
    shared = set(a.sport) & set(b.sport)
    a2, b2 = a[a.sport.isin(shared)], b[b.sport.isin(shared)]
    mix = b2.sport.map(a2.sport.value_counts() / b2.sport.value_counts())
    then, now = percentiles(a.weight, np.ones(len(a))), percentiles(b.weight, np.ones(len(b)))
    same = percentiles(b2.weight, mix) - percentiles(a2.weight, np.ones(len(a2)))
    return a, b, pd.DataFrame({"p": P, "then": then, "now": now, "gain": now - then, "same": same})


def interval(a, b, rng, n=200):
    """95% bootstrap interval of the gain at the 10th and 90th percentiles."""
    x, y = a.weight.values, b.weight.values
    out = []
    for _ in range(n):
        g = percentiles(rng.choice(y, len(y)), np.ones(len(y))) - percentiles(
            rng.choice(x, len(x)), np.ones(len(x))
        )
        out.append([g[5], g[85], g[85] - g[5]])
    lo, hi = np.percentile(out, [2.5, 97.5], axis=0).round(1)
    return {k: [lo[i], hi[i]] for i, k in enumerate(["light", "heavy", "difference"])}


def main():
    ss.enable()
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.sport != "Art Competitions")].drop_duplicates(["id", "year"])
    late = round(100 * o[o.year > NOW[-1]].weight.notna().mean())
    o = o[o.year.isin(THEN + NOW)]
    rng = np.random.default_rng(64)
    facts, curves = {"years_apart": NOW[0] - THEN[0], "coverage_2020_2024_pct": late}, {}
    for sex, who in (("M", "men"), ("F", "women")):
        d = o[o.sex == sex]
        a, b, c = compare(d[d.weight.notna()])
        curves[sex] = c
        q = c.set_index("p")
        by = d[d.weight.notna()].assign(now=lambda x: x.year.isin(NOW))
        t = by.groupby(["sport", "now"]).weight.quantile([0.1, 0.9]).unstack([1, 2])
        n = by.groupby(["sport", "now"]).size().unstack(fill_value=0)
        t = t[(n.min(axis=1) >= 100).reindex(t.index)]
        wider = (t[True][0.9] - t[False][0.9]) > (t[True][0.1] - t[False][0.1])
        facts[who] = {
            "n_then": len(a),
            "n_now": len(b),
            "coverage_then_pct": round(100 * len(a) / d.year.isin(THEN).sum()),
            "coverage_now_pct": round(100 * len(b) / d.year.isin(NOW).sum()),
            "table": q.loc[[10, 25, 50, 75, 90]].round(1).to_dict("index"),
            "gain_pct_p10": round(100 * q.gain[10] / q.then[10], 1),
            "gain_pct_p90": round(100 * q.gain[90] / q.then[90], 1),
            "ci95": interval(a, b, rng),
            "sports_with_100_each": len(t),
            "sports_where_heavy_end_gained_more": int(wider.sum()),
            "share_100kg_then_pct": round(100 * (a.weight >= 100).mean(), 1),
            "share_100kg_now_pct": round(100 * (b.weight >= 100).mean(), 1),
        }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=float), encoding="utf-8")
    print(json.dumps(facts, default=float))

    xs, ys = alt.Scale(domain=[0, 100], nice=False), alt.Scale(domain=[-4, 13], nice=False)

    def ex(f="p"):
        axis = alt.Axis(
            values=[10, 25, 50, 75, 90],
            grid=False,
            title=None,
            labelExpr="{10:'10th',25:'25th',50:'Middle',75:'75th',90:'90th'}[datum.value]",
            labelFontSize=13,
        )
        return alt.X(f, type="quantitative", scale=xs, axis=axis)

    def ey(f, left=True):
        signed = "datum.value > 0 ? '+' + datum.value + ' kg' : datum.value < 0 ? '\u2212' + -datum.value + ' kg' : '0'"
        axis = alt.Axis(values=[-3, 0, 3, 6, 9, 12], title=None, labelExpr=signed, labels=left)
        return alt.Y(f, type="quantitative", scale=ys, axis=axis)

    def panel(sex, who, color):
        c, f, left = curves[sex], facts[who], sex == "M"
        t = f["table"]

        def text(rows, **mark):
            mark = {
                "align": "left",
                "baseline": "middle",
                "lineBreak": "\n",
                "fontSize": 13,
                **mark,
            }
            df = pd.DataFrame(rows, columns=["p", "y", "t"])
            return alt.Chart(df).mark_text(**mark).encode(x=ex(), y=ey("y", left), text="t:N")

        base = alt.Chart(c).encode(x=ex())
        area = base.mark_area(color=color, opacity=0.16).encode(y=ey("gain", left))
        line = base.mark_line(color=color, strokeWidth=5).encode(y=ey("gain", left))
        same = base.mark_line(color=ss.INK, strokeWidth=2, strokeDash=[6, 5]).encode(
            y=ey("same", left)
        )
        zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color=ss.SLATE, strokeWidth=1.5)
        ends = c[c.p.isin([10, 90])]
        dots = alt.Chart(ends).mark_point(
            color=color, size=190, opacity=1, stroke=ss.WHITE, strokeWidth=2
        )

        def kg(v):
            return f"+{v:.1f} kg"

        layers = [
            area,
            zero.encode(y=ey("y", left)),
            same,
            line,
            dots.encode(x=ex(), y=ey("gain", left)),
            text(
                [(p, t[p]["gain"] + (1.0 if left else 1.4), kg(t[p]["gain"])) for p in (10,)]
                + [(81, t[90]["gain"] + 0.7, kg(t[90]["gain"]))],
                align="center",
                fontSize=22,
                fontWeight="bold",
                color=color,
                dy=-6,
            ),
        ]
        ax = alt.layer(*layers).properties(
            width=560,
            height=430,
            title=alt.TitleParams(
                who.capitalize(), fontSize=18, color=color, anchor="start", frame="group", offset=6
            ),
        )
        cells = pd.DataFrame(
            [
                (p, r, s)
                for p in t
                for r, s in (("a", f"{t[p]['then']:.1f} kg"), ("b", f"{t[p]['now']:.1f} kg"))
            ],
            columns=["p", "r", "t"],
        )
        row = alt.Y("r:N", scale=alt.Scale(domain=["a", "b"]), axis=None)
        if left:
            names = "{a:'1960-72',b:'2004-16'}[datum.value]"
            row = alt.Y(
                "r:N",
                scale=alt.Scale(domain=["a", "b"]),
                axis=alt.Axis(title=None, labelExpr=names, labelFontSize=13),
            )
        table = (
            alt.Chart(cells)
            .mark_text(fontSize=15)
            .encode(
                x=alt.X("p:Q", scale=xs, axis=None),
                y=row,
                text="t:N",
                color=alt.condition("datum.r == 'b'", alt.value(color), alt.value(ss.SLATE)),
            )
            .properties(width=560, height=58)
        )
        return ax, table, text

    m_ax, m_tab, mt = panel("M", "men", ss.BLUE)
    f_ax, f_tab, ft = panel("F", "women", ss.PINE)
    notes = [
        mt([(3, 11.3, "How to read it")], fontWeight="bold", color=ss.INK),
        mt(
            [
                (
                    3,
                    10.75,
                    "Line up all the men by weight, then and now, and compare\n"
                    "the men standing in the same place in each line.",
                )
            ],
            color=ss.SLATE,
            baseline="top",
            dy=-4,
        ),
        mt([(2, -3.6, "\u2190 Lightest")], color=ss.SLATE),
        mt([(98, -3.6, "Heaviest \u2192")], align="right", color=ss.SLATE),
        ft([(2, -3.6, "\u2190 Lightest")], color=ss.SLATE),
        ft([(98, -3.6, "Heaviest \u2192")], align="right", color=ss.SLATE),
        ft(
            [(3, 11.3, "Dashed: if the mix of sports had not changed")],
            fontWeight="bold",
            color=ss.INK,
        ),
        ft(
            [
                (
                    3,
                    10.75,
                    "New sports do not explain it: the heavy end\nstill gains more, among men and women.",
                )
            ],
            color=ss.SLATE,
            baseline="top",
            dy=-4,
        ),
    ]
    m_ax = alt.layer(m_ax, *notes[:4])
    f_ax = alt.layer(f_ax, *notes[4:])
    body = alt.vconcat(
        alt.hconcat(m_ax, f_ax, spacing=50), alt.hconcat(m_tab, f_tab, spacing=50), spacing=4
    )
    g = facts["men"]["table"]
    chart = ss.finish(
        body,
        title=[
            f"In {NOW[0] - THEN[0]} years, the heavy end of the men's Olympic field",
            f"gained {g[90]['gain']:.0f} kg; the light end gained only {g[10]['gain']:.0f} kg",
        ],
        subtitle=[
            "Change in body weight between the Summer Games of 1960-72 and 2004-16, from the lightest "
            "athletes (left) to the heaviest (right).",
            "Light end (10th): heavier than 10% of the field. Heavy end (90th): heavier than 90% of it.",
        ],
        note=[
            f"Athletes with a recorded weight: {facts['men']['n_then']:,} men and "
            f"{facts['women']['n_then']:,} women in 1960-72, {facts['men']['n_now']:,} and "
            f"{facts['women']['n_now']:,} in 2004-16 (at least "
            f"{min(facts[w][k] for w in ('men', 'women') for k in ('coverage_then_pct', 'coverage_now_pct'))}% of "
            "competitors). Each counts once per Games.",
            "The lightest and heaviest 5% are not drawn. Gains use unrounded weights. Weights are lightly smoothed because many are "
            "recorded as round numbers.",
            "Dashed: sports held in both periods, with 2004-16 athletes weighted to the 1960-72 mix. "
            "Stops at 2016 because later weights are mostly missing.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
