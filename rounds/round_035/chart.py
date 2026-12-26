"""The longest race open to women, as a share of the men's longest, in four Olympic disciplines."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
# panel name: (sport, season, stroke suffix, unit, men's longest race in metres, its name)
PANELS = {
    "Running": ("Athletics", "Summer", "", "metres", 42195, "marathon"),
    "Pool swimming": ("Swimming", "Summer", " Freestyle", "metres", 1500, "1,500 m"),
    "Cross-country skiing": ("Cross Country Skiing", "Winter", "", "kilometres", 50000, "50 km"),
    "Speed skating": ("Speed Skating", "Winter", "", "metres", 10000, "10,000 m"),
}
SCOPE = {"Pool swimming": "Freestyle, since 1908"}  # third line of the panel label
WIDTH, PANEL, X0, X1 = 900, 128, 1896, 2030


def distances(o, sport, season, suffix, unit):
    """Individual races only: strip sport and sex from the event name, keep '<number> <unit>'."""
    s = o[(o.sport == sport) & (o.season == season)].copy()
    core = s.event.str.slice(len(sport) + 1).str.replace(
        r"^(?:Men|Women)'s |, (?:Men|Women)$", "", regex=True
    )
    number = core.str.extract(rf"^([\d,]+) {unit}{suffix}(?: \((?:Classical|Freestyle)\))?$")[0]
    s["metres"] = pd.to_numeric(number.str.replace(",", ""), errors="coerce").astype(float)
    if unit == "kilometres":
        s["metres"] *= 1000
    s.loc[core == "Marathon", "metres"] = 42195
    return s.dropna(subset=["metres"])


def name(m):
    return "Marathon" if m == 42195 else f"{m / 1000:.0f} km" if m >= 10000 else f"{m:,.0f} m"


def build(o):
    steps, rows = [], []
    for panel, (sport, season, suffix, unit, longest, label) in PANELS.items():
        d = distances(o, sport, season, suffix, unit)
        games = sorted(o[o.season == season].year.unique())
        start = int(d[(d.sex == "M") & (d.metres == longest)].year.min())
        women = d[d.sex == "F"].groupby("year").metres.max()
        full = women[women == longest]
        opened = int(full.index.min()) if len(full) else None
        runs = []
        for g in [g for g in games if g >= start]:
            m = float(women.get(g, 0))
            if runs and runs[-1]["metres"] == m:
                continue
            if runs:
                runs[-1]["x2"] = int(g)
            runs.append(dict(panel=panel, x=int(g), x2=X1, metres=m, share=100 * m / longest))
        steps += runs
        before = [r for r in runs if r["metres"] < longest][-1]
        rows.append(
            dict(
                panel=panel,
                longest=label,
                men_first=start,
                women_first=opened,
                wait_years=(opened or int(games[-1])) - start,
                last_ceiling=name(before["metres"]),
                last_ceiling_share=round(before["share"], 1),
            )
        )
    return pd.DataFrame(steps), rows


def main():
    ss.enable()
    o = pd.read_parquet(
        ROOT / "data" / "olympics.parquet", columns=["sex", "year", "season", "sport", "event"]
    ).drop_duplicates()
    steps, rows = build(o[o.year != 1906])
    opened = [r["wait_years"] for r in rows if r["women_first"]]
    early = distances(o[o.year == 1900], *PANELS["Pool swimming"][:4])
    open_water = o[
        o.event.str.contains("10 kilometres") & o.sport.isin(["Swimming", "Marathon Swimming"])
    ]
    first_open = open_water.groupby("sex").year.min()
    facts = {
        "wait_min": min(opened),
        "wait_max": max(opened),
        "year_before_women_marathon": rows[0]["women_first"] - 4,
        "men_longest_swim_1900_m": int(early.metres.max()),
        "open_water_10km_first_year": {"women": int(first_open["F"]), "men": int(first_open["M"])},
        "panels": rows,
        "steps": steps.assign(share=steps.share.round(1)).to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(steps.to_string(), *rows, sep="\n")

    y = alt.Scale(domain=[0, 100], nice=False)
    sx = alt.Scale(domain=[X0, X1], nice=False, zero=False)
    charts = []
    for i, r in enumerate(rows):
        d = steps[steps.panel == r["panel"]]
        last = i == len(rows) - 1
        x = alt.X(
            "x:Q",
            scale=sx,
            axis=alt.Axis(
                values=list(range(1900, 2021, 20)),
                format="d",
                title=None,
                labels=last,
                grid=False,
                ticks=last,
                tickColor=ss.SLATE,
                labelFontSize=13,
            ),
        )
        ax = alt.Axis(
            values=[0, 50, 100], title=None, labelExpr="datum.value + '%'", labelFontSize=12
        )

        def area(df, color, opacity, field="share:Q"):
            return (
                alt.Chart(df)
                .mark_area(interpolate="step-after", color=color, opacity=opacity)
                .encode(x=x, y=alt.Y(field, scale=y, axis=ax))
            )

        def text(df, **mark):
            return (
                alt.Chart(df)
                .mark_text(**mark)
                .encode(x=x, y=alt.Y("y:Q", scale=y, axis=ax), text="t:N")
            )

        def fixed(px, py, t, **mark):
            return (
                alt.Chart(pd.DataFrame({"t": [t]}))
                .mark_text(baseline="middle", **mark)
                .encode(x=alt.value(px), y=alt.value(py), text="t:N")
            )

        ends = [r["men_first"], X1]
        line = pd.concat([d[["x", "share"]], pd.DataFrame([dict(x=X1, share=d.share.iloc[-1])])])
        full = d[d.share == 100]
        labels = d[(d.metres > 0) & (d.share < 100)]
        labels = labels.assign(t=labels.metres.map(name), y=labels.share)
        short = labels.x2 - labels.x < 6  # one-Games steps: label ends at the step's right edge
        green = dict(fontSize=13, color=ss.PINE, fontWeight="bold")
        # a label that would straddle the 50% gridline: blank the line across that step
        crossed = labels[(labels.share < 50) & (labels.share > 34)]
        layers = [
            alt.Chart(crossed.assign(low=48, high=52))
            .mark_rect(color=ss.WHITE)
            .encode(x=x, x2="x2:Q", y=alt.Y("low:Q", scale=y, axis=ax), y2="high:Q"),
            area(pd.DataFrame(dict(x=ends, share=100)), ss.BLUE, 0.13),
            area(line, ss.PINE, 1),
            text(labels[~short], align="left", baseline="bottom", dx=3, dy=-3, **green),
            text(
                labels[short].assign(x=labels[short].x2),
                align="right",
                baseline="bottom",
                dx=-3,
                dy=-3,
                **green,
            ),
            text(
                pd.DataFrame(
                    [
                        dict(
                            x=r["men_first"],
                            y=100,
                            t=f"Men race the {r['longest']} from {r['men_first']}",
                        )
                    ]
                ),
                align="left",
                baseline="top",
                dx=8,
                dy=9,
                fontSize=13,
                color=ss.BLUE,
                fontWeight="bold",
            ),
        ]
        if len(full):
            narrow = X1 - full.x.iloc[0] < 20
            layers.append(
                text(
                    full.assign(y=100, t=f"Women: {r['women_first']}"),
                    align="right" if narrow else "left",
                    baseline="top",
                    dx=-7 if narrow else 8,
                    dy=9,
                    fontSize=13,
                    fontWeight="bold",
                    color=ss.PINE if narrow else ss.WHITE,
                )
            )
        waiting = not r["women_first"]
        layers += [
            fixed(-60, 14, r["panel"], align="right", fontSize=15, fontWeight="bold"),
            fixed(
                -60,
                35,
                f"Men's longest: {r['longest']}",
                align="right",
                fontSize=12,
                color=ss.SLATE,
            ),
            fixed(
                WIDTH + 18,
                48,
                f"{r['wait_years']} years",
                align="left",
                fontSize=26,
                fontWeight="bold",
            ),
            fixed(
                WIDTH + 18,
                74,
                "and still waiting" if waiting else "behind the men",
                align="left",
                fontSize=13,
                color=ss.SLATE,
            ),
        ]
        if r["panel"] in SCOPE:
            layers.append(
                fixed(-60, 52, SCOPE[r["panel"]], align="right", fontSize=12, color=ss.SLATE)
            )
        charts.append(alt.layer(*layers).properties(width=WIDTH, height=PANEL))
    chart = alt.vconcat(*charts, spacing=26)
    lo, hi = facts["wait_min"], facts["wait_max"]
    chart = ss.finish(
        chart,
        title=[
            f"Women waited {lo} to {hi} years to race the longest distance",
            "in Olympic running, pool swimming and skiing",
        ],
        subtitle=[
            "Green: women's longest individual race of the kind named at left, at each Games, as a share "
            "of the men's longest. Pale blue: the part closed to them.",
            f"In {rows[0]['women_first'] - 4} women could run no farther than {rows[0]['last_ceiling']}, "
            f"{rows[0]['last_ceiling_share']:.0f}% of a marathon. Women speed skaters still have no 10,000 m.",
        ],
        note=[
            "Each step holds until the next Games, across cancelled ones. The 1906 Games are left out. "
            "Running is flat races and the marathon. Skiing is cross-country, whatever the technique.",
            "Pool swimming is freestyle, from the first 1,500 m in 1908; in 1900 men swam up to "
            f"{facts['men_longest_swim_1900_m']:,} m. It leaves out the 10 km open-water swim, which women "
            f"have raced since it began in {facts['open_water_10km_first_year']['women']}, as men have.",
            "Relays, walks, hurdles, steeplechase, pursuits and skiathlons are also left out.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
