"""Round 072: one body-size ellipse per men's sport, 1960-1968 against 2008-2016."""

import json
from itertools import combinations
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
PERIODS = {"1960-1968": (1960, 1968), "2008-2016": (2008, 2016)}
WEIGHT_CLASS = {"Boxing", "Weightlifting", "Wrestling", "Judo", "Taekwondo"}
LATER_EVENTS = "Rhythmic Gymnastics|Trampolining|Rowing.*Lightweight"
RADIUS = np.sqrt(2 * np.log(2))  # holds half of a two-variable normal distribution
KEY = {"Basketball": ss.BLUE, "Water Polo": ss.BLUE, "Gymnastics": ss.INK, "Diving": ss.INK}
MIN_PER_GAMES = 8
SIGNED = "datum.value === 0 ? '0' : format(datum.value, '+d')"
XDOM, YDOM = [-30, 45], [-30, 35]


def load(sex: str, same_events: bool = True) -> pd.DataFrame:
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & (d.sex == sex) & d.year.between(1960, 2016)]
    d = d[(d.sport != "Art Competitions") & ~d.sport.isin(WEIGHT_CLASS)]
    if same_events:  # leave out later additions with their own body type or a weight limit
        d = d[~d.event.str.contains(LATER_EVENTS)]
    d = d.drop_duplicates(["id", "games", "sport"])
    d["period"] = None
    for name, (a, b) in PERIODS.items():
        d.loc[d.year.between(a, b), "period"] = name
    d = d[d.period.notna()]
    measured = d.dropna(subset=["height", "weight"])
    n = measured.groupby(["sport", "year"]).size().unstack()
    keep = n.index[(n.fillna(0) >= MIN_PER_GAMES).all(axis=1)]
    return d[d.sport.isin(keep)]


def gap(values) -> float:
    return float(np.mean([abs(a - b) for a, b in combinations(values, 2)]))


def summarise(d: pd.DataFrame) -> dict:
    out = {}
    m = d.dropna(subset=["height", "weight"])
    for p in PERIODS:
        g = m[m.period == p].groupby("sport")[["height", "weight"]]
        mean, sd = g.mean(), g.std()
        out[p] = {
            "athlete_entries": int((m.period == p).sum()),
            "coverage_pct": round(100 * (m.period == p).sum() / (d.period == p).sum(), 1),
            "height_gap_cm": round(gap(mean.height), 4),
            "weight_gap_kg": round(gap(mean.weight), 4),
            "within_sport_sd_height_cm": round(float(sd.height.mean()), 4),
            "within_sport_sd_weight_kg": round(float(sd.weight.mean()), 4),
            "mean_height_cm": {k: round(v, 1) for k, v in mean.height.items()},
            "mean_weight_kg": {k: round(v, 1) for k, v in mean.weight.items()},
        }
    a, b = (out[p] for p in PERIODS)
    out["height_gap_growth_pct"] = round(100 * (b["height_gap_cm"] / a["height_gap_cm"] - 1))
    out["weight_gap_growth_pct"] = round(100 * (b["weight_gap_kg"] / a["weight_gap_kg"] - 1))
    return out


men = load("M")
facts = {"men": summarise(men), "women": summarise(load("F"))}
sports = sorted(men.sport.unique())
facts["n_sports_men"] = len(sports)
facts["sports_men"] = sports
facts["height_gap_growth_pct_with_all_events"] = summarise(load("M", False))[
    "height_gap_growth_pct"
]
drop_one = [summarise(men[men.sport != s]) for s in sports]
facts["height_growth_pct_leaving_out_any_one_sport"] = [
    min(x["height_gap_growth_pct"] for x in drop_one),
    max(x["height_gap_growth_pct"] for x in drop_one),
]

measured = men.dropna(subset=["height", "weight"])
theta = np.linspace(0, 2 * np.pi, 91)
outline, centres, inside = [], [], []
for p in PERIODS:
    q = measured[measured.period == p]
    means = q.groupby("sport")[["weight", "height"]].mean()
    centre = means.mean()  # the average sport: every sport counts the same
    for s in sports:
        xy = q.loc[q.sport == s, ["weight", "height"]].to_numpy()
        mu, cov = xy.mean(axis=0), np.cov(xy.T)
        chol = np.linalg.cholesky(cov)
        dist = np.sqrt((np.linalg.solve(chol, (xy - mu).T) ** 2).sum(axis=0))
        inside.append((dist <= RADIUS).mean())
        c = mu - centre.to_numpy()
        ring = c[:, None] + RADIUS * chol @ np.vstack([np.cos(theta), np.sin(theta)])
        outline += [(p, s, i, x, y) for i, (x, y) in enumerate(ring.T)]
        centres.append((p, s, *c))
outline = pd.DataFrame(outline, columns=["period", "sport", "i", "kg", "cm"])
centres = pd.DataFrame(centres, columns=["period", "sport", "kg", "cm"])
facts["ellipse_share_inside_pct_mean"] = round(100 * float(np.mean(inside)))
facts["ellipse_share_inside_pct_range"] = [
    round(100 * float(min(inside))),
    round(100 * float(max(inside))),
]
bb_gym = {
    p: round(
        measured[(measured.period == p) & (measured.sport == "Basketball")].height.mean()
        - measured[(measured.period == p) & (measured.sport == "Gymnastics")].height.mean()
    )
    for p in PERIODS
}
facts["basketball_minus_gymnastics_cm"] = bb_gym

LABELS = {
    "1960-1968": {
        "Basketball": (13, 25.5, "left"),
        "Water Polo": (22, 7, "left"),
        "Gymnastics": (-19, -14, "right"),
        "Diving": (-7, -17, "left"),
        "Rowing": (1.2, 19, "left"),
    },
    "2008-2016": {
        "Basketball": (17, 32, "right"),
        "Water Polo": (32, 9, "left"),
        "Gymnastics": (-19, -23, "right"),
        "Diving": (-8, -18, "left"),
        "Rowing": (1.2, 18, "left"),
    },
}
# where each leader line leaves its label; it ends on the sport's dot
LEADERS = {
    "1960-1968": {"Diving": (-4.7, -15.7), "Rowing": (4.2, 17.7)},
    "2008-2016": {"Diving": (-8.5, -17.3), "Rowing": (5.5, 16.8)},
}

ss.enable()
colour = alt.Color("sport:N", legend=None, scale=ss.fixed(KEY))
f = facts["men"]


def panel(p: str, heading: str, first: bool):
    x = alt.X(
        "kg:Q",
        scale=alt.Scale(domain=XDOM, nice=False),
        title="Weight compared with the average sport (kg)",
        axis=alt.Axis(values=list(range(-30, 41, 10)), labelExpr=SIGNED),
    )
    y = alt.Y(
        "cm:Q",
        scale=alt.Scale(domain=YDOM, nice=False),
        title="Height compared with the average sport (cm)" if first else None,
        axis=alt.Axis(values=list(range(-30, 31, 10)), labelExpr=SIGNED),
    )
    o, c = outline[outline.period == p], centres[centres.period == p]
    is_key, ck = o.sport.isin(KEY), c.sport.isin(KEY)
    base = alt.Chart(o[~is_key]).encode(x=x, y=y, detail="sport:N", order="i:Q")
    zero = pd.DataFrame({"z": [0]})
    vertical = alt.Chart(zero).mark_rule(color=ss.SLATE, opacity=0.5).encode(x="z:Q")
    horizontal = alt.Chart(zero).mark_rule(color=ss.SLATE, opacity=0.5).encode(y="z:Q")
    others = base.mark_line(color=ss.SLATE, strokeWidth=1, opacity=0.4)
    keyed = alt.Chart(o[is_key]).encode(x=x, y=y, detail="sport:N", order="i:Q", color=colour)
    fills = keyed.mark_line(filled=True, fillOpacity=0.13, strokeWidth=0).encode(
        fill=alt.Fill("sport:N", legend=None, scale=ss.fixed(KEY))
    )
    edges = keyed.mark_line(strokeWidth=2.5)
    dots = alt.Chart(c[~ck]).mark_point(color=ss.SLATE, size=36, opacity=0.8).encode(x=x, y=y)
    keydots = alt.Chart(c[ck]).mark_point(size=110, opacity=1).encode(x=x, y=y, color=colour)
    names = [
        alt.Chart(pd.DataFrame([{"kg": a, "cm": b, "sport": s, "t": s.capitalize()}]))
        .mark_text(align=al, fontSize=15, fontWeight="bold")
        .encode(x=x, y=y, text="t:N", color=colour if s in KEY else alt.value(ss.SLATE))
        for s, (a, b, al) in LABELS[p].items()
    ]
    spot = c.set_index("sport")
    leaders = [
        alt.Chart(pd.DataFrame({"kg": [a, spot.kg[s]], "cm": [b, spot.cm[s]]}))
        .mark_line(color=ss.INK if s in KEY else ss.SLATE, strokeWidth=1)
        .encode(x=x, y=y)
        for s, (a, b) in LEADERS[p].items()
    ]
    head = alt.TitleParams(
        text=heading,
        subtitle=[
            f"Average gap between two sports: {f[p]['height_gap_cm']:.1f} cm "
            f"and {f[p]['weight_gap_kg']:.1f} kg",
            f"Typical spread inside a sport: {f[p]['within_sport_sd_height_cm']:.1f} cm "
            f"and {f[p]['within_sport_sd_weight_kg']:.1f} kg",
        ],
        fontSize=18,
        subtitleFontSize=14,
        subtitleColor=ss.INK,
        subtitleLineHeight=20,
        offset=10,
        frame="group",
    )
    return alt.layer(
        vertical, horizontal, others, dots, fills, edges, *leaders, keydots, *names
    ).properties(width=600, height=520, title=head)


early, late = PERIODS
body = alt.hconcat(
    panel(early, "Rome 1960 to Mexico City 1968", True),
    panel(late, "Beijing 2008 to Rio 2016", False),
    spacing=40,
)
growth = f["height_gap_growth_pct"]
w = facts["women"]
chart = ss.finish(
    body,
    title=f"The height gap between Olympic men's sports has grown {growth}% since the 1960s",
    subtitle=[
        f"Body size of men in {len(sports)} Summer sports without weight classes. Each ellipse is "
        "one sport: the dot marks its average man, the outline holds about half its men.",
        f"The average basketball player stood {bb_gym[early]} cm above the average gymnast in the "
        f"1960s, and {bb_gym[late]} cm above him in 2008-2016.",
    ],
    note=[
        "Grey: " + ", ".join(s.lower() for s in sports if s not in KEY) + ".",
        "Left out because they were added after the 1960s: trampolining and lightweight rowing (with "
        f"them, the growth is {facts['height_gap_growth_pct_with_all_events']}%) and, for women, "
        "rhythmic gymnastics.",
        f"Zero is the average of the {len(sports)} sport averages in that period. Average gap: mean "
        "difference over all pairs of sports. Spread: mean standard deviation of the sports.",
        f"Sports with at least {MIN_PER_GAMES} measured men at all six Games. Height and weight "
        f"known for {f[early]['coverage_pct']:.0f}% and {f[late]['coverage_pct']:.0f}% of entrants. "
        f"Women, {len(w[early]['mean_height_cm'])} sports: the height gap went from "
        f"{w[early]['height_gap_cm']:.1f} to {w[late]['height_gap_cm']:.1f} cm.",
    ],
)

(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
ss.save(chart, HERE)
