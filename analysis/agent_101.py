"""Agent 101's own calculations and charts, for results/AGENT_101.md.

    uv run python -m analysis.agent_101

Reads results/scores/ (run analysis.analyze first), prints every number the essay uses that is not
in stats.json, and writes results/analysis/agent_101_*.png.
"""

import json
import sys

import altair as alt
import numpy as np
import pandas as pd
from scipy import stats

from analysis.analyze import CHART, INSIGHT, RES, clean, corr, load, partial, render
from src import slipstream as ss

RNG = np.random.default_rng(101)
STATS_FAMILY = "uncertainty and statistics"
PERIODS = ["1-25", "26-50", "51-75", "76-100"]


def rank_partial(d: pd.DataFrame, a: str, b: str, controls: list[np.ndarray]) -> dict:
    """Rank correlation of a and b after a straight-line fit on the controls is taken out of both."""
    x = np.column_stack([np.ones(len(d)), *controls])
    res = [(y := d[c].rank().to_numpy()) - x @ np.linalg.lstsq(x, y, rcond=None)[0] for c in (a, b)]
    r, df = np.corrcoef(*res)[0, 1], len(d) - np.linalg.matrix_rank(x) - 1
    return {"rho": r, "p": 2 * stats.t.sf(abs(r) * np.sqrt(df / (1 - r * r)), df)}


def shuffled(y: np.ndarray, n: int = 5000) -> dict:
    """What the running best and the ten-round mean do when the same scores come in random order."""

    def spread(v):
        m = np.convolve(v, np.ones(10) / 10, "valid")
        return m.max() - m.min()

    def records(v):
        return 1 + int((np.diff(np.maximum.accumulate(v)) > 0).sum())

    orders = [RNG.permutation(y) for _ in range(n)]
    return {
        "records": records(y),
        "records_expected_if_shuffled": np.mean([records(v) for v in orders]),
        "best_round": int(y.argmax()) + 1,
        "chance_best_comes_this_early": np.mean([v.argmax() <= y.argmax() for v in orders]),
        "range_of_ten_round_mean": spread(y),
        "chance_of_a_range_this_wide": np.mean([spread(v) >= spread(y) for v in orders]),
    }


def boot_rho(d: pd.DataFrame, a: str, b: str) -> list[float]:
    v = d[[a, b]].to_numpy()
    r = [stats.spearmanr(v[RNG.integers(0, len(v), len(v))])[0] for _ in range(2000)]
    return np.percentile(r, [2.5, 97.5]).tolist()


def cross_judge(long: pd.DataFrame, a: str, b: str) -> list[float]:
    """a from one judge, b from the other two, so one judge's mood cannot create the link."""
    p = {c: long.pivot(index="round", columns="judge_pass", values=c) for c in (a, b)}
    return [stats.spearmanr(p[a][k], p[b].drop(columns=k).mean(axis=1))[0] for k in (1, 2, 3)]


def numbers(long: pd.DataFrame, d: pd.DataFrame) -> dict:
    by = d.groupby("quarter")
    n: dict = {}
    n["order"] = {c: shuffled(d[c].to_numpy()) for c in ("insight", "chart")}
    n["change_over_100_rounds_95ci"] = {}
    s = json.loads((RES / "analysis" / "stats.json").read_text(encoding="utf-8"))
    for k, c in (("q1_insight", "insight"), ("q2_chart", "chart")):
        n["change_over_100_rounds_95ci"][c] = [v * 9.9 for v in s[k]["slope_95ci"]]
    n["rank_of_favourites"] = {
        "round_3_insight": int((d["insight"] > d.at[2, "insight"]).sum()) + 1,
        "round_1_chart": int((d["chart"] > d.at[0, "chart"]).sum()) + 1,
        "round_1_chart_score": d.at[0, "chart"],
    }

    hard, poster = d["bizarre"], (d["chart_impact"] >= 4.3) & (d["chart_clear"] >= 4.3)
    n["strange_and_hard"] = {
        "insight": d.loc[hard, "insight"].mean(),
        "insight_others": d.loc[~hard, "insight"].mean(),
    }
    n["very_clear_and_very_striking"] = {
        "rounds": d.loc[poster, "round"].tolist(),
        "by_quarter": poster.groupby(d["quarter"]).sum().tolist(),
        "deep": d.loc[poster, "insight_deep"].mean(),
        "deep_others": d.loc[~poster, "insight_deep"].mean(),
    }
    n["most_strange_score"] = d["strangeness"].max()
    n["unit_and_pictorial_by_quarter"] = (
        d[d["chart_family"] == "unit and pictorial"]
        .groupby("quarter")[["insight", "chart_impact"]]
        .mean()
        .to_dict("list")
    )
    n["deep_vs_clear"] = corr(d["insight_deep"], d["chart_clear"])
    n["deep_vs_clear_across_judges"] = cross_judge(long, "insight_deep", "chart_clear")
    deepest = d[d["insight_deep"] > 4.6]
    n["deepest"] = {
        "clarity_3.4_or_less_in_all": int((d["chart_clear"] < 3.4).sum()),
        "rounds": deepest["round"].tolist(),
        "clarity_3.4_or_less": int((deepest["chart_clear"] < 3.4).sum()),
        "fully_clear": int((deepest["chart_clear"] > 4.9).sum()),
        "fully_clear_in_all": int((d["chart_clear"] > 4.9).sum()),
        "best_depth_among_fully_clear": d.loc[d["chart_clear"] > 4.9, "insight_deep"].max(),
    }

    n["code"] = {
        "mean_lines_by_quarter": by["lines_code"].mean().tolist(),
        "mean_chars_by_quarter": by["chars_code"].mean().tolist(),
        "chars_per_line_by_quarter": (d["chars_code"] / d["lines_code"])
        .groupby(d["quarter"])
        .mean()
        .tolist(),
        "lines_vs_round_after_25": corr(
            d.loc[d["round"] > 25, "round"], d.loc[d["round"] > 25, "lines_code"]
        ),
        "lines_vs_clear": corr(d["lines_code"], d["chart_clear"]),
        "lines_vs_chart_round_held": partial(d, "lines_code", "chart", "round"),
        "by_third": d.groupby("length")[["lines_code", "insight", "chart"]]
        .agg(["mean", "min", "max", "count"])
        .pipe(lambda t: {k: {f"{a}_{b}": v for (a, b), v in r.items()} for k, r in t.iterrows()}),
    }

    ranks = d["round"].rank().to_numpy()
    family = [(d["chart_family"] == f).to_numpy(float) for f in d["chart_family"].unique()[1:]]
    rest = d[d["chart_family"] != STATS_FAMILY]
    n["sophistication"] = {
        "all": corr(d["sophistication"], d["insight"]),
        "rho_95ci": boot_rho(d, "sophistication", "insight"),
        "across_judges": cross_judge(long, "sophistication", "insight"),
        "round_and_family_held": rank_partial(d, "sophistication", "insight", [ranks, *family]),
        "without_statistics_family": corr(rest["sophistication"], rest["insight"]),
        "without_it_round_held": partial(rest, "sophistication", "insight", "round"),
        "by_criterion_round_held": {
            c: partial(d, "sophistication", c, "round") for c in INSIGHT + CHART
        },
    }

    has_truth = d["defect_tags"].fillna("").str.contains("truth")
    tags = d.assign(tag=d["defect_tags"].fillna("").str.split(";")).explode("tag")
    beat = d[d["round"] > 2].groupby("claims_to_beat_them")["overall"]
    n["process"] = {
        "defects_by_quarter": pd.crosstab(tags["tag"], tags["quarter"])
        .loc[["truth", "labelling", "craft"]]
        .T.to_dict("list"),
        "rounds_with_a_truth_defect": int(has_truth.sum()),
        "overall_if_claimed_to_beat": beat.mean().to_dict(),
        "claim_test_p": stats.mannwhitneyu(*[g for _, g in beat]).pvalue,
        "true_scores_of_4_or_5": int((long["insight_true"] >= 4).sum()),
        "true_scores": len(long),
    }
    return n


def by_round(d: pd.DataFrame, column: str, heading: str, color: str, labels: dict, dy: int):
    """Dots, ten-round mean and a few labelled rounds, on an axis that starts at zero."""
    e = d[["round", column]].copy()
    e["mean10"] = e[column].rolling(10, min_periods=10).mean()
    e["label"] = e["round"].map(labels)
    x = alt.X("round:Q", title="Round", axis=alt.Axis(grid=False, values=[1, 25, 50, 75, 100]))
    x = x.scale(domain=[0, 101], nice=False)
    top = 5.4 if column in ("insight", "chart") else 380
    y = alt.Y(f"{column}:Q", title=None, axis=alt.Axis(format=",d", values=TICKS[top]))
    y = y.scale(domain=[0, top], nice=False)
    base = alt.Chart(e, width=1040, height=240, title=alt.TitleParams(heading, fontSize=14))
    key = base.transform_filter("datum.label != null")
    return (
        base.mark_circle(color=color, opacity=0.3, size=45).encode(x, y)
        + base.mark_line(color=color, strokeWidth=3).encode(x, alt.Y("mean10:Q"))
        + key.mark_circle(color=ss.INK, size=70).encode(x, y)
        + key.mark_text(align="left", dx=-4, dy=dy, fontWeight="bold", color=ss.INK).encode(
            x, y, text="label:N"
        )
    )


TICKS = {5.4: [0, 1, 2, 3, 4, 5], 380: [0, 100, 200, 300]}


def draw_one(chart, name: str, *, note, **text) -> None:
    """render(), with a line that says where the scores come from above the standard footer."""
    source = "Scores, ratings and code counts: this game's blind judging and ledger, 100 rounds."
    render(chart, name, note=[*([note] if isinstance(note, str) else note), source], **text)


def draw(d: pd.DataFrame, n: dict) -> None:
    dots = "Dots are single rounds; the line is the mean of the last ten rounds."
    draw_one(
        alt.vconcat(
            by_round(d, "insight", "Insight score", ss.BLUE, {3: "Round 3, the best insight"}, -25),
            by_round(d, "chart", "Chart score", ss.PINE, {30: "Round 30, the best chart"}, -14),
            spacing=26,
        ),
        "agent_101_level",
        title=[
            "The best insight came in round 3 and the best chart in round 30.",
            "The average barely moved",
        ],
        subtitle="Average blind score of each round, on a scale where 1 is worst and 5 is best",
        note=f"Each score is the average of four criteria and three judges. {dots}",
    )

    # Forms by period
    names = {
        "sophistication": "Sophistication",
        "strangeness": "Strangeness",
        "chart_clear": "Clarity",
        "chart_impact": "Impact",
    }
    m = d.groupby("quarter")[list(names)].mean().reset_index().melt("quarter")
    m["period"], m["name"] = m["quarter"].map(dict(enumerate(PERIODS, 1))), m["variable"].map(names)
    m["text"] = m["value"].map("{:.2f}".format)
    panels = []
    for v, name in names.items():
        color = ss.BLUE if v in ("sophistication", "strangeness") else ss.SLATE
        base = alt.Chart(
            m[m["variable"] == v],
            width=225,
            height=300,
            title=alt.TitleParams(name, fontSize=15, color=color),
        ).encode(
            alt.X("period:O", sort=PERIODS, title="Rounds", axis=alt.Axis(labelAngle=0)),
            alt.Y("value:Q", title=None, axis=alt.Axis(values=[0, 1, 2, 3, 4, 5])).scale(
                domain=[0, 5], nice=False
            ),
        )
        panels.append(
            base.mark_bar(color=color, width=42)
            + base.mark_text(dy=14, fontWeight="bold", color=ss.WHITE).encode(text="text:N")
        )
    draw_one(
        alt.hconcat(*panels, spacing=34),
        "agent_101_forms",
        title=[
            "The chart forms grew fancier and a little stranger.",
            "Clarity and impact did not clearly change",
        ],
        subtitle="Average blind rating in each quarter of the game, 1 to 5",
        note=[
            "Blue: rises too steady to be easily put down to chance. Grey: changes that chance could explain.",
            "Sophistication and strangeness describe the form; they are not marks for quality.",
        ],
    )

    # Code
    t = d.groupby("length")[["insight", "chart"]].mean().reset_index().melt("length")
    order = ["Shortest third", "Middle third", "Longest third"]
    span = d.groupby("length")["lines_code"].agg(["min", "max"])
    t["label"] = t["length"].map(lambda k: f"{k}|{span.at[k, 'min']}-{span.at[k, 'max']} lines")
    sort = [t.loc[t["length"] == k, "label"].iloc[0] for k in order]
    t["text"] = t["value"].map("{:.2f}".format)
    bars = []
    for v, heading, color in (
        ("chart", "Chart score by length of script", ss.PINE),
        ("insight", "Insight score by length of script", ss.BLUE),
    ):
        base = alt.Chart(
            t[t["variable"] == v],
            width=485,
            height=190,
            title=alt.TitleParams(heading, fontSize=14),
        ).encode(
            alt.X(
                "label:O",
                sort=sort,
                title=None,
                axis=alt.Axis(labelAngle=0, labelExpr="split(datum.label, '|')"),
            ),
            alt.Y("value:Q", title=None, axis=alt.Axis(values=[0, 1, 2, 3, 4, 5])).scale(
                domain=[0, 5], nice=False
            ),
        )
        bars.append(
            base.mark_bar(color=color, width=80)
            + base.mark_text(dy=15, fontSize=14, fontWeight="bold", color=ss.WHITE).encode(
                text="text:N"
            )
        )
    draw_one(
        alt.vconcat(
            by_round(
                d,
                "lines_code",
                "Lines of code in each round's script",
                ss.SLATE,
                {73: "Longest: round 73, 343 lines"},
                -14,
            ),
            alt.hconcat(*bars, spacing=60),
            spacing=30,
        ),
        "agent_101_code",
        title="Scripts grew early, then levelled off. The longest scripts made slightly weaker charts",
        subtitle="Code without blank lines and comments. Scores are blind, 1 to 5",
        note=dots,
    )

    # Depth against clarity
    g = d.groupby([d["insight_deep"].round(2), d["chart_clear"].round(2)])
    c = g["round"].agg(["size", lambda v: ", ".join(map(str, v))]).reset_index()
    c.columns = ["deep", "clear", "n", "rounds"]
    c["key"] = c["deep"] > 4.6
    c["label"] = "Round" + pd.Series(np.where(c["n"] > 1, "s ", " ")) + c["rounds"]
    c["side"] = np.select([c["n"] > 2, c["clear"] < 2.9], ["above", "left"], "right")
    whole = alt.Axis(values=[0, 1, 2, 3, 4, 5], format="d")
    x = alt.X("clear:Q", title="Clarity of the chart, 1 to 5", axis=whole)
    y = alt.Y("deep:Q", title="Depth of the insight, 1 to 5", axis=whole)
    x, y = x.scale(domain=[0, 5.3], nice=False), y.scale(domain=[0, 5.6], nice=False)
    base = alt.Chart(c, width=1040, height=560).encode(x, y)
    layers = [
        alt.Chart(pd.DataFrame({"clear": [3.5], "deep": [0], "top": [4.55]}))
        .mark_rule(color=ss.SLATE, strokeDash=[4, 4])
        .encode(x, y, y2="top:Q"),
        base.mark_circle(opacity=1).encode(
            size=alt.Size("n:Q", legend=None).scale(domain=[0, 9], range=[0, 1300]),
            color=alt.Color("key:N", legend=None).scale(
                domain=[True, False], range=[ss.BLUE, ss.SKY]
            ),
        ),
        base.transform_filter("datum.n > 1")
        .mark_text(fontWeight="bold", fontSize=12)
        .encode(
            text="n:Q",
            color=alt.condition("datum.key", alt.value(ss.WHITE), alt.value(ss.INK)),
        ),
    ]
    for side, place in {
        "above": {"dy": -31},
        "left": {"align": "right", "dx": -13},
        "right": {"align": "left", "dx": 18},
    }.items():
        layers.append(
            base.transform_filter(f"datum.key && datum.side == '{side}'")
            .mark_text(fontWeight="bold", **place)
            .encode(text="label:N")
        )
    k = n["deepest"]
    for text, dx, align in (
        (f"Harder to read: {k['clarity_3.4_or_less_in_all']} rounds", -10, "right"),
        (f"Clearer: {100 - k['clarity_3.4_or_less_in_all']} rounds", 10, "left"),
    ):
        layers.append(
            alt.Chart(pd.DataFrame({"clear": [3.5], "deep": [0.5], "t": [text]}))
            .mark_text(align=align, dx=dx, color=ss.SLATE, fontSize=13)
            .encode(x, y, text="t:N")
        )
    draw_one(
        alt.layer(*layers),
        "agent_101_deep_clear",
        title="Nine of the 11 deepest insights came in harder-to-read charts",
        subtitle="All 100 rounds. Each circle is a pair of blind scores; a number inside counts the rounds that share it",
        note=[
            "Dark blue: rounds with an average depth score above 4.6. Averages of three judges.",
            "The dividing line, between scores of 3.33 and 3.67, was chosen after seeing the scores.",
        ],
    )

    # Sophistication
    j = d.assign(
        x=d["sophistication"] + RNG.uniform(-0.1, 0.1, len(d)),
        stat=d["chart_family"] == STATS_FAMILY,
    )
    base = alt.Chart(j, width=1040, height=500).encode(
        alt.X(
            "x:Q",
            title="Sophistication of the chart form: 1 is a textbook chart, 5 is custom-built",
            axis=whole,
        ).scale(domain=[0, 5.3], nice=False),
        alt.Y("insight:Q", title="Insight score, 1 to 5", axis=whole).scale(
            domain=[0, 5.3], nice=False
        ),
    )
    tag = pd.DataFrame(
        {
            "x": [4.09, 5.0, 2.42],
            "insight": [4.67, 4.5, 4.33],
            "t": ["Round 3", "Rounds 66, 71 and 85", "Round 40, a plain histogram"],
        }
    )
    key = pd.DataFrame(
        {
            "x": [0.25, 0.25],
            "insight": [1.7, 1.35],
            "stat": [True, False],
            "t": ["Statistics charts (11 rounds)", "All other families (89 rounds)"],
        }
    )
    color = alt.Color("stat:N", legend=None).scale(domain=[True, False], range=[ss.INK, ss.SKY])
    kb = alt.Chart(key).encode(x="x:Q", y="insight:Q")
    draw_one(
        base.transform_filter("!datum.stat").mark_circle(size=110, opacity=0.6).encode(color=color)
        + base.transform_filter("datum.stat").mark_circle(size=110, opacity=0.8).encode(color=color)
        + alt.Chart(tag)
        .mark_text(dy=-16, fontWeight="bold")
        .encode(x="x:Q", y="insight:Q", text="t:N")
        + kb.mark_circle(size=120).encode(color=color)
        + kb.mark_text(align="left", dx=12).encode(text="t:N"),
        "agent_101_advanced",
        title=[
            "Fancier forms went with slightly better insights,",
            "and statistics charts supply much of the link",
        ],
        subtitle="One dot per round; averages of three blind judges",
        note=[
            f"Link between the two scores (0 is none, 1 is perfect): {n['sophistication']['all']['rho']:.2f} for all rounds, {n['sophistication']['without_statistics_family']['rho']:.2f} without the statistics charts.",
            "Horizontal positions are nudged slightly so that equal ratings do not hide each other.",
        ],
    )


def main() -> None:
    ss.enable()
    long, _ = load()
    long["insight"] = long[INSIGHT].mean(axis=1)
    d = pd.read_csv(RES / "scores" / "merged.csv").sort_values("round").reset_index(drop=True)
    cuts = d["lines_code"].quantile([0, 1 / 3, 2 / 3, 1]).to_numpy()
    d["length"] = pd.cut(
        d["lines_code"],
        cuts,
        labels=["Shortest third", "Middle third", "Longest third"],
        include_lowest=True,
    ).astype(str)
    n = clean(numbers(long, d))
    print(json.dumps(n, indent=1))
    draw(d, n)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
