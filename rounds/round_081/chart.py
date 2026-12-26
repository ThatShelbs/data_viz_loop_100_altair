"""Nations medal in events that suit their build: diverging stacked bars, one row per nation."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
MIN_MEDALS, MIN_MEASURED = 25, 8
WEIGHT_CLASS = ["Boxing", "Judo", "Wrestling", "Weightlifting", "Taekwondo"]
CATS = ["much_shorter", "shorter", "taller", "much_taller"]


def load():
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[d.year.between(1960, 2016) & (d.season == "Summer")].copy()
    people = d.drop_duplicates(["games", "id"])
    average = people.groupby(["games", "sex"]).height.mean().rename("average").reset_index()
    d = d.merge(average, on=["games", "sex"], how="left")
    d["dev"] = d.height - d.average  # cm against all same-sex athletes at the same Games
    return d, float(people.height.notna().mean() * 100)


def nation_table(d):
    """One row per nation: height gap to rivals in the same event, and where its medals came."""
    h = d.dropna(subset=["dev"])
    ev = h.groupby(["games", "event"]).dev.agg(total="sum", n="size").query("n >= @MIN_MEASURED")
    ev["event_dev"] = ev.total / ev.n
    h = h.join(ev, on=["games", "event"], how="inner")
    own = h.groupby(["games", "event", "noc"]).dev
    h = h.assign(own_total=own.transform("sum"), own_n=own.transform("size"))
    h = h[h.n > h.own_n]
    h["gap"] = h.dev - (h.total - h.own_total) / (h.n - h.own_n)
    m = d[d.medal.notna()].drop_duplicates(["games", "event", "noc", "medal"])
    m = m.join(ev, on=["games", "event"], how="inner")
    m["cat"] = np.select([m.event_dev < -5, m.event_dev <= 0, m.event_dev < 5], CATS[:3], CATS[3])
    counts = m.groupby(["noc", "cat"]).size().unstack(fill_value=0).reindex(columns=CATS)
    t = counts.assign(medals=counts.sum(axis=1), gap=h.groupby("noc").gap.mean())
    t = t[t.medals >= MIN_MEDALS].sort_values("gap")
    t["tall"] = t.taller + t.much_taller
    t["tall_pct"] = 100 * t.tall / t.medals
    return t, m


def corr(t):
    return round(float(t.gap.corr(t.tall_pct)), 2)


d, coverage = load()
t, medals = nation_table(d)
noc = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False).set_index("noc")
t["name"] = noc.name.reindex(t.index)
t["third"] = np.repeat([0, 1, 2], len(t) // 3)
groups = t.groupby("third").agg(
    tall=("tall", "sum"), medals=("medals", "sum"), lo=("gap", "min"), hi=("gap", "max")
)
groups["pct"] = 100 * groups.tall / groups.medals

no_weight, _ = nation_table(d[~d.sport.isin(WEIGHT_CLASS)])
men, _ = nation_table(d[d.sex == "M"])
women, _ = nation_table(d[d.sex == "F"])
non_asia = t[noc.continent.reindex(t.index) != "Asia"]
facts = {
    "nations": len(t),
    "nations_per_group": len(t) // 3,
    "height_coverage_pct": round(coverage, 1),
    "short_third_tall_event_pct": round(groups.pct[0], 1),
    "middle_third_tall_event_pct": round(groups.pct[1], 1),
    "tall_third_tall_event_pct": round(groups.pct[2], 1),
    "group_medals": groups.medals.tolist(),
    "group_tall_event_medals": groups.tall.tolist(),
    "group_gap_range_cm": [[round(a, 1), round(b, 1)] for a, b in zip(groups.lo, groups.hi)],
    "correlation": corr(t),
    "correlation_without_weight_class_sports": corr(no_weight),
    "nations_without_weight_class_sports": len(no_weight),
    "correlation_men": corr(men),
    "nations_men": len(men),
    "correlation_women": corr(women),
    "nations_women": len(women),
    "correlation_outside_asia": corr(non_asia),
    "nations_outside_asia": len(non_asia),
    "top_sports_by_category": {
        c: medals[medals.cat == c].sport.value_counts().head(5).to_dict() for c in CATS
    },
    "by_nation": {
        k: {"gap_cm": round(r.gap, 1), "medals": int(r.medals), "tall_pct": round(r.tall_pct)}
        for k, r in t.iterrows()
    },
}

# Layout: 19 px rows in three blocks, each under a heading
ROW, HEAD, TOP = 19, 46, 66
t["y"] = [TOP + HEAD + i * ROW + (i // 19) * HEAD for i in range(len(t))]
HEIGHT = int(t.y.max() + ROW)
WIDTH, X0, X1 = 1190, 290, 890
y = alt.Y("y:Q", scale=alt.Scale(domain=[0, HEIGHT], range=[0, HEIGHT]), axis=None)
xs = alt.Scale(domain=[-100, 100], range=[X0, X1])
COLOR = dict(zip(CATS, [ss.INK, ss.SLATE, ss.SKY, ss.BLUE]))
OPACITY = dict(zip(CATS, [1, 0.45, 0.7, 1]))

seg = []
for r in t.itertuples():
    p = {c: 100 * getattr(r, c) / r.medals for c in CATS}
    edges = {
        "shorter": (-p["shorter"], 0),
        "much_shorter": (-p["shorter"] - p["much_shorter"], -p["shorter"]),
        "taller": (0, p["taller"]),
        "much_taller": (p["taller"], p["taller"] + p["much_taller"]),
    }
    seg += [
        {"y": r.y - 7.5, "y2": r.y + 7.5, "cat": c, "alpha": OPACITY[c], "x": a, "x2": b}
        for c, (a, b) in edges.items()
        if b > a
    ]
bars = (
    alt.Chart(pd.DataFrame(seg))
    .mark_rect()
    .encode(
        x=alt.X(
            "x:Q",
            scale=xs,
            axis=alt.Axis(
                values=[-100, -50, 0, 50, 100],
                labelExpr="abs(datum.value) + '%'",
                title="Share of the nation's medals",
                grid=False,
            ),
        ),
        x2="x2:Q",
        y=y,
        y2="y2:Q",
        color=alt.Color("cat:N", scale=ss.fixed(COLOR), legend=None),
        opacity=alt.Opacity("alpha:Q", scale=None, legend=None),
    )
)


def text(rows, **mark):
    """Text rows as (pixel x, pixel y, string)."""
    df = pd.DataFrame(rows, columns=["px", "y", "s"])
    px = alt.X("px:Q", scale=alt.Scale(domain=[0, WIDTH], range=[0, WIDTH]), axis=None)
    return alt.Chart(df).mark_text(baseline="middle", **mark).encode(x=px, y=y, text="s:N")


group_of = medals.noc.map(t.third)
top_sports = [
    medals[group_of == i].sport.replace({"Athletics": "Track and field"}).value_counts().head(3)
    for i in range(3)
]
facts["top_sports_by_group"] = [c.to_dict() for c in top_sports]
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
signed = [f"{g:+.1f}".replace("-", "−") for g in t.gap]
starts = t.groupby("third").y.min()
titles = ["The 19 shortest against rivals", "The 19 in the middle", "The 19 tallest against rivals"]
MID = (X0 + X1) // 2
zero = (
    alt.Chart(pd.DataFrame({"y": [TOP + 10], "y2": [HEIGHT]}))
    .mark_rule(color=ss.INK, strokeWidth=1.5)
    .encode(x=alt.value(MID), y=y, y2="y2:Q")
)
grid = (
    alt.Chart(pd.DataFrame({"y": [TOP + 10] * 4, "y2": [HEIGHT] * 4, "x": [-100, -50, 50, 100]}))
    .mark_rule(color=ss.MIST)
    .encode(x=alt.X("x:Q", scale=xs, axis=None), y=y, y2="y2:Q")
)
backing = (
    alt.Chart(pd.DataFrame(seg))
    .mark_rect(color=ss.WHITE)
    .encode(x=alt.X("x:Q", scale=xs, axis=None), x2="x2:Q", y=y, y2="y2:Q")
)
KEYS = [
    ("much_shorter", 300, "5 cm or more shorter"),
    ("shorter", 460, "up to 5 cm shorter"),
    ("taller", 610, "up to 5 cm taller"),
    ("much_taller", 745, "5 cm or more taller"),
]
swatches = [
    alt.Chart(pd.DataFrame({"y": [38]}))
    .mark_square(color=COLOR[c], opacity=OPACITY[c], size=130)
    .encode(x=alt.value(px), y=y)
    for c, px, _ in KEYS
]
layers = [
    grid,
    backing,
    bars,
    zero,
    *swatches,
    text([(px + 11, 38, s) for _, px, s in KEYS], align="left", color=ss.SLATE, fontSize=12),
    text(
        [(MID - 14, 14, "Medals in shorter people's events")],
        align="right",
        fontSize=14,
        fontWeight="bold",
        color=ss.INK,
    ),
    text(
        [(MID + 14, 14, "Medals in taller people's events")],
        align="left",
        fontSize=14,
        fontWeight="bold",
        color=ss.BLUE,
    ),
    text(
        [(262, 14, "Height against"), (262, 31, "rivals, cm")],
        align="right",
        color=ss.SLATE,
        fontSize=12,
    ),
    text(
        [(0, starts[i] - 26, s) for i, s in enumerate(titles)],
        align="left",
        fontSize=14,
        fontWeight="bold",
        color=ss.INK,
    ),
    text(list(zip([0] * len(t), t.y, t.name)), align="left", fontSize=12, color=ss.INK),
    text(list(zip([262] * len(t), t.y, signed)), align="right", fontSize=12, color=ss.SLATE),
    text(
        [(930, starts[i] + 26, f"{groups.pct[i]:.0f}%") for i in range(3)],
        align="left",
        fontSize=46,
        fontWeight="bold",
        color=ss.BLUE,
    ),
    text(
        [
            (930, starts[i] + 62 + 18 * k, s)
            for i in range(3)
            for k, s in enumerate(
                [
                    "of these 19 nations' medals",
                    "came in taller people's events",
                    f"({groups.tall[i]:,} of {groups.medals[i]:,})",
                    "",
                    "Top sports by medals",
                    *[f"{n} ({c:,})" for n, c in top_sports[i].items()],
                ]
            )
        ],
        align="left",
        fontSize=13,
        color=ss.SLATE,
    ),
]
chart = alt.layer(*layers).resolve_scale(x="independent").properties(width=WIDTH, height=HEIGHT)
chart = ss.finish(
    chart,
    title=[
        f"The 19 nations tallest for their events win {groups.pct[2]:.0f}% of their medals",
        f"in tall people's events; the 19 shortest, {groups.pct[0]:.0f}%",
    ],
    subtitle=[
        "Summer Olympics 1960-2016: the 57 nations with 25 or more medals, ordered by how their athletes' height compares with rivals in the same event.",
        "An event is a taller people's event if its competitors stand above the average for all athletes of their sex at those Games.",
    ],
    note=[
        f"One medal per event and medal colour. Height is known for {coverage:.0f}% of athletes. Teams appear as they competed; Germany is 1960-64 and 1992-2016.",
        f"Correlation of height gap and taller-event share: {facts['correlation']:.2f} for all 57; {facts['correlation_outside_asia']:.2f} outside Asia; "
        f"{facts['correlation_without_weight_class_sports']:.2f} without sports that have weight classes; men {facts['correlation_men']:.2f}, women {facts['correlation_women']:.2f}.",
        "A pattern, not proof of cause: funding and tradition also shape which sports a nation wins.",
    ],
)
ss.enable()
ss.save(chart, HERE)
