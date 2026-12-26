"""Where Britain's extra Summer golds came from: a waterfall from 1980-1996 to 2000-2016."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
SEATED = ["Cycling", "Rowing", "Sailing", "Canoeing", "Equestrianism"]
NAMES = {"Equestrianism": "Equestrian"}


def golds():
    """One row per gold: sport, event, nation, Summer 1980-2024. Teammates collapse to one."""
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.year >= 1980) & (o.medal == "Gold")]
    return o.drop_duplicates(["year", "sport", "event", "noc"])[["year", "sport", "event", "noc"]]


def by_sport(g, noc):
    g = g[(g.noc == noc) & (g.year <= 2016)]
    era = g.year.ge(2000).map({False: "before", True: "after"})
    t = g.groupby(["sport", era]).size().unstack(fill_value=0)
    return t.assign(change=t.after - t.before)


def main():
    ss.enable()
    g = golds()
    t = by_sport(g, "GBR")
    seated = t[t.index.isin(SEATED)].sort_values("change", ascending=False)
    other = t[~t.index.isin(SEATED)].sort_values("change", ascending=False, kind="stable")
    ones = other[other.change == 1]
    start, end = int(t.before.sum()), int(t.after.sum())
    official = pd.read_parquet(DATA / "medal_table.parquet")
    official = official[(official.noc == "GBR") & (official.season == "Summer")]
    official = official.groupby("year").gold.sum()
    assert official.loc[1980:1996].sum() == start and official.loc[2000:2016].sum() == end
    late = g[g.year.between(2000, 2016)]
    early = g[g.year <= 1996]
    china = by_sport(g, "CHN")
    f = {
        "golds_1980_1996": start,
        "golds_2000_2016": end,
        "rise": end - start,
        "rise_seated": int(seated.change.sum()),
        "rise_seated_pct": round(100 * seated.change.sum() / (end - start)),
        "rise_other": int(other.change.sum()),
        "seated_golds_1980_1996": int(seated.before.sum()),
        "seated_golds_2000_2016": int(seated.after.sum()),
        "seated_pct_of_british_golds_2000_2016": round(100 * seated.after.sum() / end),
        "seated_golds_available_2000_2016": int(late.sport.isin(SEATED).sum()),
        "all_golds_available_2000_2016": len(late),
        "seated_pct_of_all_golds_1980_1996": round(100 * early.sport.isin(SEATED).mean()),
        "seated_pct_of_all_golds_2000_2016": round(100 * late.sport.isin(SEATED).mean()),
        "china_rise": int(china.change.sum()),
        "china_rise_seated": int(china[china.index.isin(SEATED)].change.sum()),
        "golds_2020_official": int(official[2020]),
        "golds_2020_in_athlete_table": int(((g.noc == "GBR") & (g.year == 2020)).sum()),
        "by_sport": t.astype(int).to_dict("index"),
        "one_extra_gold_each": sorted(ones.index),
        "no_change": sorted(t[t.change == 0].index),
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")
    print(json.dumps(f))

    steps = [
        (NAMES.get(s, s), r.change, f"{r.before} to {r.after}", kind)
        for part, kind in ((seated, "seated"), (other[other.change > 1], "other"))
        for s, r in part.iterrows()
    ]
    steps.append((f"{len(ones)} more", len(ones), "+1 each", "other"))
    rows, level = [("1980-1996", 0, start, f"{start}", "five Games", "total")], start
    for name, change, sub, kind in steps:
        rows.append((name, level, level + change, f"+{change}", sub, kind))
        level += change
    assert level == end
    rows.append(("2000-2016", 0, end, f"{end}", "five Games", "total"))
    d = pd.DataFrame(rows, columns=["name", "lo", "hi", "label", "sub", "kind"])
    d["i"] = d.index.astype(float)
    d["x1"], d["x2"] = d.i - 0.38, d.i + 0.38
    links = pd.DataFrame({"x1": d.x2[:-1], "x2": d.x1[1:].to_numpy(), "y": d.hi[:-1]})

    sx = alt.Scale(domain=[-0.5, len(d) - 0.5], nice=False)
    sy = alt.Scale(domain=[0, 106], nice=False)
    axis = alt.Axis(values=[0, 20, 40, 60, 80, 100], title="Gold medals")

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=None)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=axis)

    def text(df, x, y, t, **mark):
        mark = {"baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex(x), y=ey(y), text=f"{t}:N")

    def say(x, y, t, **mark):
        return text(pd.DataFrame([{"x": x, "y": y, "t": t}]), "x", "y", "t", align="left", **mark)

    fill = alt.Scale(domain=["total", "seated", "other"], range=[ss.INK, ss.BLUE, ss.SLATE])
    last = len(seated)
    panel = pd.DataFrame([{"x1": 0.5, "x2": last + 0.5, "y1": 0, "y2": 106}])
    layers = [
        alt.Chart(panel)
        .mark_rect(color=ss.BLUE, opacity=0.07)
        .encode(x=ex("x1"), x2="x2", y=ey("y1"), y2="y2"),
        alt.Chart(links)
        .mark_rule(color=ss.SLATE, strokeWidth=1)
        .encode(x=ex("x1"), x2="x2", y=ey("y")),
        alt.Chart(d)
        .mark_rect()
        .encode(
            x=ex("x1"),
            x2="x2",
            y=ey("lo"),
            y2="hi",
            color=alt.Color("kind:N", scale=fill, legend=None),
        ),
    ]
    for kind, color, size in (
        ("total", ss.INK, 24),
        ("seated", ss.BLUE, 16),
        ("other", ss.SLATE, 15),
    ):
        layers.append(
            text(
                d[d.kind == kind],
                "i",
                "hi",
                "label",
                dy=-13,
                fontSize=size,
                fontWeight="bold",
                color=color,
            )
        )
    base = d.assign(zero=0)
    layers += [
        text(base, "i", "zero", "name", dy=18, fontSize=13, fontWeight="bold", clip=False),
        text(base, "i", "zero", "sub", dy=37, fontSize=12, color=ss.SLATE, clip=False),
        say(
            0.65,
            95.5,
            f"Sitting down: +{f['rise_seated']}",
            fontSize=22,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        say(
            0.65,
            90,
            f"{f['rise_seated_pct']}% of the rise, from five sports that\n"
            f"award only {f['seated_pct_of_all_golds_2000_2016']}% of all Summer golds",
            fontSize=14,
            color=ss.INK,
        ),
        say(
            last + 0.62,
            54,
            f"All other sports: +{f['rise_other']}",
            fontSize=18,
            fontWeight="bold",
            color=ss.SLATE,
        ),
        say(
            last + 0.62,
            49.5,
            f"These sports award the other {100 - f['seated_pct_of_all_golds_2000_2016']}% of golds",
            fontSize=14,
            color=ss.SLATE,
        ),
    ]
    chart = alt.layer(*layers).properties(width=1240, height=600)
    chart = ss.finish(
        chart,
        title=[
            f"Britain's Summer Olympic golds jumped from {start} to {end},",
            f"and {f['rise_seated_pct']}% of the rise came in sports done sitting down",
        ],
        subtitle=[
            "Gold medals won by Great Britain at the five Summer Games of 1980-1996 and the five of 2000-2016.",
            "Each step is one sport's extra golds. Under each name: its golds in the first period and in the second.",
        ],
        note=[
            "",
            "Sitting down is our label for the main position: sprint cyclists also stand, sailors also lean out, "
            "and one of the five canoeing golds came in a kneeling boat.",
            f"{len(ones)} more: {', '.join(s.lower() for s in sorted(ones.index))}. "
            f"No change: {' and '.join(s.lower() for s in f['no_change'])}. One gold per event, however many teammates. "
            "Boycotts thinned the field in 1980 and 1984.",
            f"Stops at 2016 because later team golds are missing from the athlete records: they hold "
            f"{f['golds_2020_in_athlete_table']} of Britain's {f['golds_2020_official']} golds from Tokyo 2020.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
