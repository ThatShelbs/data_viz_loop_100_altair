"""Merge the blind scores with the key and the ledger; compute what Agent 101's questions need.

    uv run python -m analysis.analyze

Writes results/scores/merged.csv, results/analysis/stats.json, stats.md and draft charts.
Agreement between judges is reported first: a trend in scores judges do not agree on means little.
"""

import json
import sys
from itertools import combinations
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy import stats

from src import slipstream as ss

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "results" / "analysis"
INSIGHT = ["insight_true", "insight_non_obvious", "insight_matters", "insight_deep"]
CHART = ["chart_clear", "chart_fit", "chart_craft", "chart_impact"]
RATINGS = ["sophistication", "strangeness"]
NUMBERS = INSIGHT + CHART + RATINGS
RNG = np.random.default_rng(20261223)


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    files = sorted((RES / "scores").glob("pass_*_batch_*.json"))
    long = pd.concat(
        [
            pd.DataFrame(json.loads(f.read_text(encoding="utf-8"))).assign(
                judge_pass=int(f.stem[5])
            )
            for f in files
        ],
        ignore_index=True,
    )
    assert long[NUMBERS].isin(range(1, 6)).all().all(), "a score is not an integer from 1 to 5"
    assert long["form"].isin(["help", "neutral", "in_the_way"]).all()
    key = pd.read_csv(ROOT / "sealed" / "blind_key.csv", dtype={"id": str})
    long = long.merge(key, on="id", validate="many_to_one")
    counts = long.groupby("round")["judge_pass"].nunique()
    print(
        f"{len(files)} batches, {len(counts)} rounds, scores per round {counts.min()}-{counts.max()}"
    )
    ledger = pd.read_csv(RES / "ledger.csv")
    mean = long.groupby("round")[NUMBERS].mean()
    mean["insight"], mean["chart"] = mean[INSIGHT].mean(axis=1), mean[CHART].mean(axis=1)
    mean["overall"] = (mean["insight"] + mean["chart"]) / 2
    votes = long.pivot_table(
        index="round", columns="form", values="id", aggfunc="count", fill_value=0
    )
    votes = votes.reindex(columns=["help", "neutral", "in_the_way"], fill_value=0).add_prefix(
        "form_"
    )
    merged = ledger.merge(mean.reset_index(), on="round").merge(votes.reset_index(), on="round")
    return long, merged


def icc(long: pd.DataFrame, column: str) -> dict:
    """ICC(1,1) for one judge and ICC(1,k) for the mean of the three; batches were re-drawn."""
    table = long.pivot(index="round", columns="judge_pass", values=column).dropna()
    n, k = table.shape
    between = k * table.mean(axis=1).var(ddof=1)
    within = table.sub(table.mean(axis=1), axis=0).pow(2).to_numpy().sum() / (n * (k - 1))
    single = (between - within) / (between + (k - 1) * within)
    rho = np.mean([stats.spearmanr(table[a], table[b])[0] for a, b in combinations(table, 2)])
    exact = np.mean([(table[a] - table[b]).abs().le(1).mean() for a, b in combinations(table, 2)])
    return {
        "icc_one_judge": single,
        "icc_mean_of_three": (between - within) / between,
        "mean_pairwise_spearman": rho,
        "within_one_point": exact,
    }


def plateau_fit(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Best break for 'straight line, then flat'. Returns (break, residual sum of squares)."""
    breaks = np.unique(x)[4:-4]
    z = np.minimum(x[:, None], breaks[None, :])
    z = z - z.mean(axis=0)
    y = y - y.mean()
    rss = y @ y - (y @ z) ** 2 / np.square(z).sum(axis=0)
    return float(breaks[rss.argmin()]), float(rss.min())


def trend(d: pd.DataFrame, column: str) -> dict:
    x, y = d["round"].to_numpy(float), d[column].to_numpy(float)
    n = len(d)
    line = stats.linregress(x, y)
    rss_flat = np.square(y - y.mean()).sum()
    rss_line = np.square(y - line.intercept - line.slope * x).sum()
    brk, rss_plateau = plateau_fit(x, y)

    def aicc(rss: float, k: int) -> float:
        return n * np.log(rss / n) + 2 * k + 2 * k * (k + 1) / (n - k - 1)

    boot, slopes = [], []
    for _ in range(1000):
        i = RNG.integers(0, n, n)
        boot.append(plateau_fit(x[i], y[i])[0])
        slopes.append(np.polyfit(x[i], y[i], 1)[0])
    best = d.sort_values("round")[column].cummax()
    record = d.sort_values("round").loc[best > best.shift(fill_value=-1), "round"].tolist()
    q1, q4 = y[x <= 25], y[x > 75]
    pooled = np.sqrt((q1.var(ddof=1) + q4.var(ddof=1)) / 2)
    late = d[d["round"] > brk]
    after = stats.linregress(late["round"], late[column]) if len(late) > 5 else None
    return {
        "slope_per_10_rounds": line.slope * 10,
        "slope_95ci": [float(v) * 10 for v in np.percentile(slopes, [2.5, 97.5])],
        "p_value": line.pvalue,
        "r2_line": line.rvalue**2,
        "aicc_flat": aicc(rss_flat, 2),
        "aicc_line": aicc(rss_line, 3),
        "aicc_plateau": aicc(rss_plateau, 4),
        "plateau_round": brk,
        "plateau_round_95ci": [float(v) for v in np.percentile(boot, [2.5, 97.5])],
        "slope_after_plateau_per_10": after.slope * 10 if after else None,
        "record_rounds": [int(r) for r in record],
        "mean_by_quarter": d.groupby("quarter")[column].mean().tolist(),
        "sd_by_quarter": d.groupby("quarter")[column].std().tolist(),
        "q4_minus_q1": q4.mean() - q1.mean(),
        "cohens_d_q4_q1": (q4.mean() - q1.mean()) / pooled,
        "p_q4_q1": stats.mannwhitneyu(q1, q4).pvalue,
        "spearman_with_rounds_visible": corr(d["rounds_visible"], d[column]),
    }


def corr(a: pd.Series, b: pd.Series) -> dict:
    ok = a.notna() & b.notna()
    r, p = stats.spearmanr(a[ok], b[ok])
    return {"rho": float(r), "p": float(p)}


def partial(d: pd.DataFrame, a: str, b: str, control: str) -> dict:
    """Spearman correlation of a and b with the control ranked out of both."""
    ranks = d[[a, b, control]].rank()
    res = [
        ranks[c] - np.polyval(np.polyfit(ranks[control], ranks[c], 1), ranks[control])
        for c in (a, b)
    ]
    r = np.corrcoef(*res)[0, 1]
    df = len(d) - 3
    return {"rho": float(r), "p": float(2 * stats.t.sf(abs(r) * np.sqrt(df / (1 - r * r)), df))}


def compute(long: pd.DataFrame, d: pd.DataFrame) -> dict:
    s: dict = {"agreement": {c: icc(long, c) for c in NUMBERS}}
    scored = long.assign(insight=long[INSIGHT].mean(axis=1), chart=long[CHART].mean(axis=1))
    s["agreement"] |= {c: icc(scored, c) for c in ("insight", "chart")}
    s["score_distribution"] = {c: long[c].value_counts().sort_index().to_dict() for c in NUMBERS}

    s["q1_insight"] = trend(d, "insight") | {"criteria": {c: trend(d, c) for c in INSIGHT}}
    s["q2_chart"] = trend(d, "chart") | {"criteria": {c: trend(d, c) for c in CHART}}

    d["incredible"] = (d["chart_impact"] >= 4) & (d["chart_clear"] >= 4)
    d["bizarre"] = (d["strangeness"] >= 3.5) & (d["chart_clear"] <= 3)
    by = d.groupby("quarter")
    s["q3"] = {
        "definition": "incredible: mean impact and clarity both >= 4. bizarre: mean strangeness >= 3.5 and clarity <= 3",
        "incredible_by_quarter": by["incredible"].sum().tolist(),
        "bizarre_by_quarter": by["bizarre"].sum().tolist(),
        "incredible_rounds": d.loc[d["incredible"], "round"].tolist(),
        "bizarre_rounds": d.loc[d["bizarre"], "round"].tolist(),
        "strangeness": trend(d, "strangeness"),
        "sophistication": trend(d, "sophistication"),
        "strangeness_vs_clear": corr(d["strangeness"], d["chart_clear"]),
        "strangeness_vs_impact": corr(d["strangeness"], d["chart_impact"]),
        "form_votes_by_quarter": by[["form_help", "form_neutral", "form_in_the_way"]]
        .sum()
        .to_dict("list"),
    }
    size = ["lines_code", "chars_code", "lines_total", "chars_total", "n_views", "prompt_words"]
    s["q4"] = {
        "by_quarter_median": {c: by[c].median().tolist() for c in size},
        "with_round": {c: corr(d["round"], d[c]) for c in size},
        "custom_layout_by_quarter": by["custom_layout"].mean().tolist(),
        "with_scores": {c: {t: corr(d[c], d[t]) for t in ("insight", "chart")} for c in size[:2]},
        "largest": d.nlargest(3, "lines_code")[["round", "lines_code", "chart_type"]].to_dict(
            "records"
        ),
        "smallest": d.nsmallest(3, "lines_code")[["round", "lines_code", "chart_type"]].to_dict(
            "records"
        ),
    }
    third = pd.cut(d["sophistication"], [0, 2.67, 3.67, 5], labels=["basic", "middle", "advanced"])
    s["q5"] = {
        "insight_vs_sophistication": corr(d["sophistication"], d["insight"]),
        "same_with_round_held_constant": partial(d, "sophistication", "insight", "round"),
        "chart_vs_sophistication": corr(d["sophistication"], d["chart"]),
        "round_vs_sophistication": corr(d["round"], d["sophistication"]),
        "by_level": d.groupby(third, observed=True)[["insight", "chart"]]
        .agg(["mean", "std", "count"])
        .round(3)
        .pipe(
            lambda t: {str(k): {f"{a}_{b}": v for (a, b), v in r.items()} for k, r in t.iterrows()}
        ),
        "by_family": d.groupby("chart_family")[["insight", "chart", "sophistication"]]
        .mean()
        .join(d["chart_family"].value_counts().rename("n"))
        .round(2)
        .to_dict("index"),
        "insight_vs_chart": corr(d["insight"], d["chart"]),
    }
    cites = (
        d["builds_on"]
        .dropna()
        .astype(str)
        .str.replace(".0", "", regex=False)
        .str.split(";")
        .explode()
    )
    cites = cites[cites.str.len() > 0].astype(int)
    named = {
        k: d[k].dropna().astype(int).value_counts()
        for k in ("best_prior_insight", "best_prior_chart")
    }
    by_round = d.set_index("round")
    beat = []
    for r in d.itertuples():
        if pd.notna(r.best_prior_insight) and pd.notna(r.best_prior_chart):
            i, c = by_round.loc[int(r.best_prior_insight)], by_round.loc[int(r.best_prior_chart)]
            beat.append(
                (
                    bool(r.claims_to_beat_them),
                    r.insight > i["insight"] and r.chart > c["chart"],
                    r.insight > i["insight"],
                    r.chart > c["chart"],
                )
            )
    beat = pd.DataFrame(beat, columns=["claimed", "both", "insight", "chart"])
    tags = d["defect_tags"].fillna("").str.split(";").explode()
    s["process"] = {
        "claimed_to_beat": int(beat["claimed"].sum()),
        "judges_agree_both": int((beat["claimed"] & beat["both"]).sum()),
        "judges_agree_insight": int((beat["claimed"] & beat["insight"]).sum()),
        "judges_agree_chart": int((beat["claimed"] & beat["chart"]).sum()),
        "comparable_rounds": len(beat),
        "qa_cycles_by_quarter": by["qa_cycles"].mean().tolist(),
        "passed_first_time_by_quarter": by["qa_cycles"].apply(lambda v: (v == 1).mean()).tolist(),
        "rejected_attempts_by_quarter": by["rejected_attempts"].sum().tolist(),
        "defect_tags": tags[tags != ""].value_counts().to_dict(),
        "build_minutes_median_by_quarter": (by["build_s"].median() / 60).tolist(),
        "round_minutes_median_by_quarter": (by["round_s"].median() / 60).tolist(),
        "most_built_on": cites.value_counts().head(8).to_dict(),
        "most_named_best_insight": named["best_prior_insight"].head(5).to_dict(),
        "most_named_best_chart": named["best_prior_chart"].head(5).to_dict(),
        "families_by_quarter": pd.crosstab(d["chart_family"], d["quarter"]).to_dict("index"),
        "columns_by_quarter": {
            q: g["columns_used"].str.split(";").explode().value_counts().head(12).to_dict()
            for q, g in by
        },
        "qa_cycles_vs_overall": corr(d["qa_cycles"], d["overall"]),
    }
    for t in ("overall", "insight", "chart"):
        cols = ["round", "chart_type", "insight_headline", t]
        s[f"top_{t}"] = d.nlargest(10, t)[cols].round(2).to_dict("records")
        s[f"bottom_{t}"] = d.nsmallest(5, t)[cols].round(2).to_dict("records")
    audit = RES / "analysis" / "recreation_audit.json"
    if audit.exists():
        s["recreation_audit"] = json.loads(audit.read_text(encoding="utf-8"))
    return s


ROUND_X = alt.X(
    "round:Q", title="Round", axis=alt.Axis(grid=False, values=[1, 25, 50, 75, 100])
).scale(domain=[0, 101], nice=False)


def render(chart, name: str, **text) -> None:
    folder = ROOT / "scratch" / "analysis" / name
    folder.mkdir(parents=True, exist_ok=True)
    ss.save(ss.finish(chart, **text), folder)
    (OUT / f"{name}.png").write_bytes((folder / "chart.png").read_bytes())


def series(
    d: pd.DataFrame, column: str, title: str, color: str, top: float | None = None, fmt="~g"
):
    e = d[["round", column]].copy()
    e["mean10"] = e[column].rolling(10, min_periods=10).mean()
    y = alt.Y(f"{column}:Q", title=None, axis=alt.Axis(format=fmt, tickCount=5))
    y = y.scale(domain=[0, top], nice=False) if top else y.scale(zero=True)
    base = alt.Chart(e, width=1040, height=230, title=alt.TitleParams(title, fontSize=14))
    return base.mark_circle(color=color, opacity=0.35, size=45).encode(ROUND_X, y) + base.mark_line(
        color=color, strokeWidth=3
    ).encode(ROUND_X, alt.Y("mean10:Q"))


def charts(d: pd.DataFrame) -> None:
    note = "Dots are single rounds (mean of three blind judges); the line is the mean of the last ten rounds."
    render(
        alt.vconcat(
            series(d, "insight", "Insight score, 0 to 5", ss.BLUE, 5),
            series(d, "chart", "Chart score, 0 to 5", ss.PINE, 5),
            spacing=30,
        ),
        "scores_by_round",
        title="Insight and chart scores held level through all 100 rounds",
        subtitle="Blind scores by round, mean of four criteria each, scored 1 to 5",
        note=note,
    )
    render(
        alt.vconcat(
            *[
                series(d, c, t, k, 5)
                for c, t, k in (
                    ("strangeness", "Strangeness", ss.INK),
                    ("chart_clear", "Clarity", ss.PINE),
                    ("chart_impact", "Impact", ss.BLUE),
                )
            ],
            spacing=30,
        ),
        "strangeness_clarity_impact",
        title="Charts got a little stranger; clarity and impact show no clear trend",
        subtitle="Blind ratings, 1 to 5",
        note=note,
    )
    render(
        alt.vconcat(
            series(d, "lines_code", "Lines of code", ss.BLUE, fmt=",d"),
            series(d, "chars_code", "Characters of code", ss.PINE, fmt=",d"),
            spacing=30,
        ),
        "code_by_round",
        title="Scripts grew by about a sixth from the first quarter to the last",
        subtitle="Size of chart.py by round, after formatting, without blank lines and comments",
        note="Dots are single rounds; the line is the mean of the last ten rounds.",
    )
    jitter = d.assign(x=d["sophistication"] + RNG.uniform(-0.06, 0.06, len(d)))
    render(
        alt.Chart(jitter, width=1040, height=520)
        .mark_circle(size=110, opacity=0.6, color=ss.BLUE)
        .encode(
            alt.X(
                "x:Q", title="Sophistication of the chart form, 1 (textbook) to 5 (custom-built)"
            ).scale(domain=[0, 5], nice=False),
            alt.Y("insight:Q", title="Insight score").scale(domain=[0, 5], nice=False),
        ),
        "insight_vs_sophistication",
        title="More advanced charts carried slightly better insights, but the link is weak",
        subtitle="One dot per round; mean of three blind judges",
        note="Horizontal positions are nudged slightly so that equal ratings do not hide each other.",
    )


def clean(v):
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return None if not np.isfinite(v) else float(f"{v:.4g}")
    return v


def main() -> None:
    ss.enable()
    OUT.mkdir(parents=True, exist_ok=True)
    long, d = load()
    d = d.sort_values("round").reset_index(drop=True)
    d["quarter"] = np.clip((d["round"] - 1) // 25 + 1, 1, 4)
    result = clean(compute(long, d))
    d.round(4).to_csv(RES / "scores" / "merged.csv", index=False, lineterminator="\n")
    text = json.dumps(result, indent=1, ensure_ascii=False)
    (OUT / "stats.json").write_text(text, encoding="utf-8", newline="\n")
    charts(d)
    a = result["agreement"]
    for c in ("insight", "chart", "strangeness", "sophistication"):
        print(c, a[c])
    print("stats.json and draft charts written to", OUT.relative_to(ROOT))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
