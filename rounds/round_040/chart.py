"""Histogram of Olympians' recorded weights in 1 kg bins: the USA against the rest of the world."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d

from src import slipstream as ss

HERE = Path(__file__).parent
LB = 0.45359237
WEIGHT_CLASS = ["Boxing", "Wrestling", "Weightlifting", "Judo", "Taekwondo"]
X_MAX, Y_MAX = 120, 6


def to_kg(pounds):
    return int(np.floor(pounds * LB + 0.5))


TEN_LB = {to_kg(p): p for p in range(60, 401, 10)}
FIVE_LB = {to_kg(p): p for p in range(65, 401, 10)}
FIVE_KG = {k: k for k in range(25, 181, 5)}


def histogram(w):
    """Percent of athletes in each 1 kg bin, and the same after Gaussian smoothing (sd 3 kg)."""
    counts = np.bincount(w, minlength=260).astype(float)
    pct = 100 * counts / counts.sum()
    return pct, gaussian_filter1d(pct, 3)


def share(w, bins):
    pct, smooth = histogram(w)
    on = [b for b in bins if b < len(pct)]
    return {
        "n": int(len(w)),
        "actual_pct": round(pct[on].sum(), 2),
        "expected_pct": round(smooth[on].sum(), 2),
    }


# One weight per athlete: the first Games at which it is recorded, 1896-2016
df = pd.read_parquet("data/olympics.parquet")
df = df[(df.sport != "Art Competitions") & (df.year <= 2016)]
n_all = df.id.nunique()
a = df.dropna(subset=["weight"]).sort_values(["year", "season", "id"], kind="stable")
a = a.drop_duplicates("id")
a = a.assign(w=np.floor(a.weight + 0.5).astype(int))
usa, rest = a[a.noc == "USA"], a[a.noc != "USA"]
can = a[a.noc == "CAN"]
usa_open = usa[~usa.sport.isin(WEIGHT_CLASS)]
rest_open = rest[~rest.sport.isin(WEIGHT_CLASS)]

facts = {
    "athletes_with_weight": int(len(a)),
    "coverage_pct": round(100 * len(a) / n_all, 1),
    "usa_ten_lb": share(usa.w, TEN_LB),
    "usa_five_lb_between": share(usa.w, FIVE_LB),
    "usa_any_five_lb": share(usa.w, sorted({*TEN_LB, *FIVE_LB})),
    "usa_five_kg": share(usa.w, FIVE_KG),
    "rest_five_kg": share(rest.w, FIVE_KG),
    "rest_ten_lb": share(rest.w, TEN_LB),
    "usa_ten_lb_no_weight_classes": share(usa_open.w, TEN_LB),
    "rest_five_kg_no_weight_classes": share(rest_open.w, FIVE_KG),
    "usa_ten_lb_debut_2000_2016": share(usa[usa.year >= 2000].w, TEN_LB),
    "canada_to_1976_ten_lb": share(can[can.year <= 1976].w, TEN_LB),
    "canada_to_1976_five_kg": share(can[can.year <= 1976].w, FIVE_KG),
    "canada_after_1976_ten_lb": share(can[can.year > 1976].w, TEN_LB),
    "canada_after_1976_five_kg": share(can[can.year > 1976].w, FIVE_KG),
    "grey_spikes_kg_to_lb": {to_kg(p): p for p in (125, 135, 145, 155, 165, 175)},
    "usa_pct_at_70_75_77_kg": [round(histogram(usa.w)[0][k], 2) for k in (70, 75, 77)],
    "round_in_both_units_to_120kg": {
        "multiples_of_10_lb": [k for k in TEN_LB if k in FIVE_KG and k <= X_MAX],
        "other_multiples_of_5_lb": [k for k in FIVE_LB if k in FIVE_KG and k <= X_MAX],
    },
    "usa_not_shown_over_120kg": int((usa.w > X_MAX).sum()),
    "rest_not_shown_over_120kg": int((rest.w > X_MAX).sum()),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


def panel(w, round_bins, label_bins, head, big, body, last):
    pct, smooth = histogram(w)
    k = np.arange(25, X_MAX + 1)
    d = pd.DataFrame({"kg": k, "pct": pct[k], "expected": smooth[k]})
    d["x0"], d["x1"], d["zero"] = d.kg - 0.42, d.kg + 0.42, 0
    d["round"] = d.kg.isin(list(round_bins))
    labels = pd.DataFrame({"kg": list(label_bins), "text": [str(v) for v in label_bins.values()]})
    # Keep each label clear of the curve, which is higher just to the right on the way up
    labels["pct"] = np.maximum(pct[labels.kg], smooth[labels.kg + 2])

    x = alt.X(
        "x0:Q",
        scale=alt.Scale(domain=[0, X_MAX + 1], nice=False),
        axis=alt.Axis(
            values=list(range(0, X_MAX + 1, 10)),
            labelExpr="datum.value + ' kg'",
            title="Recorded weight, one bar per kilogram" if last else None,
            grid=False,
        ),
    )
    y_axis = alt.Axis(values=[0, 1, 2, 3, 4, 5], labelExpr="datum.value + '%'", title=None)
    y = alt.Y("pct:Q", scale=alt.Scale(domain=[0, Y_MAX], nice=False), axis=y_axis)
    bars = (
        alt.Chart(d)
        .mark_bar()
        .encode(
            x=x,
            x2="x1:Q",
            y=y,
            y2="zero:Q",
            color=alt.condition("datum.round", alt.value(ss.BLUE), alt.value(ss.SLATE)),
            opacity=alt.condition("datum.round", alt.value(1), alt.value(0.3)),
        )
    )
    curve = alt.Chart(d).mark_line(color=ss.INK, strokeWidth=1.8).encode(x="kg:Q", y="expected:Q")
    tips = (
        alt.Chart(labels)
        .mark_text(dy=-8, color=ss.BLUE, fontWeight="bold", fontSize=12)
        .encode(x="kg:Q", y="pct:Q", text="text:N")
    )

    def note(lines, x_px, y_px, **style):
        return (
            alt.Chart(pd.DataFrame({"t": ["\n".join(lines)]}))
            .mark_text(align="left", baseline="top", lineBreak="\n", **style)
            .encode(x=alt.value(x_px), y=alt.value(y_px), text="t:N")
        )

    def backing(x0, y0, x1, y1):
        """White patch that stops the gridlines from running through a note."""
        return (
            alt.Chart(pd.DataFrame({"t": [0]}))
            .mark_rect(color=ss.WHITE)
            .encode(x=alt.value(x0), y=alt.value(y0), x2=alt.value(x1), y2=alt.value(y1))
        )

    texts = [
        backing(0, 28, 250, 150),
        backing(1005, 54, 1211, 198) if not last else backing(1005, 74, 1211, 124),
        note([head], 14, 4, fontSize=17, fontWeight="bold", color=ss.INK),
        note([big], 14, 34, fontSize=44, fontWeight="bold", color=ss.BLUE),
        note(body, 14, 90, fontSize=13, lineHeight=19, color=ss.SLATE),
    ]
    if not last:
        side = [
            "Grey spikes are pounds too",
            "70 and 75 kg are 155 and",
            "165 lb, round in both units;",
            "57, 61, 66 and 79 kg are",
            "125, 135, 145 and 175 lb.",
            f"Fives and tens: {facts['usa_any_five_lb']['actual_pct']:.0f}%,",
            f"against {facts['usa_any_five_lb']['expected_pct']:.0f}% if smooth",
        ]
        texts.append(note(side[:1], 1015, 60, fontSize=13, fontWeight="bold", color=ss.INK))
        texts.append(note(side[1:], 1015, 80, fontSize=13, lineHeight=19, color=ss.SLATE))
    else:
        texts.append(
            note(
                ["Black line: a smooth spread,", "with no favourite numbers"],
                1015,
                80,
                fontSize=13,
                lineHeight=19,
                color=ss.INK,
            )
        )
    return alt.layer(bars, curve, tips, *texts).properties(width=1210, height=290)


ss.enable()
u, r = facts["usa_ten_lb"], facts["rest_five_kg"]
top = panel(
    usa.w,
    TEN_LB,
    {to_kg(p): f"{p} lb" if p == 100 else p for p in range(100, 241, 10)},
    "United States",
    f"{u['actual_pct']:.0f}%",
    [
        "sit on a multiple of 10 pounds.",
        f"A smooth spread would put {u['expected_pct']:.0f}% there.",
        f"{u['n']:,} athletes",
    ],
    last=False,
)
bottom = panel(
    rest.w,
    FIVE_KG,
    {k: f"{k} kg" if k == 45 else k for k in range(45, 111, 5)},
    "Rest of the world",
    f"{r['actual_pct']:.0f}%",
    [
        "sit on a multiple of 5 kilos.",
        f"A smooth spread would put {r['expected_pct']:.0f}% there.",
        f"{r['n']:,} athletes",
    ],
    last=True,
)
chart = ss.finish(
    alt.vconcat(top, bottom, spacing=34),
    title=[
        f"US Olympians' weights cluster on round pounds, {u['actual_pct']:.0f}% at a multiple of ten;",
        "everyone else's cluster on round kilos",
    ],
    subtitle=[
        "Share of athletes at each recorded weight, Summer and Winter Games, 1896-2016. All weights are stored in kilograms.",
        "Blue bars: round numbers, in pounds for the United States and in kilos for everyone else.",
    ],
    note=[
        f"One weight per athlete, from the first Games where it is recorded; {facts['coverage_pct']:.0f}% of athletes have one. "
        "Pounds are converted and rounded to the nearest kilo.",
        f"Not drawn: {facts['usa_not_shown_over_120kg']} US and {facts['rest_not_shown_over_120kg']:,} other athletes above 120 kg; "
        "they count in the percentages. The black line smooths the bars (Gaussian, 3 kg).",
        "Without boxing, wrestling, weightlifting, judo and taekwondo the shares are "
        f"{facts['usa_ten_lb_no_weight_classes']['actual_pct']:.0f}% and "
        f"{facts['rest_five_kg_no_weight_classes']['actual_pct']:.0f}%. Art Competitions are excluded.",
    ],
)
ss.save(chart, HERE)
