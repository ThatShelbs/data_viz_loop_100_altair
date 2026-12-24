"""Body weight by race distance on foot, on ice and in water: split violins, men left, women right."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
BANDWIDTH = 2.2  # kg
SWELL = 6.4  # slot widths per unit of density, the same for every half-violin
TOP = 118

# panel -> (sport, event name after the sex, distances in metres)
PANELS = {
    "On foot": ("Athletics", "{} metres", [100, 200, 400, 800, 1500, 5000, 10000]),
    "On ice": ("Speed Skating", "{} metres", [500, 1000, 1500, 3000, 5000, 10000]),
    "In water": ("Swimming", "{} metres Freestyle", [50, 100, 200, 400, 800, 1500, 10000]),
}
OPEN_WATER = "10 kilometres Open Water"


def load():
    """One row per athlete per event per Games, 1996-2016, with the panel and distance."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year.between(1996, 2016)].drop_duplicates(["id", "games", "event"])
    parts = []
    for panel, (sport, pattern, distances) in PANELS.items():
        for slot, metres in enumerate(distances):
            tail = pattern.format(f"{metres:,}")
            if panel == "In water" and metres == 10000:
                tail = OPEN_WATER
            for sex, word in (("M", "Men's"), ("F", "Women's")):
                d = o[o.event == f"{sport} {word} {tail}"]
                parts.append(d.assign(panel=panel, slot=slot, metres=metres))
    return pd.concat(parts)


def summarise(d):
    keys = ["panel", "sex", "slot", "metres"]
    s = d.groupby(keys).agg(
        entries=("id", "size"),
        n=("weight", "count"),
        mean=("weight", "mean"),
        sd=("weight", "std"),
        height=("height", "mean"),
    )
    return s.reset_index()


def violins(d):
    rows = []
    for (panel, sex, slot), g in d.dropna(subset=["weight"]).groupby(["panel", "sex", "slot"]):
        w = g.weight.to_numpy()
        grid = np.linspace(*np.percentile(w, [1, 99]), 90)
        dens = gaussian_kde(w, bw_method=BANDWIDTH / w.std(ddof=1))(grid)
        side = -1 if sex == "M" else 1
        for y, v in zip(grid, dens):
            rows.append((panel, sex, slot, y, slot, slot + side * SWELL * v))
    return pd.DataFrame(rows, columns=["panel", "sex", "slot", "kg", "x0", "x1"])


def compute_facts(s):
    f = {"entries": int(s.entries.sum()), "with_weight": int(s.n.sum())}
    f["coverage_pct"] = round(100 * f["with_weight"] / f["entries"])
    f["lowest_event_coverage_pct"] = round(100 * (s.n / s.entries).min())
    f["smallest_n"] = int(s.n.min())
    for (panel, sex), g in s.groupby(["panel", "sex"]):
        a, b = g.sort_values("metres").iloc[[0, -1]].to_dict("records")
        diff = a["mean"] - b["mean"]
        half = 1.96 * np.sqrt(a["sd"] ** 2 / a["n"] + b["sd"] ** 2 / b["n"])
        f[f"{panel} {sex}"] = {
            "shortest_m": a["metres"],
            "longest_m": b["metres"],
            "shortest_kg": round(a["mean"], 1),
            "longest_kg": round(b["mean"], 1),
            "lighter_kg": round(diff, 1),
            "lighter_whole_kg": round(diff),
            "lighter_ci95": [round(diff - half, 1), round(diff + half, 1)],
            "lighter_pct": round(100 * diff / a["mean"]),
            "shorter_cm": round(a["height"] - b["height"], 1),
        }
    ten = s[(s.metres == 10000) & (s.sex == "M")].set_index("panel")["mean"]
    f["men_10km_skater_minus_runner_kg"] = round(ten["On ice"] - ten["On foot"], 1)
    f["men_10km_swimmer_minus_runner_kg"] = round(ten["In water"] - ten["On foot"], 1)
    f["by_event"] = s.round(1).to_dict("records")
    return f


def panel_chart(name, v, s, f, first):
    distances = PANELS[name][2]
    count = len(distances)
    sx = alt.Scale(domain=[-0.62, count - 0.38], nice=False)
    sy = alt.Scale(domain=[0, TOP], nice=False)
    names = json.dumps([f"{m:,}" for m in distances])
    ax = alt.Axis(
        values=list(range(count)),
        labelExpr=f"{names}[datum.value]",
        title="Race distance (metres)",
        grid=False,
        labelColor=ss.INK,
        labelFontSize=12,
        labelOverlap=False,
    )
    ay = alt.Axis(
        values=[0, 20, 40, 60, 80, 100],
        labelExpr="datum.value + ' kg'" if first else "''",
        title=None,
    )

    def x(field):
        return alt.X(field, type="quantitative", scale=sx, axis=ax)

    def y(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=ay)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=x("x"), y=y("y"), text="t:N")

    v, s = v[v.panel == name], s[s.panel == name]
    shapes = [
        alt.Chart(v[v.sex == sex])
        .mark_area(orient="horizontal", color=ss.SEX[sex], opacity=0.55, line=False)
        .encode(x=x("x0"), x2="x1", y=y("kg"), detail="slot:N")
        for sex in ("M", "F")
    ]
    base = alt.Chart(s)
    line = base.mark_line(color=ss.INK, strokeWidth=2).encode(
        x=x("slot"), y=y("mean"), detail="sex:N"
    )
    dots = base.mark_point(
        color=ss.INK, size=70, opacity=1, stroke=ss.WHITE, strokeWidth=1.2
    ).encode(x=x("slot"), y=y("mean"))

    men, women = f[f"{name} M"], f[f"{name} F"]
    left = -0.55
    layers = [*shapes, line, dots]
    layers += [
        text([(left, 113, name)], fontSize=19, fontWeight="bold"),
        text(
            [(left, 30.5, f"Men: {men['lighter_whole_kg']} kg lighter")],
            fontSize=20,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        text(
            [
                (
                    left,
                    25,
                    f"{men['shortest_kg']:.1f} kg at {men['shortest_m']:,} m, "
                    f"{men['longest_kg']:.1f} kg at {men['longest_m']:,} m",
                )
            ],
            fontSize=13,
            color=ss.SLATE,
        ),
        text(
            [(left, 14.5, f"Women: {women['lighter_whole_kg']} kg lighter")],
            fontSize=15,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text(
            [
                (
                    left,
                    9.5,
                    f"{women['shortest_kg']:.1f} kg at {women['shortest_m']:,} m, "
                    f"{women['longest_kg']:.1f} kg at {women['longest_m']:,} m",
                )
            ],
            fontSize=13,
            color=ss.SLATE,
        ),
    ]
    return alt.layer(*layers).properties(width=60 * count, height=600)


def main():
    ss.enable()
    d = load()
    s, v = summarise(d), violins(d)
    f = compute_facts(s)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, default=int), encoding="utf-8")
    print(json.dumps({k: x for k, x in f.items() if k != "by_event"}, default=int))
    run, ice = f["On foot M"], f["On ice M"]
    panels = [panel_chart(n, v, s, f, i == 0) for i, n in enumerate(PANELS)]
    chart = ss.finish(
        alt.hconcat(*panels, spacing=26),
        title=[
            f"Male Olympic runners are {run['lighter_whole_kg']} kg lighter at 10,000 m than at 100 m;",
            f"for speed skaters, going from 500 m to 10,000 m makes {ice['lighter_whole_kg']} kg of difference",
        ],
        subtitle=[
            "Body weight of Olympic entrants by race distance, 1996-2016. Each shape is widest at "
            "the most common weights: men on the left in blue, women on the right in green.",
            "Black dots and lines: the average. A half shape means only one sex raced that distance.",
        ],
        note=[
            f"Flat track races, long-track speed skating and freestyle swimming, plus the 10 km "
            f"open-water swim (from 2008). {f['with_weight']:,} of {f['entries']:,} entries have a "
            f"recorded weight ({f['coverage_pct']}%). "
            "Shapes leave out the lightest and heaviest 1%; averages include them.",
            f"The 95% margin on the men's gap is {run['lighter_ci95'][0]:.0f} to "
            f"{run['lighter_ci95'][1]:.0f} kg on foot; on ice it runs from "
            f"{-ice['lighter_ci95'][0]:.0f} kg heavier to {ice['lighter_ci95'][1]:.0f} kg lighter, "
            "so there may be no gap at all. Stops at 2016 because few weights are recorded later.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
