"""Radial bars: who was in the field in each event of the 1904 Summer Games."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
GAMES = {1896: "Athens", 1900: "Paris", 1904: "St. Louis", 1908: "London"}
GAMES |= {1912: "Stockholm", 1920: "Antwerp", 1924: "Paris"}
SIZE, R0, R1 = 860, 125, 300  # wheel view size, radius of 0% and of 100%
SPORT_GAP, TOP_GAP = 0.8, 4.0  # blank space between sports and at the top, in spokes
SIDE = 400  # width of the text column


def main() -> None:
    ss.enable()
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & (d.sport != "Art Competitions") & (d.year != 1906)]
    d = d[d.year <= 2016]
    ed = pd.read_parquet("data/editions.parquet")
    ed = ed[ed.season == "Summer"].drop_duplicates("year").set_index("year")
    mt = pd.read_parquet("data/medal_table.parquet")
    table_golds = int(mt[(mt.games == "1904 Summer") & (mt.noc == "USA")].gold.sum())
    d = d.assign(is_host=d.noc == d.year.map(ed.host_noc))
    keys = ["year", "sport", "event"]
    e = d.drop_duplicates([*keys, "id"]).groupby(keys).is_host.agg(n="size", home="sum")
    gold = d[d.medal == "Gold"].drop_duplicates([*keys, "id"]).groupby(keys).is_host
    e["gold_n"], e["gold_home"] = gold.size(), gold.sum()
    e = e.reset_index()
    e["won"] = e.gold_home > e.gold_n / 2  # a mixed team counts if most of it is from the host
    e["share"] = e.home / e.n
    e["only"] = e.home == e.n

    s = e[e.year == 1904].copy()
    rivals = s[~s.only]
    assert s[s.only].won.all()
    sports = s.groupby("sport").agg(events=("only", "size"), only=("only", "sum"))
    sports["mean"] = s.groupby("sport").share.mean()
    sports["part"] = sports.only / sports.events
    sports = sports.reset_index().sort_values(
        ["part", "events", "mean", "sport"], ascending=[False, False, False, True]
    )
    slots = len(s) + SPORT_GAP * (len(sports) - 1) + TOP_GAP
    step = 2 * np.pi / slots
    pos, wedges, labels = TOP_GAP / 2, [], []
    for q in sports.itertuples():
        g = s[s.sport == q.sport].sort_values(["share", "event"], ascending=[False, True])
        for w in g.itertuples():
            t0, t1 = (pos + 0.09) * step, (pos + 0.91) * step
            mid = R0 + w.share * (R1 - R0)
            wedges.append((t0, t1, R0, mid, "only" if w.only else "us"))
            if not w.only:
                wedges.append((t0, t1, mid, R1, "foreign"))
            pos += 1
        a = (pos - q.events / 2) * step
        name = {
            "Athletics": "Track and field",
            "Tug-Of-War": "Tug of war",
            "Water Polo": "Water polo",
        }.get(q.sport, q.sport)
        left = a > np.pi
        labels.append(
            {
                "x": SIZE / 2 + (R1 + 10) * np.sin(a),
                "y": SIZE / 2 - (R1 + 10) * np.cos(a),
                "angle": np.degrees(a) + (90 if left else -90),
                "left": left,
                "full": q.only == q.events,
                "s": f"{name} {q.only} of {q.events}",
            }
        )
        pos += SPORT_GAP
    f = pd.DataFrame(wedges, columns=["t0", "t1", "r0", "r1", "kind"])
    lab = pd.DataFrame(labels)

    def xy(width, height):
        return {
            "x": alt.X("x:Q", scale=alt.Scale(domain=[0, width], nice=False), axis=None),
            "y": alt.Y(
                "y:Q", scale=alt.Scale(domain=[0, height], reverse=True, nice=False), axis=None
            ),
        }

    def text(items, view, color=ss.INK, size=14, weight="normal", align="left"):
        t = pd.DataFrame(items, columns=["x", "y", "s"])
        return (
            alt.Chart(t)
            .mark_text(
                align=align, baseline="middle", color=color, fontSize=size, fontWeight=weight
            )
            .encode(**xy(*view), text="s:N")
        )

    wheel, side = (SIZE, SIZE), (SIDE, SIZE)
    layers = []
    for kind, color, opacity in [
        ("only", ss.BLUE, 1),
        ("us", ss.BLUE, 0.28),
        ("foreign", ss.INK, 1),
    ]:
        layers.append(
            alt.Chart(f[f.kind == kind])
            .mark_arc(color=color, opacity=opacity, stroke=None)
            .encode(
                theta=alt.Theta("t0:Q", scale=None),
                theta2="t1:Q",
                radius=alt.Radius("r1:Q", scale=None),
                radius2="r0:Q",
            )
        )
    for left, align in [(False, "left"), (True, "right")]:
        for full, color in [(True, ss.BLUE), (False, ss.SLATE)]:
            t = lab[(lab.left == left) & (lab.full == full)]
            if len(t):
                layers.append(
                    alt.Chart(t)
                    .mark_text(
                        align=align,
                        baseline="middle",
                        color=color,
                        fontSize=14,
                        fontWeight="bold" if full else "normal",
                    )
                    .encode(**xy(*wheel), text="s:N", angle=alt.Angle("angle:Q", scale=None))
                )
    c = SIZE / 2
    n_only, n_all = int(s.only.sum()), len(s)
    layers += [
        text(
            [(c, c - R0 - v / 100 * (R1 - R0), f"{v}%") for v in (0, 50, 100)],
            wheel,
            ss.SLATE,
            12,
            align="center",
        ),
        text([(c, c - 22, f"{n_only} of {n_all}")], wheel, ss.BLUE, 38, "bold", "center"),
        text(
            [(c, c + 14, "events had only"), (c, c + 35, "American athletes")],
            wheel,
            size=16,
            align="center",
        ),
    ]
    ring = alt.layer(*layers).properties(width=SIZE, height=SIZE)

    games = []
    for year, city in GAMES.items():
        g = e[e.year == year]
        games.append({"year": year, "city": city, "host_only": int(g.only.sum()), "events": len(g)})
    later = int(e[e.year > 1924].only.sum())
    won = int(rivals.won.sum())
    mixed = s[(s.gold_home > 0) & (s.gold_home < s.gold_n)]
    assert dict(zip(mixed.event, zip(mixed.gold_home, mixed.gold_n, strict=True), strict=True)) == {
        "Fencing Men's Foil, Team": (1, 3),
        "Gymnastics Men's Team All-Around": (5, 6),
    }
    key_y = [150, 178, 206]
    swatch = pd.DataFrame({"x": 0, "x2": 16, "y": [y - 8 for y in key_y], "k": [0, 1, 2]})
    swatch["y2"] = swatch.y + 16
    parts = []
    for k, color, opacity in [(0, ss.BLUE, 1), (1, ss.BLUE, 0.28), (2, ss.INK, 1)]:
        parts.append(
            alt.Chart(swatch[swatch.k == k])
            .mark_rect(color=color, opacity=opacity)
            .encode(**xy(*side), x2="x2:Q", y2="y2:Q")
        )
    y0 = 486
    band = pd.DataFrame({"x": [-8], "x2": [330], "y": [y0 + 2 * 28 - 14], "y2": [y0 + 2 * 28 + 14]})
    parts.append(alt.Chart(band).mark_rect(color=ss.MIST).encode(**xy(*side), x2="x2:Q", y2="y2:Q"))
    names = ["US-only event", "American share of the athletes", "Foreign share of the athletes"]
    parts += [
        text([(0, 118, "One spoke is one event")], side, size=16, weight="bold"),
        text([(26, y, n) for y, n in zip(key_y, names, strict=True)], side),
        text([(0, 276, "How often Americans won")], side, size=16, weight="bold"),
        text(
            [
                (0, 302, f"All {n_only} US-only events: the gold was certain."),
                (0, 324, f"{won} of the {len(rivals)} events with foreigners in the field."),
            ],
            side,
            ss.SLATE,
        ),
        text([(0, 410, "No other Summer host came close")], side, size=16, weight="bold"),
        text(
            [
                (0, 434, "Events with only host-nation athletes,"),
                (0, 454, "Summer Games to 2016"),
            ],
            side,
            ss.SLATE,
        ),
    ]
    for main_row in (True, False):
        rows = [(i, g) for i, g in enumerate(games) if (g["year"] == 1904) == main_row]
        style = {"color": ss.BLUE if main_row else ss.SLATE}
        style |= {"weight": "bold" if main_row else "normal"}
        parts += [
            text([(0, y0 + 28 * i, f"{g['city']} {g['year']}") for i, g in rows], side, **style),
            text(
                [(320, y0 + 28 * i, f"{g['host_only']} of {g['events']}") for i, g in rows],
                side,
                align="right",
                **style,
            ),
        ]
    parts += [
        text([(0, y0 + 28 * 7, "1928 to 2016")], side, ss.SLATE),
        text([(320, y0 + 28 * 7, str(later or "None"))], side, ss.SLATE, align="right"),
    ]
    column = alt.layer(*parts).properties(width=SIDE, height=SIZE)
    chart = ss.finish(
        alt.hconcat(ring, column, spacing=30),
        title=[
            "At the 1904 St. Louis Olympics, Americans faced",
            f"no foreign opponent in {n_only} of {n_all} events",
        ],
        subtitle=[
            "Who was in the field: American and foreign share of the athletes in every event, grouped by sport.",
            "Beside each sport: how many of its events had only American athletes.",
        ],
        note=[
            "Athletes are counted once per event, by the nation recorded in the data. The 1906 Games and Art Competitions are left out.",
            "An American win means most of the gold medallists were American: the gymnastics team gold (five Americans, one Austrian) counts, the fencing team foil gold (two Cubans, one American) does not.",
            "The host table covers Summer Games and stops at 2016 because nation codes are missing for many team entries after that.",
            "Early entry records are incomplete. Which 1904 contests count as Olympic, and some athletes' nationality, are disputed. Roque is a form of croquet.",
        ],
    )
    ss.save(chart, HERE)
    facts = {
        "us_only_events_1904": n_only,
        "events_1904": n_all,
        "us_only_pct_1904": round(100 * n_only / n_all, 1),
        "us_golds_in_us_only_events": int(s[s.only].won.sum()),
        "events_with_foreigners_1904": len(rivals),
        "us_won_with_foreigners_1904": won,
        "us_won_with_foreigners_pct": round(100 * won / len(rivals), 1),
        "mixed_gold_teams_1904": {
            m.event: {
                "us_gold_medallists": int(m.gold_home),
                "gold_medallists": int(m.gold_n),
                "counted_as_us_win": bool(m.won),
            }
            for m in mixed.itertuples()
        },
        "medal_table_us_golds_1904": table_golds,
        "events_won_by_us_1904": int(s.won.sum()),
        "us_only_share_of_us_wins_pct": round(100 * n_only / s.won.sum(), 1),
        "median_us_share_1904_pct": round(100 * s.share.median(), 1),
        "host_only_events_1928_2016": later,
        "host_only_events_1896_2016": int(e.only.sum()),
        "by_games": games,
        "by_sport": {q.sport: [int(q.only), int(q.events)] for q in sports.itertuples()},
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
