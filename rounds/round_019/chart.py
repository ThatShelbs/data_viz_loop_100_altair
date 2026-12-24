"""How much medal-winning strength was missing from Moscow 1980 and Los Angeles 1984, by sport."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STEP, BAR, EDGE, HALF = 29, 19, 92, 500  # row pitch, bar height, half label column, px for 100%
LABELS = {
    "Athletics": "Track and field",
    "Hockey": "Field hockey",
    "Modern Pentathlon": "Modern pentathlon",
    "Water Polo": "Water polo",
}


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.isin([1976, 1980, 1984, 1988])]
    return o.astype({c: object for c in ("sport", "event", "noc", "medal")})


def main():
    ss.enable()
    o = load()
    present = {y: set(d.noc) for y, d in o.groupby("year")}
    held = {y: set(d.sport) for y, d in o.groupby("year")}
    every_time = set.intersection(*held.values())
    m = o[o.year.isin([1976, 1988]) & o.medal.notna()]
    m = m.drop_duplicates(["year", "event", "noc", "medal"])
    dropped = m[~m.sport.isin(every_time)]
    m = m[m.sport.isin(every_time)]
    m = m.assign(moscow=~m.noc.isin(present[1980]), la=~m.noc.isin(present[1984]))

    t = m.groupby("sport").agg(n=("la", "size"), moscow_n=("moscow", "sum"), la_n=("la", "sum"))
    t["moscow"], t["la"] = t.moscow_n / t.n, t.la_n / t.n
    t["gap"] = t.la - t.moscow
    t = t.sort_values(["gap", "n"], ascending=False).reset_index()
    by_year = m.groupby("year")[["moscow", "la"]].mean()
    gold = m[m.medal == "Gold"]
    f = {
        "medals": len(m),
        "moscow_medals": int(m.moscow.sum()),
        "la_medals": int(m.la.sum()),
        "moscow_pct": round(100 * m.moscow.mean()),
        "la_pct": round(100 * m.la.mean()),
        "moscow_gold_pct": round(100 * gold.moscow.mean()),
        "la_gold_pct": round(100 * gold.la.mean()),
        "nations_at_moscow": len(present[1980]),
        "nations_at_la": len(present[1984]),
        "nations_1976_or_1988_not_at_moscow": len((present[1976] | present[1988]) - present[1980]),
        "nations_1976_or_1988_not_at_la": len((present[1976] | present[1988]) - present[1984]),
        "by_benchmark_year_pct": (100 * by_year).round(2).to_dict("index"),
        "sports": len(t),
        "sports_hit_harder_by_1984": int((t.gap > 0).sum()),
        "sports_dropped": sorted(dropped.sport.unique()),
        "medals_dropped": len(dropped),
        "medal_nations_missing_moscow": sorted(m[m.moscow].noc.unique()),
        "medal_nations_missing_la": sorted(m[m.la].noc.unique()),
        "missing_both": sorted(m[m.moscow & m.la].noc.unique()),
        "by_sport": t.round(4).to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, default=int), encoding="utf-8")
    print({k: v for k, v in f.items() if k != "by_sport"})
    print(t.round(3).to_string())

    # Row 0 is the total; sports start after a gap.
    total = dict(sport="All sports", n=len(m), moscow=m.moscow.mean(), la=m.la.mean())
    rows = pd.concat([pd.DataFrame([total]), t], ignore_index=True)
    rows["y"] = [0.0] + [66 + i * STEP for i in range(len(t))]
    rows["half"] = [17.0] + [BAR / 2] * len(t)
    bars = []
    for side, field in ((-1, "moscow"), (1, "la")):
        other = "la" if field == "moscow" else "moscow"
        d = rows.assign(side=side, v=rows[field], bigger=rows[field] > rows[other])
        d["x"] = side * EDGE
        d["x2"] = side * (EDGE + d.v * HALF)
        d["lx"] = d.x2 + side * 7
        d["t"] = (100 * d.v).round().astype(int).astype(str) + "%"
        d["y1"], d["y2"] = d.y - d.half, d.y + d.half
        bars.append(d)
    bars = pd.concat(bars, ignore_index=True)

    x_lo, x_hi = -(EDGE + 0.82 * HALF), EDGE + 0.82 * HALF + 90
    top, bottom = -76, rows.y.max() + 14
    sx = alt.Scale(domain=[x_lo, x_hi], nice=False)
    sy = alt.Scale(domain=[bottom, top], nice=False)

    def ex(name="x"):
        return alt.X(f"{name}:Q", scale=sx, axis=None)

    def ey(name="y"):
        return alt.Y(f"{name}:Q", scale=sy, axis=None)

    def text(d, field="t", x="x", **mark):
        return alt.Chart(d).mark_text(**mark).encode(x=ex(x), y=ey(), text=f"{field}:N")

    def say(x, y, s, **mark):
        return text(pd.DataFrame({"x": [x], "y": [y], "t": [s]}), **mark)

    def bar(side, bigger, color, opacity):
        d = bars[(bars.side == side) & (bars.bigger == bigger)]
        return (
            alt.Chart(d)
            .mark_rect(color=color, opacity=opacity)
            .encode(x=ex(), x2="x2:Q", y=ey("y1"), y2="y2:Q")
        )

    zero = pd.DataFrame(
        [dict(x=e * EDGE, y=a, y2=b) for e in (-1, 1) for a, b in ((-17, 17), (52, bottom))]
    )
    baseline = alt.Chart(zero).mark_rule(color=ss.SLATE).encode(x=ex(), y=ey(), y2="y2:Q")
    sports = rows.iloc[1:].assign(x=0, name=lambda d: d.sport.replace(LABELS))
    layers = [
        bar(-1, True, ss.INK, 1),
        bar(-1, False, ss.INK, 0.3),
        bar(1, True, ss.BLUE, 1),
        bar(1, False, ss.BLUE, 0.3),
        text(sports, "name", fontSize=13),
        say(0, 0, "All sports", fontSize=17, fontWeight="bold"),
        say(-EDGE, -56, "Missing from Moscow 1980", align="right", fontSize=17, fontWeight="bold"),
        say(
            -EDGE,
            -34,
            f"{f['nations_at_moscow']} nations came; the United States led the boycott",
            align="right",
            fontSize=13,
            color=ss.SLATE,
        ),
        say(
            EDGE,
            -56,
            "Missing from Los Angeles 1984",
            align="left",
            fontSize=17,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        say(
            EDGE,
            -34,
            f"{f['nations_at_la']} nations came; the Soviet Union led the boycott",
            align="left",
            fontSize=13,
            color=ss.SLATE,
        ),
        say(x_hi, 40, "Medals counted", align="right", fontSize=12, color=ss.SLATE),
        text(
            sports.assign(x=x_hi, t=sports.n.astype(int).astype(str)),
            align="right",
            fontSize=12,
            color=ss.SLATE,
        ),
    ]
    layers.append(baseline)
    for side, align, color in ((-1, "right", ss.INK), (1, "left", ss.BLUE)):
        d = bars[bars.side == side]
        big = d[d.sport == "All sports"]
        layers.append(text(big, x="lx", align=align, fontSize=26, fontWeight="bold", color=color))
        d = d[d.sport != "All sports"]
        layers.append(
            text(d[d.bigger], x="lx", align=align, fontSize=13, fontWeight="bold", color=color)
        )
        layers.append(text(d[~d.bigger], x="lx", align=align, fontSize=13, color=ss.SLATE))

    y76, y88 = f["by_benchmark_year_pct"][1976], f["by_benchmark_year_pct"][1988]
    chart = alt.layer(*layers).properties(width=x_hi - x_lo, height=bottom - top)
    chart = ss.finish(
        chart,
        title=[
            "The smaller Olympic boycott hurt more: nations missing in 1984",
            f"normally won {f['la_pct']}% of medals, those missing in 1980, {f['moscow_pct']}%",
        ],
        subtitle=[
            "Share of medals at the 1976 and 1988 Summer Games, just before and after the boycotts, "
            "won by nations that sent no athletes in 1980 or in 1984.",
            "The boycott that cost each sport more is in solid colour. "
            "Sorted by the gap between the two.",
        ],
        note=[
            f"The order holds at either Games: {y76['la']:.0f}% against {y76['moscow']:.0f}% of "
            f"1976 medals, {y88['la']:.0f}% against {y88['moscow']:.0f}% of 1988 medals. "
            "A team medal counts once.",
            "Absent means no athletes entered, whatever the reason. China, absent in 1980, did not "
            "compete in 1976. Cuba skipped 1988 and most African nations skipped 1976, so their "
            "strength is understated.",
            "West and East Germany are counted separately. Only sports held at all four Games, "
            "1976-1988, are included, so tennis, table tennis and synchronized swimming are left out.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
