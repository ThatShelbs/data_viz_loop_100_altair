"""Ranked bars: men's first names against all women at the 1908 London Olympics."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H = 1180, 600
ZERO, UNIT = 100, 6.6  # pixel where every bar starts, pixels per athlete
ROW, BAR, TOP = 52, 36, 30  # row pitch, bar thickness, centre of the first row
NAMES = 10  # men's names shown
COLS = {"games": 770, "women": 935, "name": 960, "beat": 1170}  # table columns
TABLE_GAMES = {
    1900: "Paris 1900",
    1904: "St. Louis 1904",
    1908: "London 1908",
    1912: "Stockholm 1912",
    1920: "Antwerp 1920",
    2024: "Paris 2024",
}

X = alt.Scale(domain=[0, W], nice=False)
Y = alt.Scale(domain=[H, 0], nice=False)


def first_names(name: pd.Series) -> pd.Series:
    """First word of the name once quoted nicknames and bracketed names are removed."""
    clean = name.str.replace(r'"[^"]*"', "", regex=True).str.replace(r"\([^)]*\)", "", regex=True)
    return clean.str.strip().str.split(r"\s+").str[0]


def text(rows, color=ss.INK, size=15, weight="normal", align="left"):
    """rows: list of (x, y, label) in pixels."""
    return (
        alt.Chart(pd.DataFrame(rows, columns=["x", "y", "label"]))
        .mark_text(align=align, baseline="middle", color=color, fontSize=size, fontWeight=weight)
        .encode(
            x=alt.X("x:Q", scale=X, axis=None), y=alt.Y("y:Q", scale=Y, axis=None), text="label:N"
        )
    )


def rect(frame, color, opacity=1.0):
    return (
        alt.Chart(frame)
        .mark_rect(color=color, opacity=opacity)
        .encode(
            x=alt.X("x1:Q", scale=X, axis=None),
            x2="x2:Q",
            y=alt.Y("y1:Q", scale=Y, axis=None),
            y2="y2:Q",
        )
    )


def main() -> None:
    ss.enable()
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & (d.sport != "Art Competitions") & (d.year != 1906)]
    london = d[(d.year == 1908) & (d.sex == "F")]
    sports = london.drop_duplicates(["id", "sport"]).sport.value_counts()
    d = d.drop_duplicates(["year", "id"]).assign(first=lambda t: first_names(t.name))

    # Every Summer Games: women, the most common men's name, and how many names beat the women
    games = {}
    for year, g in d.groupby("year"):
        women = int((g.sex == "F").sum())
        names = g[g.sex == "M"]["first"].value_counts()
        games[int(year)] = {
            "women": women,
            "men": int((g.sex == "M").sum()),
            "top_name": names.index[0],
            "top_count": int(names.iloc[0]),
            "names_above_women": int((names > women).sum()),
        }
    now = games[1908]
    men = d[(d.year == 1908) & (d.sex == "M")]
    names = men["first"].value_counts()
    top = names.head(NAMES)
    assert names.iloc[NAMES] < top.iloc[-1]  # no tie at the cut
    assert all(v["names_above_women"] == 0 for y, v in games.items() if y >= 1920)
    johns = men[men["first"] == "John"]

    bars = pd.DataFrame({"label": top.index, "n": top.to_numpy(), "women": False})
    bars.loc[len(bars)] = ["All women", now["women"], True]
    bars = bars.sort_values(["n", "label"], ascending=[False, True], ignore_index=True)
    bars["y"] = TOP + ROW * bars.index
    bars["x1"], bars["x2"] = ZERO, ZERO + UNIT * bars.n
    bars["y1"], bars["y2"] = bars.y - BAR / 2, bars.y + BAR / 2
    w = bars[bars.women].iloc[0]
    above = bars[bars.n > now["women"]]
    below = bars[bars.n < now["women"]]

    layers = [
        rect(above, ss.BLUE),
        rect(below, ss.BLUE, 0.3),
        rect(bars[bars.women], ss.PINE),
        text([(ZERO - 12, r.y, r.label) for r in above.itertuples()], weight="bold", align="right"),
        text([(ZERO - 12, r.y, r.label) for r in below.itertuples()], ss.SLATE, align="right"),
        text([(ZERO - 12, w.y, "All women")], ss.PINE, 16, "bold", "right"),
        text([(r.x2 + 10, r.y, str(r.n)) for r in above.itertuples()], ss.BLUE, 18, "bold"),
        text([(r.x2 + 10, r.y, str(r.n)) for r in below.itertuples()], ss.SLATE),
        text([(w.x2 + 10, w.y, str(w.n))], ss.PINE, 18, "bold"),
        text([(w.x2 + 42, w.y - 9, "Every woman, from every nation:")], ss.INK, 13),
        text(
            [
                (
                    w.x2 + 42,
                    w.y + 9,
                    f"{sports['Archery']} archers, {sports['Tennis']} tennis players, "
                    f"{sports['Figure Skating']} skaters, 2 in boats",
                )
            ],
            ss.SLATE,
            13,
        ),
    ]
    assert sports["Sailing"] + sports["Motorboating"] == 2 and sports.sum() == now["women"]

    # Aligned table: the same comparison at other Games
    c = COLS
    row_y = {y: 122 + 38 * i for i, y in enumerate(TABLE_GAMES)}
    band = pd.DataFrame(
        {"x1": [c["games"] - 10], "x2": [W], "y1": [row_y[1908] - 17], "y2": [row_y[1908] + 17]}
    )
    line = pd.DataFrame({"x1": [c["games"]], "x2": [W], "y1": [96], "y2": [97]})
    layers += [
        rect(band, ss.MIST),
        rect(line, ss.SLATE, 0.5),
        text(
            [(c["games"], 20, "Since 1920, no name has outnumbered the women")],
            size=16,
            weight="bold",
        ),
        text([(c["women"], 76, "Women")], ss.PINE, 13, "bold", "right"),
        text([(c["name"], 76, "Top men's name")], ss.BLUE, 13, "bold"),
        text(
            [(c["beat"], 60, "Names above"), (c["beat"], 76, "all women")],
            ss.INK,
            13,
            "bold",
            "right",
        ),
    ]
    for year, label in TABLE_GAMES.items():
        g, y = games[year], row_y[year]
        bold = "bold" if year == 1908 else "normal"
        layers += [
            text([(c["games"], y, label)], size=14, weight=bold),
            text([(c["women"], y, f"{g['women']:,}")], size=14, weight=bold, align="right"),
            text([(c["name"], y, f"{g['top_name']} {g['top_count']}")], size=14, weight=bold),
            text(
                [(c["beat"], y, str(g["names_above_women"] or "None"))],
                size=14,
                weight=bold,
                align="right",
            ),
        ]
    layers += [
        text([(c["games"], 400, "Two women have no first name here")], size=16, weight="bold"),
        text(
            [
                (c["games"], 426, "The records list them only by title:"),
                (c["games"], 446, "Mrs. Norman Robertson and"),
                (c["games"], 466, "Mrs. C. Priestley Foster, both archers."),
            ],
            ss.SLATE,
            14,
        ),
    ]
    mrs = london.drop_duplicates("id")
    mrs = mrs[mrs.name.str.startswith("Mrs.")]
    assert sorted(mrs.name) == ["Mrs. C. Priestley Foster", "Mrs. Norman Robertson"]
    assert set(mrs.sport) == {"Archery"}

    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"At the 1908 Olympics, {now['top_count']} men were named John.",
            f"Only {now['women']} competitors were women",
        ],
        subtitle=[
            f"Athletes at the London 1908 Games by first name: the {NAMES} most common men's names, "
            "and all women together.",
            f"William, Charles and George each outnumbered the women too. "
            f"In all, {now['men']:,} men competed.",
        ],
        note=[
            "Each athlete counts once. First names as recorded, so spellings such as Karl and Carl "
            "are counted separately, and men listed only by initials match no name.",
            f"Britain supplied {int((johns.noc == 'GBR').sum())} of the {len(johns)} Johns and "
            f"{int((london.drop_duplicates('id').noc == 'GBR').sum())} of the {now['women']} women. "
            "Table: Summer Games; no women competed in 1896, and the 1906 Games and Art Competitions "
            "are left out.",
        ],
    )
    ss.save(chart, HERE)

    initials = men["first"].str.fullmatch(r"[A-Z]\.")
    facts = {
        "johns_1908": len(johns),
        "women_1908": now["women"],
        "men_1908": now["men"],
        "ratio_johns_to_women": round(len(johns) / now["women"], 2),
        "john_pct_of_men": round(100 * len(johns) / now["men"], 1),
        "women_pct_of_athletes": round(100 * now["women"] / (now["women"] + now["men"]), 1),
        "top_names_1908": {k: int(v) for k, v in top.items()},
        "women_by_sport_1908": {k: int(v) for k, v in sports.items()},
        "johns_by_noc": {k: int(v) for k, v in johns.noc.value_counts().items()},
        "johns_british": int((johns.noc == "GBR").sum()),
        "women_british": int((london.drop_duplicates("id").noc == "GBR").sum()),
        "women_listed_only_as_mrs": sorted(mrs.name),
        "men_listed_by_initial_1908": int(initials.sum()),
        "karl_plus_carl_1912": int(
            d[(d.year == 1912) & (d.sex == "M")]["first"].isin(["Karl", "Carl"]).sum()
        ),
        "last_summer_games_with_a_name_above_women": max(
            y for y, v in games.items() if v["names_above_women"]
        ),
        "by_games": games,
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
