"""Comet chart: medal odds of men (tail) and women (head) in each Olympic sport, 1960-1988."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST = 1960, 1988
W, SIDE, H = 960, 330, 690
COMBAT = ["Boxing", "Judo", "Weightlifting", "Wrestling"]
XMAX, YMAX = 7500, 25


def events(o, first, last):
    """One row per men's or women's individual event per Games: entrants, medals, nations."""
    s = o[(o.season == "Summer") & (o.sport != "Art Competitions") & o.year.between(first, last)]
    # Open events are named "Mixed"; drop them all, including those only men entered
    s = s[~s.event.str.contains("Mixed")]
    ev = (
        s.drop_duplicates()
        .groupby(["year", "sport", "event"])
        .agg(
            n=("id", "nunique"),
            medals=("medal", "count"),
            sex=("sex", "first"),
            nations=("noc", "nunique"),
        )
        .reset_index()
    )
    # Pairs and teams hand out at least six medals; ties in individual events never pass five
    return ev[ev.medals <= 5]


def odds(ev, by):
    q = ev.groupby(by)[["n", "medals"]].sum()
    return q.assign(rate=100 * q.medals / q.n)


def compute():
    o = pd.read_parquet("data/olympics.parquet")
    ev = events(o, FIRST, LAST)
    q = odds(ev, ["sport", "sex"]).unstack()
    both = q.dropna()
    shared = ev[ev.sport.isin(both.index)]
    men_only = q[q[("n", "F")].isna()]
    women_only = q[q[("n", "M")].isna()]
    combat = ev[ev.sport.isin(COMBAT)]
    small = ev[ev.sport.isin(set(men_only.index) - set(COMBAT))]
    every, pool = odds(ev, "sex"), odds(shared, "sex")

    # Only Games at which both sexes had an individual event in the sport
    sexes = shared.groupby(["year", "sport"]).sex.transform("nunique")
    like = odds(shared[sexes == 2], ["sport", "sex"]).rate.unstack()

    # Per athlete per Games: any individual medal
    s = o[(o.season == "Summer") & o.year.between(FIRST, LAST)].drop_duplicates()
    s = s.merge(ev[["year", "event"]], on=["year", "event"])
    ath = 100 * s.groupby(["sex", "year", "id"]).medal.count().gt(0).groupby("sex").mean()

    late_ev = events(o, 1992, 2016)
    late, lq = odds(late_ev, "sex"), odds(late_ev, ["sport", "sex"]).rate.unstack().dropna()
    women = o[(o.sex == "F") & o.sport.isin(COMBAT)].groupby("sport").year.min()
    size = shared.groupby("sex")[["n", "nations"]].mean()
    rows = [
        dict(
            sport=k,
            men_entries=int(r[("n", "M")]),
            women_entries=int(r[("n", "F")]),
            men_odds=round(r[("rate", "M")], 2),
            women_odds=round(r[("rate", "F")], 2),
        )
        for k, r in both.iterrows()
    ]
    c = combat[["n", "medals"]].sum()
    m = small[["n", "medals"]].sum()
    solo = ev[ev.sport.isin(women_only.index)]
    facts = dict(
        shared_sports=len(both),
        all_sports=len(q),
        one_sex_sports=len(men_only) + len(women_only),
        shared_sports_women_higher=int((both[("rate", "F")] > both[("rate", "M")]).sum()),
        same_games_only_women_higher=int((like.F > like.M).sum()),
        shared_odds_women=round(pool.rate.F, 1),
        shared_odds_men=round(pool.rate.M, 1),
        all_odds_women=round(every.rate.F, 1),
        all_odds_men=round(every.rate.M, 1),
        entries_women=int(every.n.F),
        entries_men=int(every.n.M),
        medals_women=int(every.medals.F),
        medals_men=int(every.medals.M),
        combat_entries=int(c.n),
        combat_medals=int(c.medals),
        combat_odds=round(100 * c.medals / c.n, 1),
        men_odds_without_combat=round(100 * (every.medals.M - c.medals) / (every.n.M - c.n), 1),
        combat_share_of_men_entries_pct=round(100 * c.n / every.n.M),
        combat_share_of_men_medals_pct=round(100 * c.medals / every.medals.M),
        combat_first_women_year={k: int(v) for k, v in women.items()},
        combat_first_women_earliest=int(women.min()),
        other_men_only_entries=int(m.n),
        other_men_only_medals=int(m.medals),
        other_men_only_sports={
            k: dict(entries=int(g.n.sum()), games=sorted(int(y) for y in g.year.unique()))
            for k, g in small.groupby("sport")
        },
        women_only_sports=list(women_only.index),
        women_only_entries=int(solo.n.sum()),
        women_only_medals=int(solo.medals.sum()),
        entrants_per_event_women=round(size.n.F),
        entrants_per_event_men=round(size.n.M),
        nations_per_event_women=round(size.nations.F),
        nations_per_event_men=round(size.nations.M),
        gymnastics_share_of_women_entries_pct=round(
            100 * both.loc["Gymnastics", ("n", "F")] / every.n.F
        ),
        athlete_level_women=round(ath.F, 1),
        athlete_level_men=round(ath.M, 1),
        later_1992_2016_women=round(late.rate.F, 1),
        later_1992_2016_men=round(late.rate.M, 1),
        later_shared_sports=len(lq),
        later_women_higher=int((lq.round(6).F > lq.round(6).M).sum()),
        sports=rows,
        men_only=[
            dict(
                sport=k,
                entries=int(men_only.loc[k, ("n", "M")]),
                odds=round(men_only.loc[k, ("rate", "M")], 2),
            )
            for k in COMBAT
        ],
    )
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    return facts


def comet(name, x0, y0, x1, y1, root=False):
    """Points along a straight on-screen line from tail (0) to head (1)."""
    t = np.linspace(0, 1, 40)
    x = (np.sqrt(x0) + t * (np.sqrt(x1) - np.sqrt(x0))) ** 2 if root else x0 + t * (x1 - x0)
    return pd.DataFrame(dict(name=name, t=t, x=x, y=y0 + t * (y1 - y0)))


def panel(xscale, xaxis, yaxis):
    x = alt.X("x:Q", scale=xscale, axis=xaxis)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[0, YMAX], nice=False), axis=yaxis)

    def at(d):
        return alt.Chart(pd.DataFrame(d)).encode(x=x, y=y)

    def comets(d, width):
        ends = d[d.t.isin([0, 1])]
        return [
            at(d)
            .mark_trail(color=ss.PINE, opacity=0.35)
            .encode(
                detail="name:N",
                order="t:Q",
                size=alt.Size(
                    "t:Q", scale=alt.Scale(domain=[0, 1], range=[1.5, width]), legend=None
                ),
            ),
            at(ends[ends.t == 0]).mark_circle(color=ss.BLUE, size=60, opacity=1),
            at(ends[ends.t == 1]).mark_circle(color=ss.PINE, size=width**2 * 1.25, opacity=1),
        ]

    def text(rows):
        keys = ["px", "weight", "color", "align"]
        d = pd.DataFrame(rows, columns=["x", "y", "dx", "dy", "t", *keys])
        return [
            at(g)
            .mark_text(fontSize=px, fontWeight=w, color=c, align=a, dx=dx, dy=dy, baseline="middle")
            .encode(text="t:N")
            for (px, w, c, a, dx, dy), g in d.groupby([*keys, "dx", "dy"])
        ]

    return at, comets, text


def main():
    ss.enable()
    f = compute()
    yaxis = alt.Axis(values=[0, 5, 10, 15, 20, 25], title=None)
    xaxis = alt.Axis(
        values=[0, 100, 500, 1000, 2500, 5000, 7500],
        format=",d",
        grid=False,
        title="Entries in individual events, 1960-1988 (square-root scale)",
    )
    at, comets, text = panel(alt.Scale(type="sqrt", domain=[0, XMAX], nice=False), xaxis, yaxis)
    d = pd.concat(
        comet(
            r["sport"], r["men_entries"], r["men_odds"], r["women_entries"], r["women_odds"], True
        )
        for r in f["sports"]
    )
    # Label offsets from the women's end of each comet: dx, dy, align
    place = {
        "Archery": (-13, 17, "right"),
        "Athletics": (0, -20, "center"),
        "Canoeing": (14, -8, "left"),
        "Cycling": (-4, -19, "center"),
        "Diving": (0, -20, "center"),
        "Fencing": (6, 21, "center"),
        "Gymnastics": (-14, 0, "right"),
        "Rowing": (14, -6, "left"),
        "Shooting": (12, -15, "left"),
        "Swimming": (-14, 0, "right"),
        "Table Tennis": (-12, 0, "right"),
        "Tennis": (-12, 0, "right"),
    }
    show = {"Athletics": "Track and field", "Table Tennis": "Table tennis"}
    labels = [
        (r["women_entries"], r["women_odds"], *place[r["sport"]][:2],
         show.get(r["sport"], r["sport"]), 13, "bold", ss.INK, place[r["sport"]][2])
        for r in f["sports"]
    ]  # fmt: skip
    dots = pd.DataFrame(f["men_only"]).rename(columns={"entries": "x", "odds": "y"})
    for r in dots.itertuples():
        dx, dy, align = (0, -17, "center") if r.sport == "Judo" else (11, 0, "left")
        labels.append((r.x, r.y, dx, dy, r.sport, 13, "bold", ss.BLUE, align))
    labels += [
        (1000, 18.9, 0, 0, f"Closed to women until {f['combat_first_women_earliest']} or later", 16, "bold", ss.BLUE, "left"),
        (1000, 18.0, 0, 0, f"These four sports gave men {f['combat_odds']:.0f} medals per 100", 13,
         "normal", ss.SLATE, "left"),
        (1000, 17.3, 0, 0, f"entries, and {f['combat_share_of_men_medals_pct']}% of their individual medals",
         13, "normal", ss.SLATE, "left"),
        (600, 24.2, 0, 0, "How to read a comet", 13, "bold", ss.INK, "left"),
        (600, 23.2, 0, 0, "Men", 13, "bold", ss.BLUE, "left"),
        (1420, 23.2, 0, 0, "Women in the same sport", 13, "bold", ss.PINE, "left"),
    ]  # fmt: skip
    key = comet("key", 810, 23.2, 1330, 23.2, True)
    left = alt.layer(
        *comets(pd.concat([d, key]), 13),
        at(dots).mark_circle(color=ss.BLUE, size=150, opacity=1),
        *text(labels),
    ).properties(
        width=W,
        height=H,
        title=alt.TitleParams("Medals per 100 entries, sport by sport", fontSize=15),
    )

    at, comets, text = panel(
        alt.Scale(domain=[0, 100], nice=False),
        None,
        alt.Axis(values=[0, 5, 10, 15, 20, 25], title=None, labels=False),
    )
    a, b = (f["shared_odds_men"], f["shared_odds_women"]), (f["all_odds_men"], f["all_odds_women"])
    s = pd.concat([comet("shared", 12, a[0], 36, a[1]), comet("all", 64, b[0], 88, b[1])])
    rows = []
    for x0, x1, (m, w), head in ((12, 36, a, "Women ahead"), (64, 88, b, "Women behind")):
        rows += [
            (x0, m, 0, 21, f"{m}", 18, "bold", ss.BLUE, "center"),
            (x1, w, 0, 25 if w < m else -25, f"{w}", 18, "bold", ss.PINE, "center"),
            ((x0 + x1) / 2, 14.2, 0, 0, head, 16, "bold", ss.INK, "center"),
        ]
    for x, lines in (
        (24, (f"The {f['shared_sports']} sports with", "individual events", "for each sex")),
        (
            76,
            (
                f"All {f['all_sports']} sports, {f['one_sex_sports']} with",
                "individual events",
                "for one sex only",
            ),
        ),
    ):
        rows += [
            (x, 13.2 - 0.75 * i, 0, 0, t, 13, "normal", ss.SLATE, "center")
            for i, t in enumerate(lines)
        ]
    right = alt.layer(*comets(s, 20), *text(rows)).properties(
        width=SIDE, height=H, title=alt.TitleParams("Added together", fontSize=15, offset=24)
    )
    other = f["other_men_only_sports"]
    eq, sail = (
        f"{other[k]['games'][0]} only" if len(other[k]["games"]) == 1 else "some Games"
        for k in ("Equestrianism", "Sailing")
    )
    chart = ss.finish(
        alt.hconcat(left, right, spacing=40).resolve_scale(size="independent"),
        title=[
            f"Women had better medal odds than men in all {f['shared_sports']} Olympic sports with",
            "individual events for both, but worse overall",
        ],
        subtitle=[
            f"Medals won per 100 entries in individual events, Summer Games {FIRST}-{LAST}. "
            "One entry is one athlete in one event.",
            f"In those {f['shared_sports']} sports a women's event drew {f['entrants_per_event_women']} entrants from "
            f"{f['nations_per_event_women']} nations on average; a men's event drew "
            f"{f['entrants_per_event_men']} from {f['nations_per_event_men']}.",
        ],
        note=[
            "Only events named men's or women's count. Pairs, teams and open (\"Mixed\") events are left out, even where only men entered. "
            "Most equestrian and sailing events were open, and women competed in both.",
            f"The {f['all_sports']}-sport totals also include men's modern pentathlon, equestrian ({eq}) and sailing ({sail}): "
            f"{f['other_men_only_entries']} entries, {f['other_men_only_medals']} medals. "
            f"They include women's solo synchronized swimming: {f['women_only_entries']} entries, {f['women_only_medals']} medals.",
            f"Counting athletes instead of entries, the overall odds are about level: {f['athlete_level_women']}% of women and "
            f"{f['athlete_level_men']}% of men won an individual medal at a Games.",
            f"The result in all {f['shared_sports']} sports also holds when only Games with events for both sexes are compared. "
            f"By 1992-2016 women were ahead overall, {f['later_1992_2016_women']} to {f['later_1992_2016_men']}.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
