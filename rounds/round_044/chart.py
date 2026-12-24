"""Bump chart: Summer medal-table ranks 1952-2016 with US women and US men as separate teams."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, STEP_Y, TOP = 1200, 47, 14  # plot width, pixels per rank, ranks shown
CITY = {1956: "Melbourne", 1984: "Los Angeles", 2016: "Rio"}
COLS = ["gold", "silver", "bronze"]
HERO = {"US women": ss.PINE, "US men": ss.BLUE}


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def event_medals() -> pd.DataFrame:
    """One row per event, nation and medal colour, with the number of medals that counts for."""
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & d.year.between(1952, 2016) & d.medal.notna()]
    g = d.groupby(["year", "event", "noc", "medal"]).id.nunique().rename("n").reset_index()
    # An event is a team event if a typical medal went to several athletes of one nation. The lower
    # median keeps an individual event individual when two athletes of one nation tied for a medal.
    g["typical"] = g.groupby(["year", "event"]).n.transform(
        lambda n: n.sort_values().iloc[(len(n) - 1) // 2]
    )
    g["medals"] = np.where(g.typical > 1, 1, g.n).astype(int)
    women, men = g.event.str.contains("Women's"), g.event.str.contains("Men's")
    g["side"] = np.select([women, men], ["US women", "US men"], "mixed")
    return g


def main() -> None:
    ss.enable()
    g = event_medals()
    us = g[g.noc == "USA"]
    split = us[us.side != "mixed"].pivot_table(
        index=["year", "side"], columns="medal", values="medals", aggfunc="sum", fill_value=0
    )
    split = split.rename(columns=str.lower)[COLS].reset_index().rename(columns={"side": "team"})

    m = pd.read_parquet("data/medal_table.parquet")
    m = m[(m.season == "Summer") & m.year.between(1952, 2016)]
    official = m[m.noc == "USA"].groupby("year")[COLS].sum()
    nations = m[m.noc != "USA"].groupby(["year", "noc"])[COLS].sum().reset_index()
    nations = nations.rename(columns={"noc": "team"})

    t = pd.concat([nations, split], ignore_index=True)
    t = t.sort_values(["year", *COLS, "team"], ascending=[True, False, False, False, True])
    t["rank"] = t.groupby("year").cumcount() + 1
    hero = t[t.team.isin(HERO)].copy()
    top = t[t["rank"] <= TOP]
    ties = top[top.duplicated(["year", *COLS], keep=False)]
    assert set(ties.team) <= {"FIN", "NZL"} and set(ties.year) <= {1964}  # disclosed in the note
    assert hero["rank"].max() <= TOP

    names = pd.read_csv("data/reference/noc.csv", dtype=str).set_index("noc").name
    years = sorted(t.year.unique())
    slot = {y: i for i, y in enumerate(years)}
    ed = pd.read_parquet("data/editions.parquet")
    ed = ed[(ed.season == "Summer") & ed.year.isin(years)].drop_duplicates("year", keep="first")
    city = {**dict(zip(ed.year, ed.city_english, strict=True)), **CITY}

    # Share of women's and men's gold medals won by the United States, unrounded: labels format
    # the raw value, so no percentage is rounded twice
    golds = g[(g.medal == "Gold") & (g.side != "mixed")]
    every = golds.groupby(["year", "side"]).medals.sum()
    share = golds[golds.noc == "USA"].groupby(["year", "side"]).medals.sum() / every * 100

    # Official US medals minus the split (with mixed events), colour by colour
    ours = us.pivot_table(index="year", columns="medal", values="medals", aggfunc="sum")
    ours = ours.rename(columns=str.lower)[COLS]
    gap = (official - ours).dropna().astype(int)
    assert len(gap) == 16
    off = {int(y): dict(row) for y, row in gap.iterrows() if row.any()}
    # The note states exactly these differences
    assert off == {
        2008: {"gold": 0, "silver": 0, "bronze": 2},
        2012: {"gold": 2, "silver": -2, "bronze": 2},
    }

    def ranks_2012_if(women, men):
        """Both US ranks in 2012 if this many of each team's silvers became golds."""
        f = t[t.year == 2012].set_index("team")[COLS].astype(int)
        for team, extra in (("US women", women), ("US men", men)):
            f.loc[team, "gold"] += extra
            f.loc[team, "silver"] -= extra
        order = f.sort_values(COLS, ascending=False).index.tolist()
        return {team: order.index(team) + 1 for team in HERO}

    if_2012 = {
        f"{w} to women, {n} to men": ranks_2012_if(w, n) for w, n in ((0, 2), (1, 1), (2, 0))
    }
    women_2012_if = if_2012["1 to women, 1 to men"]["US women"]

    x_scale = alt.Scale(domain=[-0.5, len(years) - 0.5], nice=False)
    y_scale = alt.Scale(domain=[0.4, TOP + 0.6], reverse=True, nice=False)
    ex = alt.X("x:Q", scale=x_scale, axis=None)
    ey = alt.Y("rank:Q", scale=y_scale, axis=None)

    def text(rows, color=ss.INK, size=12, weight="normal", align="center", scale=y_scale, **kw):
        frame = pd.DataFrame(rows, columns=["x", "rank", "label"])
        return (
            alt.Chart(frame)
            .mark_text(color=color, fontSize=size, fontWeight=weight, align=align, clip=False, **kw)
            .encode(x=ex, y=alt.Y("rank:Q", scale=scale, axis=None), text="label:N")
        )

    # One segment per team and pair of consecutive Games with both ranks on the page
    p = top.assign(x=top.year.map(slot))
    q = p.merge(p.assign(x=p.x - 1), on=["team", "x"], suffixes=("", "_next"))
    q = q[~q.team.isin(HERO)].assign(x2=lambda f: f.x + 1)
    others = p[~p.team.isin(HERO)]
    hero["x"] = hero.year.map(slot)
    solid = [
        alt.Chart(f).mark_line(color=color, strokeWidth=8).encode(x=ex, y=ey)
        for team, color in reversed(HERO.items())
        for f in (
            hero[(hero.team == team) & (hero.year < 1980)],
            hero[(hero.team == team) & (hero.year > 1980)],
        )
    ]
    # All lines, including the dotted 1980 gaps, go under the badges, so no code is struck through
    layers = [
        alt.Chart(q)
        .mark_rule(color=ss.SLATE, opacity=0.28, strokeWidth=2)
        .encode(x=ex, x2="x2:Q", y=ey, y2="rank_next:Q"),
        *(
            alt.Chart(hero[(hero.team == team) & hero.year.isin([1976, 1984])])
            .mark_line(color=color, strokeWidth=3, strokeDash=[3, 5])
            .encode(x=ex, y=ey)
            for team, color in HERO.items()
        ),
        *solid,
        alt.Chart(others).mark_circle(color=ss.MIST, size=900, opacity=1).encode(x=ex, y=ey),
        alt.Chart(others)
        .mark_text(color=ss.SLATE, fontSize=11, baseline="middle")
        .encode(x=ex, y=ey, text="team:N"),
    ]
    for team, color in HERO.items():
        f = hero[hero.team == team]
        layers += [
            alt.Chart(f).mark_circle(color=color, size=1250, opacity=1).encode(x=ex, y=ey),
            text(
                [(r.x, r.rank, ordinal(r.rank)) for r in f.itertuples()],
                ss.WHITE, 13, "bold", baseline="middle",
            ),
        ]  # fmt: skip

    # Names and gold counts at the right-hand end
    last = p[p.year == 2016]
    edge = len(years) - 1 + 0.36
    for r in last.itertuples():
        star = r.team in HERO
        label = f"{r.team if star else names[r.team]}, {r.gold} golds"
        style = (HERO[r.team], 16, "bold") if star else (ss.SLATE, 13, "normal")
        layers.append(text([(edge, r.rank, label)], *style, align="left", baseline="middle"))
    layers.append(
        text(
            [(-0.62, k, ordinal(k)) for k in range(1, TOP + 1)],
            ss.SLATE, 12, align="right", baseline="middle",
        )
    )  # fmt: skip
    plot = alt.layer(*layers).properties(width=W, height=STEP_Y * TOP)

    flat = alt.Scale(domain=[0, 1], reverse=True)

    def strip(rows_by_style, height):
        parts = [text(rows, *style, scale=flat, **kw) for rows, style, kw in rows_by_style]
        return alt.layer(*parts).properties(width=W, height=height)

    first_above = next(
        y
        for y in years
        if y != 1980
        and hero[(hero.year == y) & (hero.team == "US women")]["rank"].item()
        < hero[(hero.year == y) & (hero.team == "US men")]["rank"].item()
    )
    heads = strip(
        [
            ([(slot[1980], 0.3, "US-led"), (slot[1980], 0.75, "boycott")], (ss.SLATE, 12), {}),
            ([(slot[1984], 0.3, "Soviet-led"), (slot[1984], 0.75, "boycott")], (ss.SLATE, 12), {}),
            (
                [(slot[first_above], 0.3, "US women pass US"), (slot[first_above], 0.75, "men for the first time")],
                (ss.PINE, 13, "bold"), {},
            ),
        ],
        38,
    )  # fmt: skip

    def shares(team):
        return [
            (slot[y], 0, "–" if y == 1980 else f"{share.get((y, team), 0):.0f}%") for y in years
        ]

    def at(rows, v):
        return [(x, v, s) for x, _, s in rows]

    def pct(year, team):
        return f"{share[year, team]:.0f}%"

    why = (
        f"Why, 1976 to 2016: US women's share of women's golds rose from {pct(1976, 'US women')} to "
        f"{pct(2016, 'US women')} as those golds grew from {every[1976, 'US women']} to "
        f"{every[2016, 'US women']}; US men's share fell from {pct(1976, 'US men')} to "
        f"{pct(2016, 'US men')}"
    )
    feet = strip(
        [
            ([(slot[y], 0.06, str(y)) for y in years], (ss.INK, 13, "bold"), {}),
            ([(slot[y], 0.2, city[y]) for y in years], (ss.SLATE, 11), {}),
            ([(-0.5, 0.48, why)],
             (ss.INK, 14, "bold", "left"), {}),
            (at(shares("US women"), 0.7), (ss.PINE, 14, "bold"), {}),
            (at(shares("US men"), 0.9), (ss.BLUE, 14, "bold"), {}),
            ([(edge, 0.7, "of women's golds")], (ss.PINE, 14, "bold", "left"), {}),
            ([(edge, 0.9, "of men's golds")], (ss.BLUE, 14, "bold", "left"), {}),
        ],
        140,
    )  # fmt: skip
    chart = alt.vconcat(heads, plot, feet, spacing=6)

    def rank_of(year, team):
        return int(hero[(hero.year == year) & (hero.team == team)]["rank"].item())

    w16, m16, w76 = rank_of(2016, "US women"), rank_of(2016, "US men"), rank_of(1976, "US women")
    mixed = us[us.side == "mixed"]
    chart = ss.finish(
        chart,
        title=[
            f"As a country of their own, US women would have finished {ordinal(w16)} at Rio 2016,",
            f"ahead of China and the US men, up from a low of {ordinal(w76)} in 1976",
        ],
        subtitle=[
            "Rank in the Summer Olympic medal table, 1952-2016, if American women and American men had been two separate teams.",
            f"Ranked by golds, then silvers, then bronzes. Top {TOP} shown; grey circles carry each nation's Olympic code.",
        ],
        note=[
            f"Every other nation keeps all its medals, women's, men's and mixed. The {int(mixed.medals.sum())} US medals from mixed or open events "
            "are given to neither American team.",
            "Medals are counted once per event. The US split comes from athlete records and matches the official table "
            "except in 2008 (two bronzes short)",
            "and 2012 (two golds and two bronzes short, two silvers over). "
            f"With one of those two golds the US women's 3rd place in 2012 would be {ordinal(women_2012_if)}. "
            "Finland and New Zealand tied for 13th in 1964.",
            "Codes are not merged: URS Soviet Union, EUN 1992 Unified Team, RUS Russia; GDR East Germany, FRG West Germany. "
            "Stops at 2016: later athlete records lack many team medals.",
        ],
    )
    ss.save(chart, HERE)

    us_golds = hero[hero.team == "US women"].set_index("year").gold
    wide = share.unstack("side").dropna()
    facts = {
        "games_compared": len(wide),
        "games_women_share_above_men_share": int((wide["US women"] > wide["US men"]).sum()),
        "us_women_rank_2016": w16,
        "us_men_rank_2016": m16,
        "us_women_rank_1976": w76,
        "first_games_women_above_men": int(first_above),
        "mixed_us_medals_left_out": int(mixed.medals.sum()),
        "official_minus_split_by_games": {
            str(y): {c: int(v) for c, v in row.items()} for y, row in gap.iterrows()
        },
        "us_ranks_2012_if_two_silvers_became_golds": if_2012,
        "us_women_gold_factor_1976_2016": {
            "golds": round(us_golds[2016] / us_golds[1976], 1),
            "share": round(us_golds[2016] / every[2016, "US women"] / (us_golds[1976] / every[1976, "US women"]), 1),
            "golds_available": round(every[2016, "US women"] / every[1976, "US women"], 1),
        },
        "us_teams": {
            f"{r.year} {r.team}": {
                "rank": int(r.rank), "gold": int(r.gold), "silver": int(r.silver),
                "bronze": int(r.bronze), "share_of_golds_pct": round(float(share.get((r.year, r.team), 0)), 1),
                "golds_available": int(every[r.year, r.team]),
            }
            for r in hero.itertuples()
        },
        "table_2016": {r.team: [int(r.gold), int(r.silver), int(r.bronze)] for r in last.itertuples()},
    }  # fmt: skip
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
