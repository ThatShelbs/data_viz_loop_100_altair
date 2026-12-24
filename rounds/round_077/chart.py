"""Bulgaria and Romania against Britain, France and Italy: Summer medals above and below a spine."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
UP = ["BUL", "ROU"]  # stacked outward from the spine
DOWN = ["GBR", "FRA", "ITA"]
NAMES = {
    "BUL": "Bulgaria",
    "ROU": "Romania",
    "GBR": "Britain",
    "FRA": "France",
    "ITA": "Italy",
}
FILL = {
    "BUL": (ss.BLUE, 1),
    "ROU": (ss.SKY, 1),
    "GBR": (ss.INK, 1),
    "FRA": (ss.SLATE, 0.75),
    "ITA": (ss.SLATE, 0.35),
}
NEIGHBOURS = {
    "Hungary": ["HUN"],
    "Poland": ["POL"],
    "Czechoslovakia*": ["TCH", "CZE", "SVK"],
    "Yugoslavia*": ["YUG", "SRB", "CRO", "SLO", "MKD", "MNE", "KOS", "BIH"],
}
SPORTS = ["Gymnastics", "Rowing", "Wrestling"]
WIDTH, HEIGHT, SIDE = 860, 660, 290


def main():
    ss.enable()
    m = pd.read_parquet(DATA / "medal_table.parquet")
    m = m[(m.season == "Summer") & m.year.between(1952, 2024)]
    t = m.groupby(["year", "noc"]).total.sum().unstack(fill_value=0).astype(int)
    up, down = t[UP].sum(axis=1), t[DOWN].sum(axis=1)

    o = pd.read_parquet(DATA / "olympics.parquet")
    rowing = o[(o.sport == "Rowing") & (o.year > 2016) & ~o.event.str.contains("Single")]
    o = o[(o.season == "Summer") & o.noc.isin(UP) & o.year.isin([1988, 2016, 2024])]
    sent = o.groupby("year").id.nunique()
    won = o[o.medal.notna()].drop_duplicates(["year", "noc", "event", "medal"])
    assert (won.groupby("year").size()[[1988, 2016]] == up[[1988, 2016]]).all()  # medal table
    by_sport = won.groupby(["sport", "year"]).size().unstack(fill_value=0)

    facts = {
        "medals_by_games": {
            int(y): {
                **{n: int(t.loc[y, n]) for n in UP + DOWN},
                "two": int(up[y]),
                "three": int(down[y]),
            }
            for y in t.index
        },
        "games_where_the_two_led": [int(y) for y in t.index if up[y] > down[y]],
        "other_former_communist_1988_2024": {
            k: [int(t.reindex(columns=v, fill_value=0).loc[y].sum()) for y in (1988, 2024)]
            for k, v in NEIGHBOURS.items()
        },
        "two_nations_by_sport_1988_2016": {
            s: [int(by_sport.loc[s, y]) for y in (1988, 2016)] for s in SPORTS
        },
        "gymnastics_and_wrestling_medals_recorded_2024": [
            int(by_sport.loc[s, 2024]) for s in ("Gymnastics", "Wrestling")
        ],
        "rowing_crew_medals_recorded_after_2016": int(rowing.medal.notna().sum()),
        "three_sports_total_1988_2016": [int(by_sport.loc[SPORTS, y].sum()) for y in (1988, 2016)],
        "two_nations_athletes_1988_2016": [int(sent[1988]), int(sent[2016])],
        "athletes_change_pct": round(100 * (sent[2016] / sent[1988] - 1)),
        "medals_change_pct_1988_2016": round(100 * (up[2016] / up[1988] - 1)),
        "medals_change_pct_1988_2024": round(100 * (up[2024] / up[1988] - 1)),
        "lowest_total_since_1988": [int(up[up.index >= 1988].idxmin()), int(up[2016])],
        "all_medals_1988_2024": [int(t.loc[y].sum()) for y in (1988, 2024)],
        "share_two_pct_1988_2024": [round(100 * up[y] / t.loc[y].sum(), 1) for y in (1988, 2024)],
        "share_three_pct_1988_2024": [
            round(100 * down[y] / t.loc[y].sum(), 1) for y in (1988, 2024)
        ],
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    ex = alt.X(
        "year:Q",
        scale=alt.Scale(domain=[1952, 2024], nice=False),
        axis=alt.Axis(title=None, values=list(range(1952, 2025, 12)), format="d", grid=False),
    )
    ey = alt.Y(
        "y0:Q",
        scale=alt.Scale(domain=[-180, 80], nice=False),
        axis=alt.Axis(
            title="Medals at each Games",
            values=[-150, -100, -50, 0, 50],
            labelExpr="format(abs(datum.value), 'd')",
        ),
    )
    layers = []
    for side, sign in [(UP, 1), (DOWN, -1)]:
        base = t[side[0]] * 0
        for n in side:
            top = base + t[n]
            d = pd.DataFrame({"year": t.index, "y0": sign * base.values, "y1": sign * top.values})
            color, opacity = FILL[n]
            layers.append(
                alt.Chart(d)
                .mark_area(color=color, opacity=opacity, stroke=ss.WHITE, strokeWidth=1)
                .encode(x=ex, y=ey, y2="y1:Q")
            )
            base = top

    def text(rows, **mark):
        d = pd.DataFrame(rows, columns=["year", "y0", "t"])
        mark = {"align": "left", "baseline": "middle", **mark}
        return alt.Chart(d).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    def bracket(year, y0, y1, color):
        d = pd.DataFrame({"year": [year], "y0": [y0], "y1": [y1]})
        return alt.Chart(d).mark_rule(color=color, strokeWidth=2).encode(x=ex, y=ey, y2="y1:Q")

    u88, d88, u24, d24 = up[1988], down[1988], up[2024], down[2024]
    spine = pd.DataFrame({"y0": [0]})
    layers += [
        alt.Chart(spine).mark_rule(color=ss.WHITE, strokeWidth=4).encode(y=ey),
        bracket(1988, u88, u88 + 6, ss.BLUE),
        bracket(1988, -d88, -108, ss.INK),
        text(
            [(1988, u88 + 12, f"1988: {u88}")],
            fontSize=22,
            fontWeight="bold",
            color=ss.BLUE,
            align="center",
        ),
        text([(1988, -115, f"1988: {d88}")], fontSize=22, fontWeight="bold", align="center"),
        text(
            [(2024, u24 + 9, f"2024: {u24}")],
            fontSize=22,
            fontWeight="bold",
            color=ss.BLUE,
            align="right",
        ),
        text([(2021, -d24 + 2, f"2024: {d24}")], fontSize=22, fontWeight="bold", align="right"),
        text([(1953, 70, "Bulgaria and Romania")], fontSize=18, fontWeight="bold", color=ss.BLUE),
        text([(1953, -92, "Britain, France and Italy")], fontSize=18, fontWeight="bold"),
        text([(1974, 10, "Bulgaria")], fontSize=14, color=ss.WHITE, fontWeight="bold"),
        text([(1996, 25, "Romania")], fontSize=14, align="center", fontWeight="bold"),
        text(
            [(1984, 47, "Bulgaria"), (1984, 40.7, "boycotted"), (1984, 34.4, "in 1984")],
            fontSize=13,
            align="center",
        ),
        bracket(1984, 7, 29, ss.INK),
        text([(2008, -22, "Britain")], fontSize=14, color=ss.WHITE, fontWeight="bold"),
        text([(2008, -71, "France")], fontSize=14, color=ss.WHITE, fontWeight="bold"),
        text([(2008, -107, "Italy")], fontSize=14, fontWeight="bold"),
    ]
    main_view = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)

    px = alt.X("x:Q", scale=alt.Scale(domain=[0, SIDE], nice=False), axis=None)
    py = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)

    def note(rows, **mark):
        d = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "fontSize": 14, **mark}
        return alt.Chart(d).mark_text(**mark).encode(x=px, y=py, text="t:N")

    def table(top, years, rows):
        c1, c2 = SIDE - 70, SIDE
        body = [(0, top + 26 * (i + 1), k) for i, k in enumerate(rows)]
        nums = [
            (c, top + 26 * (i + 1), str(v[j]))
            for i, v in enumerate(rows.values())
            for j, c in enumerate((c1, c2))
        ]
        return [
            note([(c1, top, years[0]), (c2, top, years[1])], color=ss.SLATE, align="right"),
            note(body),
            note(nums, align="right", fontWeight="bold"),
        ]

    a88, a16 = facts["two_nations_athletes_1988_2016"]
    side = [
        note([(0, 40, "Smaller teams are only part of it")], fontSize=16, fontWeight="bold"),
        note(
            [
                (0, 66, "From 1988 to 2016 the two nations sent"),
                (0, 86, f"{-facts['athletes_change_pct']}% fewer athletes ({a88} to {a16})"),
                (
                    0,
                    106,
                    f"but won {-facts['medals_change_pct_1988_2016']}% fewer medals ({u88} to {up[2016]}).",
                ),
                (0, 126, "2016 was the low since 1988. By 2024 the"),
                (
                    0,
                    146,
                    f"medal fall was {-facts['medals_change_pct_1988_2024']}% ({u88} to {u24}).",
                ),
            ],
            color=ss.SLATE,
        ),
        note([(0, 206, "Their top sports faltered in 2016")], fontSize=16, fontWeight="bold"),
        *table(234, ("1988", "2016"), facts["two_nations_by_sport_1988_2016"]),
        note(
            [
                (0, 340, "Rowing crew medals after 2016 are missing"),
                (0, 357, "from the athlete data, so 2024 is not shown."),
            ],
            fontSize=12,
            color=ss.SLATE,
        ),
        note([(0, 417, "Not every communist state sank")], fontSize=16, fontWeight="bold"),
        *table(445, ("1988", "2024"), facts["other_former_communist_1988_2024"]),
        note([(0, 575, "* 2024: the countries that succeeded it")], fontSize=12, color=ss.SLATE),
    ]
    side_view = alt.layer(*side).properties(width=SIDE, height=HEIGHT)

    s2, s3 = facts["share_two_pct_1988_2024"], facts["share_three_pct_1988_2024"]
    a, b = facts["all_medals_1988_2024"]
    chart = ss.finish(
        alt.hconcat(main_view, side_view, spacing=50),
        title=[
            "In 1988 Bulgaria and Romania won more Olympic medals than",
            f"Britain, France and Italy combined. By 2024 it was {u24} to {d24}",
        ],
        subtitle=[
            "Medals won at each Summer Games, 1952-2024. Band thickness is the number of medals, "
            "on the same scale above and below the line.",
        ],
        note=[
            "One medal per event, however many athletes shared it. Bulgaria boycotted the 1984 "
            "Games; Romania went. Many Western nations stayed away in 1980.",
            f"The Games grew from {a:,} medals in 1988 to {b:,} in 2024. As a share of all medals, "
            f"the two went from {s2[0]}% to {s2[1]}% and the three from {s3[0]}% to {s3[1]}%.",
            "France hosted in 2024 and Britain in 2012. Team size and sports stop at 2016: after "
            "that, many team entries in the athlete data lack a nation or a medal.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
