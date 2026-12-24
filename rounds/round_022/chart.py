"""Slopegraph of the men-women age gap in 15 Summer sports, 1976-84 against 2008-16."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ERAS = {1976: "then", 1980: "then", 1984: "then", 2008: "now", 2012: "now", 2016: "now"}
MIN_N = 30  # men and women needed in each period
W, H, Y_MAX = 1060, 800, 6
LEFT, RIGHT = 300, 720  # x position of the two stations, in pixels
FLAT = 0.1  # changes smaller than this many years count as no change
STEP = 0.155  # smallest vertical distance between labels, in years


def dodge(values: pd.Series) -> pd.Series:
    """Move labels apart by at least STEP, staying as close as possible to their values."""
    order = values.sort_values()
    groups = [[[v], v] for v in order]
    merged = True
    while merged:
        merged = False
        for i in range(len(groups) - 1):
            (a, ca), (b, cb) = groups[i], groups[i + 1]
            if (cb - (len(b) - 1) * STEP / 2) - (ca + (len(a) - 1) * STEP / 2) < STEP - 1e-9:
                both = a + b
                groups[i : i + 2] = [[both, max(np.mean(both), (len(both) - 1) * STEP / 2 + 0.04)]]
                merged = True
                break
    spots = [c + (j - (len(g) - 1) / 2) * STEP for g, c in groups for j in range(len(g))]
    return pd.Series(spots, index=order.index)


def main() -> None:
    ss.enable()
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & (d.sport != "Art Competitions")]
    d = d[~d.event.str.contains("Beach")].drop_duplicates(["year", "id", "sport"])
    every = d[d.age.notna()].assign(age=lambda x: x.age.astype(float))
    d = d[d.year.isin(list(ERAS))]
    known = float(d.age.notna().mean())
    d = d[d.age.notna()].assign(era=d.year.map(ERAS), age=d.age.astype(float))

    g = d.groupby(["sport", "era", "sex"]).age.agg(["mean", "count", "var"])
    n = g["count"].unstack(["era", "sex"])
    keep = n.index[(n.fillna(0) >= MIN_N).all(axis=1)]
    m = g["mean"].unstack(["era", "sex"]).loc[keep]
    se = np.sqrt((g["var"] / g["count"]).unstack(["era", "sex"]).loc[keep].sum(axis=1))
    t = pd.DataFrame(
        {
            "then": m["then", "M"] - m["then", "F"],
            "now": m["now", "M"] - m["now", "F"],
        }
    )
    t["change"] = t.now - t.then
    t["clear"] = t.change.abs() > 1.96 * se
    t["y_then"], t["y_now"] = dodge(t.then), dodge(t.now)
    t = t.reset_index()
    t["name"] = t.sport.replace({"Athletics": "Track and field"})
    narrowed, other = t[t.change <= -FLAT], t[t.change > -FLAT]
    wider, flat = t[t.change >= FLAT], t[t.change.abs() < FLAT]

    # The same 15 sports in every run of three Games in a row: how early the comparison
    # can start, and when the narrowing happened
    years = sorted(every.year.unique())
    windows = {}
    for run in zip(years, years[1:], years[2:], strict=False):
        w = every[every.year.isin(run)].groupby(["sport", "sex"]).age.agg(["mean", "count"])
        w = w.unstack("sex").reindex(keep)
        windows[f"{run[0]}-{run[2]}"] = {
            "qualify": int((w["count"].fillna(0) >= MIN_N).all(axis=1).sum()),
            "gap": w["mean"]["M"] - w["mean"]["F"],
        }
    first_full = next(k for k, w in windows.items() if w["qualify"] == len(keep))
    assert first_full == "1976-1984"
    path = {k: windows[k]["gap"] for k in ("1976-1984", "1988-1996", "1996-2004", "2008-2016")}
    since = path["2008-2016"] - path["1996-2004"]

    # Mean age by sex, as the unweighted average of the same 15 sports
    ages = m.mean()
    women_up = ages["now", "F"] - ages["then", "F"]
    men_up = ages["now", "M"] - ages["then", "M"]

    people = d.drop_duplicates(["year", "id"])
    a = people.groupby(["era", "sex"]).age.mean()
    gap = {e: a[e, "M"] - a[e, "F"] for e in ("then", "now")}
    average = t[["then", "now"]].mean()

    x_scale = alt.Scale(domain=[0, W], nice=False)
    y_scale = alt.Scale(domain=[0, Y_MAX], nice=False)

    def text(px, py, label, color=ss.INK, size=14, weight="normal", align="left"):
        frame = pd.DataFrame({"x": [px], "y": [py], "label": [label]})
        return (
            alt.Chart(frame)
            .mark_text(align=align, color=color, fontSize=size, fontWeight=weight)
            .encode(x=alt.X("x:Q", scale=x_scale, axis=None), y=pos("y"), text="label:N")
        )

    def pos(field):
        return alt.Y(f"{field}:Q", scale=y_scale, axis=None)

    def rule(frame, x1, y1, x2, y2, **style):
        frame = frame.assign(x1=x1, x2=x2)
        return (
            alt.Chart(frame)
            .mark_rule(**style)
            .encode(x=alt.X("x1:Q", scale=x_scale, axis=None), x2="x2:Q", y=pos(y1), y2=f"{y2}:Q")
        )

    def slopes(frame, color, width, opacity=1.0):
        layers = [
            rule(frame, LEFT, "then", RIGHT, "now", color=color, strokeWidth=width, opacity=opacity)
        ]
        for px, field in ((LEFT, "then"), (RIGHT, "now")):
            layers.append(
                alt.Chart(frame.assign(x=px))
                .mark_point(color=color, size=30 * width, opacity=1)
                .encode(x=alt.X("x:Q", scale=x_scale, axis=None), y=pos(field))
            )
        return layers

    hero = t[t.sport == "Athletics"]
    grid = pd.DataFrame({"y": range(Y_MAX + 1)})
    # Gridlines run between the stations only, so none passes through a label
    layers = [
        rule(grid, LEFT, "y", RIGHT, "y", color=ss.MIST, strokeWidth=1),
        rule(grid, 0, "y", 60, "y", color=ss.MIST, strokeWidth=1),
    ]
    # Each vertical rule reaches the lowest dot, even when that is below zero
    for px, field in ((LEFT, "then"), (RIGHT, "now")):
        station = pd.DataFrame({"y": [min(0, t[field].min())], "y2": [Y_MAX]})
        layers.append(rule(station, px, "y", px, "y2", color=ss.SLATE, strokeWidth=1))
    layers += slopes(narrowed[narrowed.sport != "Athletics"], ss.PINE, 2, 0.45)
    layers += slopes(other, ss.SLATE, 2, 0.6)
    layers += slopes(hero, ss.PINE, 6)
    for field, spot, px, sign in (("then", "y_then", LEFT, -1), ("now", "y_now", RIGHT, 1)):
        layers.append(
            rule(t, px + 8 * sign, field, px + 28 * sign, spot, color=ss.SLATE, opacity=0.4)
        )
        for r in t.itertuples():
            star = r.sport == "Athletics"
            color = ss.PINE if star else ss.INK if r.change <= -FLAT else ss.SLATE
            size, weight = (16, "bold") if star else (13, "normal")
            value = f"{round(getattr(r, field), 1) + 0.0:.1f}"
            label = f"{r.name}  {value}" if sign < 0 else f"{value}  {r.name}"
            if getattr(r, field) < 0:
                label += " (women slightly older)"
            align = "right" if sign < 0 else "left"
            layers.append(text(px + 33 * sign, getattr(r, spot), label, color, size, weight, align))
    # Scale labels on the far left
    layers += [
        text(0, v + 0.08, "Same age" if v == 0 else f"{v} year{'s' * (v > 1)}", ss.SLATE, 12)
        for v in range(Y_MAX + 1)
    ]
    note_x = 745
    layers += [
        text(note_x, 3.18, f"Average of these {len(t)} sports:", size=17, weight="bold"),
        text(
            note_x, 3.0, f"{average.then:.1f} years, then {average.now:.1f}", size=17, weight="bold"
        ),
        text(note_x, 2.78, "The drop came early: the average was already", ss.SLATE),
        text(
            note_x,
            2.63,
            f"{path['1996-2004'].mean():.1f} in 1996-2004 and has barely moved since.",
            ss.SLATE,
        ),
        text(note_x, 2.41, "In these sports women's average age rose", ss.SLATE),
        text(note_x, 2.26, f"{women_up:.1f} years, men's {men_up:.1f}.", ss.SLATE),
    ]
    main_chart = alt.layer(*layers).properties(width=W, height=H)
    heads = alt.layer(
        text(LEFT, 3, "1976-84", size=18, weight="bold", align="center"),
        text(RIGHT, 3, "2008-16", size=18, weight="bold", align="center"),
    ).properties(width=W, height=30)
    chart = alt.vconcat(heads, main_chart, spacing=4)

    title = [
        f"The age gap between men and women narrowed in {len(narrowed)} of {len(t)}",
        "Olympic sports, almost vanishing in track and field",
    ]
    chart = ss.finish(
        chart,
        title=title,
        subtitle=[
            "How many years younger the average woman was than the average man in the same sport.",
            "Green lines: the gap narrowed. Grey lines: it did not. Each period pools three Summer Games.",
        ],
        note=[
            f"The {len(t)} sports with at least {MIN_N} men and {MIN_N} women of known age in both periods. "
            "Each athlete counts once per Games and sport. Beach volleyball is left out.",
            f"{int(narrowed.clear.sum())} of the {len(narrowed)} falls are larger than chance would explain (95% level); "
            f"{int(wider.clear.sum()) or 'neither'} of the {len(wider)} rises is. "
            f"Changes under {FLAT} years count as none. Age is known for {known:.1%} of entrants.",
            f"Starts at 1976-84, the earliest three Games in a row in which all {len(t)} sports qualify. "
            "Averages give every sport equal weight.",
            "Stops at 2016 because the 2020 and 2024 records list some team coaches as competitors, which inflates men's ages.",
        ],
    )
    ss.save(chart, HERE)

    facts = {
        "sports": len(t),
        "narrowed": len(narrowed),
        "widened": len(wider),
        "unchanged": len(flat),
        "narrowed_clear_95": int(narrowed.clear.sum()),
        "widened_clear_95": int(wider.clear.sum()),
        "age_known_share": round(known, 4),
        "all_sports_gap": {k: round(float(v), 2) for k, v in gap.items()},
        "mean_age": {f"{e}_{s}": round(float(v), 2) for (e, s), v in a.items()},
        "average_of_sport_ages": {f"{e}_{x}": round(float(v), 2) for (e, x), v in ages.items()},
        "women_older_by": round(float(women_up), 2),
        "men_older_by": round(float(men_up), 2),
        "average_gap_by_period": {k: round(float(v.mean()), 2) for k, v in path.items()},
        "track_and_field_gap_by_period": {
            k: round(float(v["Athletics"]), 2) for k, v in path.items()
        },
        "since_1996_2004": {
            "narrowed": int((since <= -FLAT).sum()),
            "widened": int((since >= FLAT).sum()),
            "unchanged": int((since.abs() < FLAT).sum()),
            "still_narrowing": sorted(since.index[since <= -FLAT]),
        },
        "first_period_all_sports_qualify": first_full,
        "sports_qualifying_1972_1980": windows["1972-1980"]["qualify"],
        "track_and_field_mean_age": {
            f"{e}_{x}": round(float(m.loc["Athletics", (e, x)]), 2)
            for e in ("then", "now")
            for x in ("F", "M")
        },
        "average_of_sport_gaps": {k: round(float(v), 2) for k, v in average.items()},
        "by_sport": {
            r.sport: {
                "then": round(r.then, 2),
                "now": round(r.now, 2),
                "change": round(r.change, 2),
                "clear_95": bool(r.clear),
                "women_then": int(n.loc[r.sport, ("then", "F")]),
                "women_now": int(n.loc[r.sport, ("now", "F")]),
            }
            for r in t.itertuples()
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
