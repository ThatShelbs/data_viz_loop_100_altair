"""Stamp cards: every Olympics attended by the nations that have never won a medal in sport."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
W, H = 1240, 796
ART = "Art Competitions"


def load():
    """Entries without exact duplicates or 1906; a missing nation is filled from the same Games."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year != 1906].drop_duplicates()
    known = o.dropna(subset=["noc"]).drop_duplicates(["id", "games", "noc"])
    known = known[~known.duplicated(["id", "games"], keep=False)].set_index(["id", "games"]).noc
    filled = o[["id", "games"]].join(known.rename("filled"), on=["id", "games"]).filled
    return o.assign(noc=o.noc.fillna(filled))


def entries_with_odds(sport):
    """One row per entry (a team is one entry) with its event's medals divided by its entries."""
    key = ["games", "event"]
    golds = sport[sport.medal == "Gold"].groupby([*key, "noc"]).size()
    team_events = golds[golds > 1].reset_index()[key].drop_duplicates().assign(is_team=True)
    s = sport.merge(team_events, on=key, how="left")
    s["unit"] = s.id.astype(str).where(s.is_team.isna(), s.noc + "|" + s.team)
    e = s.groupby([*key, "unit"], dropna=False).agg(noc=("noc", "first"), medal=("medal", "first"))
    e = e.reset_index()
    field = e.groupby(key).agg(n=("unit", "size"), won=("medal", "count"), named=("unit", "count"))
    e = e.join(field, on=key)
    return e.assign(odds=e.won / e.n)


def records(o):
    """Per nation with no sports medal: Games attended, athletes, entries, even-odds medals."""
    sport = o[o.sport != ART]
    table = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    winners = set(sport[sport.medal.notna()].noc) | set(table[table.year > 1948].noc)
    rows = sport[sport.noc.notna() & ~sport.noc.isin(winners)]
    t = rows.groupby("noc").agg(athletes=("id", "nunique"))
    e = entries_with_odds(sport)
    t = t.join(e.groupby("noc").agg(entries=("odds", "size"), even_odds=("odds", "sum")))
    t["games"] = o[o.noc.isin(t.index)].groupby("noc").games.nunique()
    t["art_medals"] = o[(o.sport == ART) & o.medal.notna()].groupby("noc").size()
    t["art_medals"] = t.art_medals.fillna(0)
    t = t.sort_values("games", ascending=False)
    # Every team can be told apart in the events the five nations entered
    used = e[e.noc.isin(t.index[:5])]
    assert (used.n == used.named).all()
    return t


def main():
    ss.enable()
    o = load()
    t = records(o)
    names = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype=str).set_index("noc").name
    top = t.head(5)
    prize = o[(o.noc == "MON") & o.medal.notna()]
    assert len(prize) == 1 and prize.event.iloc[0] == "Art Competitions Mixed Architecture"
    prize = prize.iloc[0]
    mon = o[o.noc == "MON"]
    artists_only = sorted(set(mon.year) - set(mon[mon.sport != ART].year))
    brazil = int(o[o.noc == "BRA"].games.nunique())
    facts = {
        "nations": [
            {
                "noc": k,
                "name": names[k],
                "games": int(r.games),
                "athletes_in_sport": int(r.athletes),
                "entries_in_sport": int(r.entries),
                "medals_at_even_odds": round(float(r.even_odds), 2),
                "art_medals": int(r.art_medals),
            }
            for k, r in top.iterrows()
        ],
        "five_nations_total": {
            "games": int(top.games.sum()),
            "entries_in_sport": int(top.entries.sum()),
            "medals_at_even_odds": round(float(top.even_odds.sum()), 1),
        },
        "sixth_most_games_without_sports_medal": int(t.games.iloc[5]),
        "monaco_medal": {
            "year": int(prize.year),
            "medal": str(prize.medal),
            "event": str(prize.event),
            "age": int(prize.age),
        },
        "monaco_medals_in_sport": int(mon[mon.sport != ART].medal.notna().sum()),
        "monaco_first_games": int(mon.year.min()),
        "monaco_last_games": int(mon.year.max()),
        "monaco_artists_only": [int(y) for y in artists_only],
        "brazil_games": brazil,
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(facts))

    def ex(field):
        return alt.X(field, type="quantitative", scale=alt.Scale(domain=[0, W]), axis=None)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=alt.Scale(domain=[H, 0]), axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    def ring(df, r, width, **mark):
        color = alt.Color("season:N", scale=ss.fixed(ss.SEASON), legend=None)
        base = alt.Chart(df).mark_point(
            shape="circle", filled=False, size=np.pi * r * r, strokeWidth=width, opacity=1, **mark
        )
        return base.encode(x=ex("x"), y=ey("y"), color=color)

    def stamps(noc, x0, y0, step_x, step_y, columns):
        g = o[o.noc == noc].drop_duplicates("games")[["year", "season"]]
        g = g.sort_values(["year", "season"], ascending=[True, False]).reset_index(drop=True)
        g["x"] = x0 + step_x * (g.index % columns)
        g["y"] = y0 + step_y * (g.index // columns)
        return g

    # Cards: one large, four small
    gap, small = 20, (W - 60) / 4
    lefts = [i * (small + gap) for i in range(4)]
    top_y, bottom_y = 508, H - 2
    cards = pd.DataFrame(
        [(1, W - 1, 1, 446)] + [(x + 1, x + small - 1, top_y, bottom_y) for x in lefts],
        columns=["x", "x2", "y", "y2"],
    )
    card = (
        alt.Chart(cards)
        .mark_rect(cornerRadius=18, color=ss.CLOUD, stroke=ss.SLATE, strokeWidth=1.2)
        .encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
    )

    # Monaco
    big = stamps("MON", 70, 132, 100, 102, 12)
    won = (big.year == prize.year) & (big.season == prize.season)
    plain, gold = big[~won], big[won]
    gx, gy = float(gold.x.iloc[0]), float(gold.y.iloc[0])
    star = plain.year.isin(artists_only)
    years = [
        (r.x, r.y - 8, f"{r.year}{'*' if s else ''}")
        for r, s in zip(plain.itertuples(), star, strict=True)
    ]
    m = facts["nations"][0]
    layers = [
        card,
        ring(plain, 42, 3.5, fill=ss.WHITE),
        ring(plain, 36, 1),
        text(years, align="center", fontSize=19, fontWeight="bold"),
        text(
            [(r.x, r.y + 13, r.season) for r in plain.itertuples()],
            align="center",
            fontSize=12,
            color=ss.SLATE,
        ),
        alt.Chart(pd.DataFrame({"x": [gx], "y": [20], "y2": [gy]}))
        .mark_rule(color=ss.PINE, strokeWidth=2)
        .encode(x=ex("x"), y=ey("y"), y2="y2"),
        alt.Chart(gold)
        .mark_point(shape="circle", size=np.pi * 47 * 47, color=ss.PINE, opacity=1)
        .encode(x=ex("x"), y=ey("y")),
        text(
            [(gx, gy - 9, str(prize.year))],
            align="center",
            fontSize=21,
            fontWeight="bold",
            color=ss.WHITE,
        ),
        text(
            [(gx, gy + 13, prize.medal)],
            align="center",
            fontSize=14,
            fontWeight="bold",
            color=ss.WHITE,
        ),
        text([(24, 38, "Monaco")], fontSize=28, fontWeight="bold"),
        text(
            [(gx + 12, 29, f"Its only medal: {prize.medal.lower()} for architecture")],
            fontSize=18,
            fontWeight="bold",
            color=ss.PINE,
        ),
        text(
            [
                (
                    gx + 12,
                    53,
                    f"Won by a {int(prize.age)}-year-old in the art competitions of the {prize.year} Summer Games",
                )
            ],
            fontSize=14,
            color=ss.SLATE,
        ),
        text(
            [(W - 24, 29, f"{m['games']} Olympics")], align="right", fontSize=18, fontWeight="bold"
        ),
        text([(W - 24, 53, "as many as Brazil")], align="right", fontSize=14, color=ss.SLATE),
        text(
            [
                (
                    24,
                    414,
                    f"In sport: {m['athletes_in_sport']} athletes, {m['entries_in_sport']} entries, "
                    f"no medal. If every entry in an event had the same chance, "
                    f"they would have brought about {m['medals_at_even_odds']:.0f}.",
                )
            ],
            fontSize=15,
        ),
        text(
            [(0, 482, "The next most Games attended without a medal of any kind")],
            fontSize=18,
            fontWeight="bold",
        ),
    ]
    assert m["games"] == brazil

    # The next four
    for left, n in zip(lefts, facts["nations"][1:], strict=True):
        assert n["art_medals"] == 0
        s = stamps(n["noc"], left + 32, top_y + 74, 38.4, 39, 7)
        layers += [
            ring(s, 16.5, 2.2, fill=ss.WHITE),
            text(
                [(r.x, r.y, f"’{r.year % 100:02d}") for r in s.itertuples()],
                align="center",
                fontSize=12,
                fontWeight=600,
            ),
            text([(left + 16, top_y + 28, n["name"])], fontSize=18, fontWeight="bold"),
            text(
                [(left + small - 16, top_y + 28, f"{n['games']} Olympics")],
                align="right",
                fontSize=14,
                fontWeight="bold",
            ),
            text(
                [
                    (
                        left + 16,
                        top_y + 240,
                        f"{n['athletes_in_sport']} athletes, {n['entries_in_sport']} entries",
                    ),
                    (
                        left + 16,
                        top_y + 262,
                        f"At equal chances: about {n['medals_at_even_odds']:.0f} medals",
                    ),
                ],
                fontSize=13,
                color=ss.SLATE,
            ),
        ]
    chart = alt.layer(*layers).properties(width=W, height=H)
    first, last = facts["monaco_first_games"], facts["monaco_last_games"]
    chart = ss.finish(
        chart,
        title=f"Monaco has been to {m['games']} Olympics, and its only medal was for architecture",
        subtitle=[
            f"The five nations that have attended the most Olympics without winning a medal in sport, "
            f"{first}-{last}. One stamp is one Games attended.",
            "Dark blue ring: Summer Games. Light blue ring: Winter Games. Green: the one medal.",
        ],
        note=[
            f"* In {artists_only[0]} Monaco sent only artists. Medals were awarded for art from 1912 to 1948. "
            "The 1906 Games are not counted.",
            "Equal chances: each entry gets its event's medals divided by its entries. A team counts as "
            "one entry and can win one medal. A yardstick, not a forecast.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
