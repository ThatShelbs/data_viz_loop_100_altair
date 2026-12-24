"""Tally chart: Summer hosts' wins in events new to the Olympics, 1988-2016."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
WIDTH, ROW, TOP = 1240, 74, 74
TALLY_X, STEP, GATE, TALL = 190, 14, 84, 34
NEW_X, OLD_X = 900, 1100  # right edge of each count; its percentage sits 70 px further right
X = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)

# One rule for every period: a first-time name counts as established if it directly took over from
# an event dropped at the same Games and only the sex label, class name, distance or crew format
# changed. Keyed by the Games at which the new name appears.
CONTINUED = {
    1952: ["Equestrianism Mixed Dressage, Individual", "Equestrianism Mixed Dressage, Team"],
    1956: ["Athletics Men's 20 kilometres Walk", "Equestrianism Mixed Jumping, Team"],
    1964: [
        "Equestrianism Mixed Three-Day Event, Individual",
        "Equestrianism Mixed Three-Day Event, Team",
    ],
    1968: [
        "Shooting Mixed Free Pistol, 50 metres",
        "Shooting Mixed Free Rifle, Three Positions, 300 metres",
        "Shooting Mixed Rapid-Fire Pistol, 25 metres",
        "Shooting Mixed Small-Bore Rifle, Prone, 50 metres",
        "Shooting Mixed Small-Bore Rifle, Three Positions, 50 metres",
        "Shooting Mixed Trap",
    ],
    1972: ["Athletics Women's 100 metres Hurdles"],
    1984: ["Shooting Men's Running Target, 50 metres"],
    1988: [
        "Rowing Women's Quadruple Sculls",
        "Sailing Men's Two Person Dinghy",
        "Sailing Mixed Windsurfer",
    ],
    1992: [
        "Rowing Women's Coxless Fours",
        "Sailing Men's One Person Dinghy",
        "Shooting Men's Running Target, 10 metres",
    ],
    1996: ["Athletics Women's 5,000 metres", "Shooting Men's Skeet"],
    2000: ["Athletics Women's 20 kilometres Walk"],
    2004: ["Sailing Men's Two Person Keelboat"],
    2012: [
        "Canoeing Men's Canadian Singles, 200 metres",
        "Canoeing Men's Kayak Doubles, 200 metres",
        "Canoeing Men's Kayak Singles, 200 metres",
        "Sailing Men's One Person Heavyweight Dinghy",
        "Sailing Men's Skiff",
    ],
}
# Plain wording for the events each host won; checked against the data in main()
WINS = {
    1988: (
        "Men's and women's team archery; table tennis men's singles and women's doubles",
        ["Archery Men's Team", "Archery Women's Team"]
        + ["Table Tennis Men's Singles", "Table Tennis Women's Doubles"],
    ),
    1992: (
        "Two women's judo classes: half-lightweight and lightweight",
        ["Judo Women's Half-Lightweight", "Judo Women's Lightweight"],
    ),
    1996: (
        "Women's football, softball, double trap, 4 x 200 m freestyle, team synchro; men's beach volleyball",
        ["Football Women's Football", "Softball Women's Softball"]
        + ["Shooting Women's Double Trap", "Swimming Women's 4 x 200 metres Freestyle Relay"]
        + ["Synchronized Swimming Women's Team", "Beach Volleyball Men's Beach Volleyball"],
    ),
    2000: (
        "Men's madison cycling; women's water polo; women's flyweight taekwondo",
        ["Cycling Men's Madison", "Water Polo Women's Water Polo"]
        + ["Taekwondo Women's Flyweight"],
    ),
    2004: ("", []),
    2008: (
        "Men's and women's team table tennis",
        ["Table Tennis Men's Team", "Table Tennis Women's Team"],
    ),
    2012: (
        "Women's keirin, omnium and team pursuit; women's flyweight boxing",
        ["Cycling Women's Keirin", "Cycling Women's Omnium", "Cycling Women's Team Pursuit"]
        + ["Boxing Women's Flyweight"],
    ),
    2016: ("Women's skiff sailing", ["Sailing Women's Skiff"]),
}


def load():
    """One row per Summer event and Games, 1896-2016: new or not, and whether the host won."""
    o = pd.read_parquet("data/olympics.parquet")
    o = o[(o.season == "Summer") & (o.year <= 2016) & (o.year != 1906)]
    o = o[o.sport != "Art Competitions"]
    ed = pd.read_parquet("data/editions.parquet")
    ed = ed[(ed.season == "Summer") & (ed.edition_id != 48)]  # 48: Stockholm riding, 1956
    ed = ed.drop_duplicates("year").set_index("year")
    golds = o[o.medal == "Gold"].groupby(["event", "year"]).noc.agg(set).to_dict()
    ev = o[["sport", "event", "year"]].drop_duplicates().sort_values(["year", "event"])
    ev["new"] = ev.year == ev.groupby("event").year.transform("min")
    for year, names in CONTINUED.items():
        hit = (ev.year == year) & ev.event.isin(names) & ev.new
        assert hit.sum() == len(names), (year, names)
        ev.loc[hit, "new"] = False
    # Stricter reading, used only as a check: was any event of this sport and sex dropped here?
    ev["sex"] = ev.event.str.extract(r"(Women's|Men's|Mixed)")[0]
    held = {y: g for y, g in ev.groupby("year")}
    prev = dict(zip(sorted(held)[1:], sorted(held)))
    dropped = {
        (y, r.sport, r.sex)
        for y, p in prev.items()
        for r in held[p].itertuples()
        if r.event not in set(held[y].event)
    }
    ev["drop"] = [k in dropped for k in zip(ev.year, ev.sport, ev.sex)]
    ev["host"] = ev.year.map(ed.host_noc)
    ev["won"] = [h in golds.get((e, y), ()) for h, e, y in zip(ev.host, ev.event, ev.year)]
    return ev.reset_index(drop=True), ed, golds


def rate(d):
    return int(d.won.sum()), len(d), round(100 * float(d.won.mean()), 2)


def build_facts(ev, golds):
    k = ev[ev.year >= 1988]
    new, old = k[k.new], k[~k.new]
    f = {}
    f["new_won"], f["new_n"], f["new_pct"] = rate(new)
    f["old_won"], f["old_n"], f["old_pct"] = rate(old)
    f["ratio"] = round(float(new.won.mean() / old.won.mean()), 1)
    f["by_games"] = {
        int(y): {"new": rate(g[g.new]), "established": rate(g[~g.new])}
        for y, g in k.groupby("year")
    }
    f["games_with_higher_new_rate"] = sum(
        v["new"][0] / v["new"][1] > v["established"][0] / v["established"][1]
        for v in f["by_games"].values()
    )
    # Same Games, same sport: what the host's rate in established events would have given
    base = old.groupby(["year", "sport"]).won.mean().rename("base").reset_index()
    m = new.merge(base, on=["year", "sport"], how="left")
    same = m[m.base.notna()]
    f["same_sport_n"], f["same_sport_won"] = len(same), int(same.won.sum())
    f["same_sport_expected"] = round(float(same.base.sum()), 1)
    f["new_sport_n"] = int(m.base.isna().sum())
    f["new_sport_won"] = int(m[m.base.isna()].won.sum())
    # Chance check: shuffle which events are new within each Games
    rng = np.random.default_rng(73)
    sims = sum(
        rng.hypergeometric(int(g.won.sum()), int((~g.won).sum()), int(g.new.sum()), 100_000)
        for _, g in k.groupby("year")
    )
    f["shuffle_mean"] = round(float(sims.mean()), 1)
    f["shuffle_p"] = round(float((sims >= f["new_won"]).mean()), 5)
    # The same new events four years later, hosts of 1988-2012
    later = new[[(e, y + 4) in golds for e, y in zip(new.event, new.year)]]
    again = [h in golds[(e, y + 4)] for h, e, y in zip(later.host, later.event, later.year)]
    f["later_n"], f["later_won_home"], f["later_won_away"] = (
        len(later),
        int(later.won.sum()),
        sum(again),
    )
    f["later_home_pct"] = round(100 * float(later.won.mean()), 1)
    f["later_away_pct"] = round(100 * sum(again) / len(again), 1)
    old_later = old[[(e, y + 4) in golds for e, y in zip(old.event, old.year)]]
    base_won = [
        h in golds[(e, y + 4)] for h, e, y in zip(old_later.host, old_later.event, old_later.year)
    ]
    f["later_old_n"], f["later_old_won_home"], f["later_old_won_away"] = (
        len(old_later),
        int(old_later.won.sum()),
        sum(base_won),
    )
    f["later_old_away_pct"] = round(100 * sum(base_won) / len(base_won), 1)
    f["strict_new_won"], f["strict_new_n"], f["strict_new_pct"] = rate(new[~new["drop"]])
    early = ev[ev.year.between(1948, 1976)]
    f["early_new_won"], f["early_new_n"], f["early_new_pct"] = rate(early[early.new])
    f["early_old_won"], f["early_old_n"], f["early_old_pct"] = rate(early[~early.new])
    boycott = ev[ev.year.isin([1980, 1984])]
    f["boycott_new_pct"] = rate(boycott[boycott.new])[2]
    f["boycott_old_pct"] = rate(boycott[~boycott.new])[2]
    f["continued_n"] = sum(len(v) for y, v in CONTINUED.items() if y >= 1988)
    f["early_continued_n"] = sum(len(v) for y, v in CONTINUED.items() if y <= 1976)
    return f


def rules(df, **mark):
    y = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)
    return alt.Chart(df).mark_rule(**mark).encode(X, y, x2="x2:Q", y2="y2:Q")


def text(rows, **mark):
    y = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)
    opts = {"align": "left", "baseline": "middle", "color": ss.INK, "fontSize": 14} | mark
    df = pd.DataFrame(rows, columns=["x", "y", "t"])
    return alt.Chart(df).mark_text(**opts).encode(X, y, text="t:N")


HEIGHT = TOP + 8 * ROW + 160


def strokes(n, won, y):
    """n tally strokes in gates of five; the host's wins come first."""
    out = []
    for i in range(n):
        gate, k = divmod(i, 5)
        x0 = TALLY_X + gate * GATE
        if k < 4:
            x = x0 + 8 + k * STEP
            pos = (x, y - TALL / 2, x, y + TALL / 2)
        else:
            pos = (x0 - 2, y + TALL / 2 - 5, x0 + 18 + 3 * STEP, y - TALL / 2 + 5)
        out.append((*pos, i < won))
    return out


def main():
    ss.enable()
    ev, ed, golds = load()
    f = build_facts(ev, golds)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")

    country = pd.read_csv("data/reference/noc.csv", keep_default_na=False).set_index("noc").name
    none_y = TOP + 4 * ROW + 45  # Athens
    assert f["by_games"][2004]["new"][0] == 0
    marks, layers, cities, nations, names, counts, pcts, ocounts, opcts = ([] for _ in range(9))
    for i, (year, g) in enumerate(f["by_games"].items()):
        won_here = set(ev[(ev.year == year) & ev.new & ev.won].event)
        assert won_here == set(WINS[year][1]), (year, won_here)
        y = TOP + i * ROW + 14
        w, n, p = g["new"]
        ow, on, op = g["established"]
        marks += strokes(n, w, y)
        cities.append((0, y - 9, f"{ed.city_english[year]} {year}"))
        nations.append((0, y + 11, country[ed.host_noc[year]]))
        names.append((TALLY_X, y + 31, WINS[year][0]))
        counts.append((NEW_X, y, f"{w} of {n}"))
        # int(p + 0.5) rounds halves up: 12.5 reads 13%
        pcts.append((NEW_X + 70, y, f"{int(p + 0.5)}%"))
        ocounts.append((OLD_X, y, f"{ow} of {on}"))
        opcts.append((OLD_X + 70, y, f"{int(op + 0.5)}%"))
    d = pd.DataFrame(marks, columns=["x", "y", "x2", "y2", "won"])
    layers += [
        rules(d[~d.won], color=ss.SLATE, opacity=0.38, strokeWidth=3, strokeCap="round"),
        rules(d[d.won], color=ss.BLUE, strokeWidth=5.5, strokeCap="round"),
        text(cities, fontWeight="bold", fontSize=15),
        text(nations, color=ss.SLATE, fontSize=12.5),
        text(names, color=ss.BLUE, fontSize=12.5),
        text([(TALLY_X, none_y, "No new event won")], color=ss.SLATE, fontSize=12.5),
        text(counts, align="right"),
        text(pcts, align="right", color=ss.BLUE, fontWeight="bold", fontSize=16),
        text(ocounts, align="right", color=ss.SLATE),
        text(opcts, align="right", color=ss.SLATE, fontWeight="bold", fontSize=16),
    ]
    key = pd.DataFrame(
        {
            "x": [TALLY_X + 8, TALLY_X + 190],
            "y": [6, 6],
            "x2": [TALLY_X + 8, TALLY_X + 190],
            "y2": [30, 30],
        }
    )
    layers += [
        rules(key[:1], color=ss.BLUE, strokeWidth=5.5, strokeCap="round"),
        rules(key[1:], color=ss.SLATE, opacity=0.38, strokeWidth=3, strokeCap="round"),
        text([(TALLY_X + 20, 18, "won by the host")], color=ss.BLUE, fontWeight="bold"),
        text([(TALLY_X + 202, 18, "won by another nation")], color=ss.SLATE),
        text(
            [(NEW_X + 70, 9, "New events"), (NEW_X + 70, 28, "won by host")],
            align="right",
            fontWeight="bold",
            color=ss.BLUE,
        ),
        text(
            [(OLD_X + 70, 9, "Established events"), (OLD_X + 70, 28, "won by host")],
            align="right",
            fontWeight="bold",
            color=ss.SLATE,
        ),
    ]
    y = TOP + 8 * ROW + 18
    line = pd.DataFrame({"x": [0], "x2": [OLD_X + 70], "y": [y - 28], "y2": [y - 28]})
    layers += [
        rules(line, color=ss.SLATE, strokeWidth=1),
        text([(0, y, "All eight hosts")], fontWeight="bold", fontSize=17),
        text(
            [(NEW_X, y, f"{f['new_won']} of {f['new_n']}")],
            align="right",
            fontWeight="bold",
            fontSize=16,
        ),
        text(
            [(NEW_X + 70, y, f"{f['new_pct']:.0f}%")],
            align="right",
            color=ss.BLUE,
            fontWeight="bold",
            fontSize=26,
        ),
        text(
            [(OLD_X, y, f"{f['old_won']} of {f['old_n']:,}")],
            align="right",
            color=ss.SLATE,
            fontWeight="bold",
            fontSize=16,
        ),
        text(
            [(OLD_X + 70, y, f"{f['old_pct']:.0f}%")],
            align="right",
            color=ss.SLATE,
            fontWeight="bold",
            fontSize=26,
        ),
    ]
    blocks = [
        (
            0,
            "Not just their favourite sports",
            [
                f"{f['same_sport_n']} new events joined sports already on the",
                f"programme. Hosts won {f['same_sport_won']}. At their rate in the",
                f"same sports' established events: about {f['same_sport_expected']:.0f}.",
            ],
        ),
        (
            420,
            "Part of the edge travels",
            [
                f"Of {f['later_n']} new events held again four years later,",
                f"these nations still won {f['later_won_away']} away ({f['later_away_pct']:.0f}%), against",
                f"{f['later_old_away_pct']:.0f}% of established ones. At home: {f['later_won_home']} ({f['later_home_pct']:.0f}%).",
            ],
        ),
        (
            800,
            "It was not always so",
            [
                "In 1948-1976, hosts won much the same share",
                f"of both: {f['early_new_pct']:.0f}% of new events ({f['early_new_won']} of {f['early_new_n']})",
                f"and {f['early_old_pct']:.0f}% of established ones.",
            ],
        ),
    ]
    for x, head, lines in blocks:
        layers.append(text([(x, y + 62, head)], fontWeight="bold", fontSize=15))
        layers.append(
            text(
                [(x, y + 85 + 19 * i, s) for i, s in enumerate(lines)],
                color=ss.SLATE,
                fontSize=13.5,
            )
        )

    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=[
            f"From 1988 to 2016, Summer Olympic hosts won {f['new_pct']:.0f}% of brand-new events,",
            f"but only {f['old_pct']:.0f}% of established ones",
        ],
        subtitle="Gold medals at the Summer Games of 1988-2016. Each stroke is one event held at the Olympics for the first time; count them in fives.",
        note=[
            "New means first held at that Games. Fifteen events count as established because they took over from a dropped event with only the name, distance or crew format changed,",
            "such as men's 200 m kayak singles for 500 m. New weight classes count as new; so do different contests that took a dropped event's place, such as team table tennis for doubles.",
            "Starts in 1988 because boycotts lifted hosts' wins in 1980 and 1984. Stops in 2016 because event names change in the data after that. The data shows who won, not why.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
