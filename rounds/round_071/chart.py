"""Who tops the medal table under every way of weighing silver and bronze? A phase diagram."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MEDALS = ["gold", "silver", "bronze"]
# Corners of the triangle of schemes: (silver, bronze) as a share of a gold, bronze <= silver
CORNERS = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]
SCHEMES = {"3-2-1": (2 / 3, 1 / 3), "5-3-1": (3 / 5, 1 / 5), "4-2-1": (2 / 4, 1 / 4)}
NAMES = {
    "USA": "United States",
    "GRE": "Greece",
    "SWE": "Sweden",
    "URS": "Soviet Union",
    "GDR": "East Germany",
    "RUS": "Russia",
    "NOR": "Norway",
    "GER": "Germany",
    "CHN": "China",
    "CAN": "Canada",
}
# A fine grid of schemes strictly inside the triangle, to check that no third nation ever leads
GRID = np.array(
    [(1, (i + 0.5) / 200, (j + 0.25) / 200) for i in range(200) for j in range(i + 1)]
).T
FEATURED = (2008, "Summer")


def load():
    """Medals per Games and nation, without 1906, mixed teams and Art Competitions."""
    table = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    table = table[(table.year != 1906) & (table.noc != "MIX")]
    table = table.groupby(["year", "season", "noc"])[MEDALS].sum().astype(int)
    art = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    art = art[(art.sport == "Art Competitions") & art.medal.notna()]
    art = art.drop_duplicates(["year", "event", "noc", "medal"])
    for r in art.itertuples():
        if (r.year, "Summer", r.noc) in table.index:
            table.loc[(r.year, "Summer", r.noc), r.medal.lower()] -= 1
    return table


def points(medals, scheme):
    s, b = scheme
    return medals.gold + s * medals.silver + b * medals.bronze


def top(medals, scheme):
    p = points(medals, scheme).round(9)
    return set(p.index[p == p.max()])


def region(lead, chase):
    """Part of the triangle where `chase` outscores `lead`: the triangle clipped by the tie line."""
    gap = [points(chase, c) - points(lead, c) for c in CORNERS]
    out = []
    for i in range(3):
        (s0, b0), (s1, b1), g0, g1 = CORNERS[i], CORNERS[(i + 1) % 3], gap[i], gap[(i + 1) % 3]
        if g0 >= 0:
            out.append((s0, b0))
        if g0 * g1 < 0:
            t = g0 / (g0 - g1)
            out.append((s0 + t * (s1 - s0), b0 + t * (b1 - b0)))
    return out


def polygon(pts, color):
    d = pd.DataFrame(
        [(100 * s, 100 * b, i) for i, (s, b) in enumerate(pts)], columns=["s", "b", "i"]
    )
    return (
        alt.Chart(d)
        .mark_line(filled=True, interpolate="linear-closed", color=color, strokeWidth=0)
        .encode(x="s:Q", y="b:Q", order="i:Q")
    )


def label(rows, **mark):
    """rows of (x, y, text)."""
    d = pd.DataFrame(rows, columns=["s", "b", "t"])
    return alt.Chart(d).mark_text(**mark).encode(x="s:Q", y="b:Q", text="t:N")


def axes(big):
    scale = alt.Scale(domain=[0, 100], nice=False)
    ticks = {
        "values": [0, 25, 50, 75, 100] if big else [0, 50, 100],
        "labelExpr": "datum.value + '%'",
        "grid": False,
        "labelFlush": False,
        "labelFontSize": 12 if big else 11,
    }
    x = alt.X("s:Q", scale=scale).axis(
        title="Value of a silver, as % of a gold" if big else None, **ticks
    )
    y = alt.Y("b:Q", scale=scale).axis(
        labelPadding=12 if big else 9,
        title="Value of a bronze, as % of a gold" if big else None,
        **ticks,
    )
    return x, y


def panel(game, big):
    size = 610 if big else 168
    x, y = axes(big)
    a, b = game["lead"], game["chase"]
    dots = [(0, 0), (1, 1), SCHEMES["3-2-1"]]
    if big:
        dots += [SCHEMES["5-3-1"], SCHEMES["4-2-1"]]
    d = pd.DataFrame([(100 * s, 100 * v) for s, v in dots], columns=["s", "b"])
    layers = [
        polygon(CORNERS, ss.BLUE),
        polygon(game["region"], ss.PINE),
        alt.Chart(d)
        .mark_point(
            filled=True, fill=ss.WHITE, stroke=ss.INK, strokeWidth=1.5, opacity=1, clip=False
        )
        .encode(x=x, y=y, size=alt.value(110 if big else 34)),
    ]

    def tally(r):
        return f"{NAMES[r.name]} {r.gold}-{r.silver}-{r.bronze}"

    if not big:
        text = {"align": "left", "baseline": "top", "fontSize": 11, "fontWeight": "bold"}
        layers += [
            label([(2, 100, tally(a))], color=ss.BLUE, **text),
            label([(2, 89, tally(b))], color=ss.PINE, **text),
        ]
    else:
        left = {"align": "left", "baseline": "middle"}
        white = {"color": ss.WHITE, "baseline": "middle"}
        layers += [
            label([(2, 97, tally(a))], color=ss.BLUE, fontSize=17, fontWeight="bold", **left),
            label(
                [
                    (2, 92.5, f"Leads if a silver is worth less than {game['low']}% of a gold,"),
                    (2, 89.2, "whatever a bronze is worth"),
                ],
                color=ss.SLATE,
                fontSize=13,
                **left,
            ),
            label([(2, 81, tally(b))], color=ss.PINE, fontSize=17, fontWeight="bold", **left),
            label(
                [
                    (2, 76.5, f"Leads if a silver is worth more than {game['high']}% of a gold,"),
                    (2, 73.2, "whatever a bronze is worth"),
                ],
                color=ss.SLATE,
                fontSize=13,
                **left,
            ),
            label(
                [(2, 60, "Blank half: a bronze would be"), (2, 57, "worth more than a silver")],
                color=ss.SLATE,
                fontSize=12,
                **left,
            ),
            label([(35, 13, "China leads")], fontSize=20, fontWeight="bold", **white),
            label(
                [(80, 52, "United States"), (80, 47.5, "leads")],
                fontSize=20,
                fontWeight="bold",
                **white,
            ),
            label([(9, 3, "Golds only")], align="left", fontSize=13, **white),
            label(
                [(96, 100, "All medals equal")],
                align="right",
                baseline="middle",
                fontSize=13,
                color=ss.INK,
            ),
            label([(69, 100 / 3, "3-2-1 points")], align="left", fontSize=13, **white),
            label([(58, 20, "5-3-1"), (48, 25, "4-2-1")], align="right", fontSize=13, **white),
        ]
    title = alt.TitleParams(
        game["name"], fontSize=17 if big else 13, anchor="start", frame="group", offset=8
    )
    return alt.layer(*layers).properties(width=size, height=size, title=title)


def main():
    ss.enable()
    table = load()
    editions = pd.read_parquet(ROOT / "data" / "editions.parquet")
    n_games, games, corner_ties = 0, [], []
    for (year, season), d in table.groupby(level=["year", "season"]):
        d = d.droplevel(["year", "season"])
        n_games += 1
        tops = [top(d, c) for c in CORNERS]
        # Scores are linear, so a nation top at all three corners is top under every scheme.
        if set.intersection(*tops):
            if any(len(t) > 1 for t in tops):
                corner_ties.append(f"{year} {season}")
            continue
        lead = d.sort_values(MEDALS, ascending=False).iloc[0]
        scores = d[MEDALS].to_numpy() @ GRID
        winners = set(d.index[scores.argmax(axis=0)])
        winners.discard(lead.name)
        assert len(winners) == 1, (year, season, winners)
        chase = d.loc[winners.pop()]
        city = editions[(editions.year == year) & (editions.season == season)].city_english.iloc[0]
        g, s, b = (int(lead[m] - chase[m]) for m in MEDALS)
        poly = region(lead, chase)
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
        games.append(
            {
                "key": (year, season),
                "name": f"{city} {year}",
                "lead": lead,
                "chase": chase,
                "region": poly,
                "chase_share_pct": round(100 * abs(area), 1),
                "tie_line": {"gold_gap": g, "silver_gap": -s, "bronze_gap": -b},
                "schemes": {
                    k: " and ".join(sorted(NAMES[i] for i in top(d, v))) for k, v in SCHEMES.items()
                },
            }
        )
    main_game = next(g for g in games if g["key"] == FEATURED)
    t = main_game["tie_line"]
    main_game["low"] = round(100 * t["gold_gap"] / (t["silver_gap"] + t["bronze_gap"]))
    main_game["high"] = round(100 * t["gold_gap"] / t["silver_gap"])
    small = [panel(g, False) for g in games if g is not main_game]
    rows = [alt.hconcat(*small[i : i + 3], spacing=26) for i in range(0, 9, 3)]
    others = alt.vconcat(*rows, spacing=16)
    chart = alt.hconcat(panel(main_game, True), others, spacing=48)

    n = len(games)
    flips = sum(g["schemes"]["3-2-1"] == NAMES[g["chase"].name] for g in games)
    chart = ss.finish(
        chart,
        title=[
            "How you weigh silver and bronze changes who tops",
            f"the medal table at only {n} of {n_games} Olympics",
        ],
        subtitle=[
            "These are the ten. Every point in a triangle is one way to score medals, from golds only (bottom left) to all medals equal (top right).",
            "Blue: the nation with most golds leads. Green: another nation overtakes it. Medals are listed as gold-silver-bronze.",
        ],
        note=[
            f"All {n_games} Summer and Winter Games, 1896-2026, without the 1906 Games. At the other {n_games - n}, no scoring puts a different nation ahead, though the leader is sometimes tied.",
            "Norway and Sweden won identical medals in the winter of 1948. A silver counts at most as much as a gold, a bronze at most as much as a silver.",
            "Small panels: same axes; dots mark golds only, 3-2-1 points and all medals equal. Medals are as recorded in this dataset; official tables can differ after disqualifications. Art Competitions are left out.",
        ],
    )
    ss.save(chart, HERE)
    facts = {
        "games_total": n_games,
        "games_changed": n,
        "games_unchanged": n_games - n,
        "changed_summer": sum(g["key"][1] == "Summer" for g in games),
        "changed_winter": sum(g["key"][1] == "Winter" for g in games),
        "unchanged_with_a_tie_at_a_corner": corner_ties,
        "changed_where_3_2_1_overtakes_gold_leader": flips,
        "beijing_silver_pct_below_which_china_leads": main_game["low"],
        "beijing_silver_pct_above_which_usa_leads": main_game["high"],
        "by_games": {
            g["name"]: {
                "season": g["key"][1],
                "most_golds": [NAMES[g["lead"].name], *(int(v) for v in g["lead"])],
                "overtakes": [NAMES[g["chase"].name], *(int(v) for v in g["chase"])],
                "overtaker_share_of_schemes_pct": g["chase_share_pct"],
                "tie_line": g["tie_line"],
                "leader_by_points": g["schemes"],
            }
            for g in games
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
