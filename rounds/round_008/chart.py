"""Which nations win gold more often than chance? Gold share against medals won, with a funnel."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
START, FLOOR, Z = 1952, 10, 1.96
EARLY_END = 2016  # last Games in the athlete rows
COMBAT = ["Boxing", "Judo", "Wrestling", "Taekwondo"]  # events that usually award two bronzes


def test_golds(t):
    """Gold share per nation, and its distance from the pooled share in standard errors."""
    p = t.gold.sum() / t.total.sum()
    t = t[t.total >= FLOOR].copy()
    t["share"] = 100 * t.gold / t.total
    t["expected"] = p * t.total
    t["z"] = (t.gold - t.expected) / np.sqrt(t.total * p * (1 - p))
    t["side"] = np.select([t.z > Z, t.z < -Z], ["above", "below"], "within")
    return p, t


def combat_check():
    """The same test from athlete rows, 1952-2016, with and without the two-bronze combat sports."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year.between(START, EARLY_END) & o.medal.notna()]
    o_all = o.drop_duplicates(["games", "event", "noc", "medal"])
    tests = []
    for m in (o_all, o_all[~o_all.sport.isin(COMBAT)]):
        t = m.groupby("noc").medal.agg(gold=lambda s: (s == "Gold").sum(), total="size")
        tests.append(test_golds(t.reset_index())[1].set_index("noc"))
    is_combat = o_all.sport.isin(COMBAT).groupby(o_all.noc)
    share = (100 * is_combat.mean()[["AZE", "MGL"]]).round(1).to_dict()
    return *tests, share, int(is_combat.sum()["NOR"])


def above(t):
    return t[t.z > Z].sort_values("z", ascending=False).index.tolist()


def join_names(items):
    items = list(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def main():
    ss.enable()
    m = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    m = m[(m.year >= START) & (m.noc != "MIX")]
    names = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype=str).set_index("noc").name
    p, t = test_golds(m.groupby("noc", as_index=False)[["gold", "total"]].sum())
    t["name"] = t.noc.map(names)
    # Two separate checks: a shorter window with every sport, then combat sports within that window.
    early = m[m.year <= EARLY_END].groupby("noc", as_index=False)[["gold", "total"]].sum()
    early = test_golds(early)[1].set_index("noc")
    rows_all, t2, combat_share, nor_combat = combat_check()
    added = [c for c in above(t2) if c not in above(rows_all)]
    strict = 3.45  # two-sided 5% shared across about 90 nations (Bonferroni)
    count = t.side.value_counts()
    by = t.set_index("noc")
    facts = {
        "nations": len(t),
        "above": int(count["above"]),
        "within": int(count["within"]),
        "below": int(count["below"]),
        "pooled_gold_pct": round(100 * p, 1),
        "above_list": t[t.side == "above"].sort_values("z", ascending=False).noc.tolist(),
        "below_list": t[t.side == "below"].sort_values("z").noc.tolist(),
        "above_strict": t[t.z > strict].noc.tolist(),
        "chance_expected_above": round(0.025 * len(t), 1),
        "all_sports_to_2016": {
            "nations": len(early),
            "above": above(early),
            "norway_gold": int(early.gold["NOR"]),
            "norway_total": int(early.total["NOR"]),
            "norway_z": round(float(early.z["NOR"]), 2),
        },
        "athlete_rows_above": above(rows_all),
        "athlete_rows_below_count": int((rows_all.z < -Z).sum()),
        "athlete_rows_nations": len(rows_all),
        "athlete_rows_norway_z": round(float(rows_all.z["NOR"]), 2),
        "norway_combat_medals_1952_2016": nor_combat,
        "no_combat_above": above(t2),
        "no_combat_above_names": join_names(names[above(t2)]),
        "no_combat_added": added,
        "no_combat_below_count": int((t2.z < -Z).sum()),
        "no_combat_nations": len(t2),
        "no_combat_norway_z": round(float(t2.z["NOR"]), 2),
        "combat_pct_of_medals_1952_2016": combat_share,
        "nation": {
            k: {
                "gold": int(r.gold),
                "total": int(r.total),
                "share": round(float(r.share), 1),
                "extra_golds": round(float(r.gold - r.expected)),
                "z": round(float(r.z), 2),
            }
            for k, r in by.iterrows()
        },
    }
    # The footer names these results, so stop if the data no longer supports the wording.
    stay = [c for c in facts["above_list"] if c != "NOR"]
    assert set(above(early)) == set(above(rows_all)) == set(stay) and len(stay) == 4
    assert set(above(t2)) == {*stay, *added} and len(added) == 1
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in facts.items() if k != "nation"}))

    sx = alt.Scale(type="sqrt", domain=[0, 2500], nice=False)
    sy = alt.Scale(domain=[0, 62], nice=False)
    ax = alt.Axis(
        values=[0, 10, 50, 100, 200, 500, 1000, 1500, 2000, 2500],
        labelExpr="format(datum.value, ',d')",
        grid=False,
        title="Medals won, 1952-2026 (square-root scale, so small nations are not squeezed together)",
        titleAnchor="start",
    )
    ay = alt.Axis(
        values=[0, 10, 20, 30, 40, 50, 60],
        labelExpr="datum.value + '%'",
        title=None,
    )

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=ax)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=ay)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    n = np.linspace(np.sqrt(FLOOR), 50, 200) ** 2
    half = Z * np.sqrt(p * (1 - p) / n)
    funnel = pd.DataFrame(
        {"n": n, "lo": 100 * np.clip(p - half, 0, 1), "hi": 100 * (p + half), "mid": 100 * p}
    )
    f = alt.Chart(funnel).encode(x=ex("n"))
    edge = {"color": ss.SLATE, "strokeWidth": 1.2, "strokeDash": [5, 4]}

    def dots(side, **mark):
        return (
            alt.Chart(t[t.side == side])
            .mark_point(filled=True, stroke=ss.WHITE, strokeWidth=1, **{"opacity": 1, **mark})
            .encode(x=ex("total"), y=ey("share"))
        )

    def tag(codes, dx=0, dy=0, share=True, **mark):
        rows = [
            (
                by.total[c],
                by.share[c],
                f"{by.name[c]} {by.share[c]:.0f}%" if share else by.name[c],
            )
            for c in codes
        ]
        return text(rows, dx=dx, dy=dy, **mark)

    hi = {"fontSize": 15, "fontWeight": "bold", "color": ss.BLUE}
    lo = {"fontSize": 13, "color": ss.PINE}
    mid = {"fontSize": 12, "color": ss.SLATE}
    body = {"fontSize": 14, "color": ss.SLATE, "lineHeight": 19, "baseline": "top"}
    inside = (
        f"{facts['within']} of {len(t)} nations fall in the shaded area. Their gold\n"
        "share is no further from average than luck alone allows."
    )
    above_note = (
        f"The United States has {facts['nation']['USA']['extra_golds']} more golds than\n"
        "an average nation with as many medals."
    )
    below = (
        f"{facts['below']} nations, {facts['nation']['CAN']['total']}-medal Canada among them. Some, such as\n"
        "Mongolia and Azerbaijan, win much of their total in\n"
        "combat sports, which usually award two bronzes."
    )
    chart = alt.layer(
        f.mark_area(color=ss.MIST, opacity=0.6).encode(y=ey("lo"), y2="hi"),
        f.mark_line(**edge).encode(y=ey("lo")),
        f.mark_line(**edge).encode(y=ey("hi")),
        f.mark_line(color=ss.SLATE, strokeWidth=1.5).encode(y=ey("mid")),
        dots("within", color=ss.SLATE, size=60, opacity=0.55),
        dots("below", color=ss.PINE, size=95),
        dots("above", color=ss.BLUE, size=230),
        tag(["USA", "URS"], dy=-20, align="center", **hi),
        tag(["CHN"], dy=-20, align="center", **hi),
        tag(["NOR"], dx=-14, dy=-4, align="right", **hi),
        tag(["GDR"], dx=14, dy=-6, **hi),
        tag(["CAN"], dy=15, align="center", **lo),
        tag(["FRA"], dx=2, dy=15, **lo),
        tag(["POL"], dy=16, align="center", **lo),
        tag(["MEX"], dx=9, dy=-3, **lo),
        tag(["AZE"], dx=3, dy=16, **lo),
        tag(["MGL"], dx=9, **lo),
        text([(12.5, 1.9, f"{join_names(t[t.gold == 0].name)}: no gold")], **lo),
        tag(["GER", "JPN"], dy=-12, align="center", share=False, **mid),
        text(
            [(1330, 100 * p + 1.05, f"All nations together: {100 * p:.0f}% of medals are gold")],
            **mid,
        ),
        alt.Chart(pd.DataFrame({"x": [180], "y": [43.6], "y2": [36.6]}))
        .mark_rule(color=ss.INK, strokeWidth=1.2)
        .encode(x=ex("x"), y=ey("y"), y2="y2"),
        text([(180, 48.4, "Inside the funnel, luck is enough")], fontSize=16, fontWeight="bold"),
        text([(180, 47.1, inside)], **body),
        text(
            [(1240, 48.4, "Above it: five sporting powers")],
            fontSize=16,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        text([(1240, 47.1, above_note)], **body),
        text(
            [(620, 18.3, "Below it: strong on silver and bronze")],
            fontSize=16,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text([(620, 17.0, below)], **body),
    )
    chart = chart.properties(width=1180, height=620)
    chart = ss.finish(
        chart,
        title=(
            f"Only {facts['above']} of {len(t)} nations turn Olympic medals into gold "
            "more often than chance predicts"
        ),
        subtitle=[
            f"Share of each nation's medals that were gold, Summer and Winter Games {START}-2026. "
            f"One dot is one nation with at least {FLOOR} medals.",
            "The shaded funnel is where 95 in 100 nations would land if every medal had the same "
            "chance of being gold. It narrows as medals add up.",
        ],
        note=[
            f"With {len(t)} nations, about {facts['chance_expected_above']:.0f} would land above the funnel by luck "
            "alone. The United States, the Soviet Union and China also pass a stricter test that allows for this.",
            f"Norway is above only when the Games since 2018 are counted. In {START}-{EARLY_END}, with every sport included, "
            "it is inside the funnel and the other four are above.",
            f"A separate check for {START}-{EARLY_END} leaves out combat sports: the same four stay above and {names[added[0]]} joins them.",
            "One medal per event, IOC convention. Nations are kept as they competed, so East, West and unified "
            "Germany, and the Soviet Union and Russia, are separate. Mixed-nation teams are left out.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
