"""Two panels of tilted body-size ellipses, one per men's sport: 1960-1968 and 2008-2016."""

from itertools import combinations

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

ss.enable()

DROP = ["Art Competitions", "Boxing", "Weightlifting", "Wrestling", "Judo", "Taekwondo"]
PERIODS = {"early": (1960, 1968), "late": (2008, 2016)}
KEY = {
    "Basketball": ss.BLUE,
    "Water Polo": ss.BLUE,
    "Gymnastics": ss.INK,
    "Diving": ss.INK,
}
ALL = pd.read_parquet("data/olympics.parquet")


def measure(sex, exclude_events=True):
    """Sport means, spreads, covariances and pairwise gaps per period."""
    d = ALL[(ALL.season == "Summer") & (ALL.sex == sex) & ~ALL.sport.isin(DROP)]
    d = d[d.year.between(1960, 1968) | d.year.between(2008, 2016)]
    if exclude_events:
        added = d.event.str.contains("Rhythmic Gymnastics|Trampolining")
        light = (d.sport == "Rowing") & d.event.str.contains("Lightweight")
        d = d[~added & ~light]
    d = d.drop_duplicates(["id", "games", "sport"])
    m = d.dropna(subset=["height", "weight"])
    counts = m.groupby(["sport", "games"]).size().unstack(fill_value=0)
    keep = sorted(counts.index[(counts >= 8).all(axis=1) & (counts.shape[1] == 6)])
    out = {"sports": keep}
    for name, (lo, hi) in PERIODS.items():
        p = m[m.year.between(lo, hi) & m.sport.isin(keep)]
        entrants = d[d.year.between(lo, hi) & d.sport.isin(keep)]
        g = p.groupby("sport")[["weight", "height"]]
        mean, sd = g.mean(), g.std()
        pairs = list(combinations(keep, 2))
        gap = {c: np.mean([abs(mean.at[a, c] - mean.at[b, c]) for a, b in pairs]) for c in mean}
        out[name] = {
            "mean": mean,
            "dots": mean - mean.mean(),
            "cov": {s: x[["weight", "height"]].cov().to_numpy() for s, x in p.groupby("sport")},
            "gap": gap,
            "spread": sd.mean(),
            "coverage": len(p) / len(entrants),
        }
    out["growth"] = out["late"]["gap"]["height"] / out["early"]["gap"]["height"] - 1
    return out


men = measure("M")
women = measure("F")
men_all = measure("M", exclude_events=False)
for tag, r in {"men": men, "women": women, "men, all events": men_all}.items():
    print(tag, len(r["sports"]), r["sports"], "growth", round(r["growth"], 3))
    for p in PERIODS:
        gap = {k: round(v, 2) for k, v in r[p]["gap"].items()}
        print("  ", p, gap, r[p]["spread"].round(2).to_dict(), round(r[p]["coverage"], 3))
for p in PERIODS:
    h = men[p]["mean"].height
    print(p, "basketball minus gymnastics", round(h["Basketball"] - h["Gymnastics"], 1))

T = np.linspace(0, 2 * np.pi, 91)
CIRCLE = np.vstack([np.cos(T), np.sin(T)])
R = np.sqrt(2 * np.log(2))

SIGNED = "datum.value > 0 ? '+' + datum.value : datum.value < 0 ? '\u2212' + abs(datum.value) : '0'"


def x_enc(field="x"):
    axis = alt.Axis(values=list(range(-30, 41, 10)), labelExpr=SIGNED)
    return alt.X(
        f"{field}:Q",
        scale=alt.Scale(domain=[-30, 45], nice=False),
        axis=axis,
        title="Weight compared with the average sport (kg)",
    )


def y_enc(field="y", title=None):
    axis = alt.Axis(values=list(range(-30, 31, 10)), labelExpr=SIGNED)
    return alt.Y(
        f"{field}:Q", scale=alt.Scale(domain=[-30, 35], nice=False), axis=axis, title=title
    )


def panel(name, heading, leaders, labels, y_title):
    r = men[name]
    dots = r["dots"].reset_index().rename(columns={"weight": "x", "height": "y"})
    rows = []
    for s in men["sports"]:
        pts = r["dots"].loc[s].to_numpy()[:, None] + R * np.linalg.cholesky(r["cov"][s]) @ CIRCLE
        rows.append(pd.DataFrame({"sport": s, "step": range(91), "x": pts[0], "y": pts[1]}))
    outline = pd.concat(rows, ignore_index=True)
    ex, ey = x_enc(), y_enc(title=y_title)

    zero = pd.DataFrame({"z": [0]})
    layers = [
        alt.Chart(zero).mark_rule(color=ss.SLATE, opacity=0.5).encode(x=x_enc("z")),
        alt.Chart(zero).mark_rule(color=ss.SLATE, opacity=0.5).encode(y=y_enc("z", y_title)),
        alt.Chart(outline[~outline.sport.isin(KEY)])
        .mark_line(color=ss.SLATE, strokeWidth=1, opacity=0.4)
        .encode(x=ex, y=ey, detail="sport:N", order="step:Q"),
        alt.Chart(dots[~dots.sport.isin(KEY)])
        .mark_circle(color=ss.SLATE, size=36, opacity=0.8)
        .encode(x=ex, y=ey),
    ]
    for s, color in KEY.items():
        layers.append(
            alt.Chart(outline[outline.sport == s])
            .mark_line(stroke=color, strokeWidth=2.5, fill=color, fillOpacity=0.13)
            .encode(x=ex, y=ey, order="step:Q")
        )
    for s, (x0, y0) in leaders.items():
        end = dots[dots.sport == s].iloc[0]
        line = pd.DataFrame({"x": [x0, end.x], "y": [y0, end.y], "step": [0, 1]})
        layers.append(
            alt.Chart(line)
            .mark_line(color=KEY.get(s, ss.SLATE), strokeWidth=1)
            .encode(x=ex, y=ey, order="step:Q")
        )
    for s, color in KEY.items():
        layers.append(
            alt.Chart(dots[dots.sport == s])
            .mark_circle(color=color, size=110, opacity=1)
            .encode(x=ex, y=ey)
        )
    for text, (lx, ly, align) in labels.items():
        color = KEY.get("Water Polo" if text == "Water polo" else text, ss.SLATE)
        layers.append(
            alt.Chart(pd.DataFrame({"x": [lx], "y": [ly], "text": [text]}))
            .mark_text(color=color, fontSize=15, fontWeight="bold", align=align, baseline="middle")
            .encode(x=ex, y=ey, text="text:N")
        )
    gap, spread = r["gap"], r["spread"]
    title = alt.TitleParams(
        text=heading,
        subtitle=[
            f"Average gap between two sports: {gap['height']:.1f} cm and {gap['weight']:.1f} kg",
            f"Typical spread inside a sport: {spread['height']:.1f} cm and {spread['weight']:.1f} kg",
        ],
        anchor="start",
        frame="group",
        fontSize=18,
        fontWeight="bold",
        subtitleFontSize=14,
        subtitleColor=ss.INK,
        subtitleLineHeight=20,
    )
    return alt.layer(*layers).properties(width=600, height=520, title=title)


left = panel(
    "early",
    "Rome 1960 to Mexico City 1968",
    {"Diving": (-4.7, -15.7), "Rowing": (4.2, 17.7)},
    {
        "Basketball": (13, 25.5, "left"),
        "Water polo": (22, 7, "left"),
        "Gymnastics": (-19, -14, "right"),
        "Diving": (-7, -17, "left"),
        "Rowing": (1.2, 19, "left"),
    },
    "Height compared with the average sport (cm)",
)
right = panel(
    "late",
    "Beijing 2008 to Rio 2016",
    {"Diving": (-8.5, -17.3), "Rowing": (5.5, 16.8)},
    {
        "Basketball": (17, 32, "right"),
        "Water polo": (32, 9, "left"),
        "Gymnastics": (-19, -23, "right"),
        "Diving": (-8, -18, "left"),
        "Rowing": (1.2, 18, "left"),
    },
    None,
)

chart = ss.finish(
    alt.hconcat(left, right, spacing=40),
    title="The height gap between Olympic men's sports has grown 57% since the 1960s",
    subtitle=[
        "Body size of men in 16 Summer sports without weight classes. Each ellipse is one sport: "
        "the dot marks its average man, the outline holds about half its men.",
        "The average basketball player stood 21 cm above the average gymnast in the 1960s, "
        "and 33 cm above him in 2008-2016.",
    ],
    note=[
        "Grey: athletics, canoeing, cycling, equestrianism, fencing, football, hockey, "
        "modern pentathlon, rowing, sailing, shooting, swimming.",
        "Left out because they were added after the 1960s: trampolining and lightweight rowing "
        "(with them, the growth is 51%) and, for women, rhythmic gymnastics.",
        "Zero is the average of the 16 sport averages in that period. Average gap: mean difference "
        "over all pairs of sports. Spread: mean standard deviation of the sports.",
        "Sports with at least 8 measured men at all six Games. Height and weight known for 96% and "
        "98% of entrants. Women, 7 sports: the height gap went from 4.3 to 7.1 cm.",
    ],
)
ss.save(chart, "judging/recreate/157f")
