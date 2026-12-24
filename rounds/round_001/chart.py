"""Women's individual Olympic swimming medals as age-numbered tiles, adults above, teenagers below."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

OUT = Path(__file__).parent
SLOT, UNIT = 38, 14  # pixels per Games column and per medal tile
GUTTER = 1.0  # half-height, in tiles, of the central band that holds the years
LEFT = 4.7  # columns of left margin for the row labels
CANCELLED = (1916, 1940, 1944)
KEY = (1972, 2024)  # the two Games the title compares, drawn at full strength
FADE = 0.5  # tile opacity for every other Games

# ---------------------------------------------------------------- data
raw = pd.read_parquet("data/olympics.parquet").drop_duplicates()
first_games = raw[raw.season == "Summer"].groupby("id").year.min()
pool = raw[
    (raw.season == "Summer")
    & (raw.sport == "Swimming")
    & ~raw.event.str.contains("Relay|Open Water|Marathon")
]


def summarise(sex: str) -> pd.DataFrame:
    """Per Games: medals, teenage medals, and teenagers' share of swimmers of known age."""
    d = pool[pool.sex == sex]
    won = d[d.medal.notna()]
    swimmers = d.dropna(subset=["age"]).drop_duplicates(["id", "year"])
    return pd.DataFrame(
        {
            "medals": won.groupby("year").size(),
            "teen": (won.age < 20).groupby(won.year).sum().astype(int),
            "swimmers": swimmers.groupby("year").size(),
            "teen_swimmers": (swimmers.age < 20).groupby(swimmers.year).sum().astype(int),
        }
    ).assign(
        adult=lambda t: t.medals - t.teen,
        medal_share=lambda t: 100 * t.teen / t.medals,
        swimmer_share=lambda t: 100 * t.teen_swimmers / t.swimmers,
    )


games, men = summarise("F"), summarise("M")
medals = pool[(pool.sex == "F") & pool.medal.notna()].copy()
assert medals.age.notna().all()
medals["teen"] = medals.age < 20
medals["returning"] = medals.year > medals.id.map(first_games)

# ---------------------------------------------------------------- layout: one tile per medal
slots = {year: i for i, year in enumerate(range(1912, 2025, 4))}
medals = medals.sort_values(["year", "age", "id", "event"])
up = medals[~medals.teen].copy()
up["y"] = GUTTER + up.groupby("year").cumcount()
down = medals[medals.teen].copy()
down["y"] = -GUTTER - 1 - down.groupby("year").cumcount(ascending=False)
tiles = pd.concat([up, down])
tiles["x"] = tiles.year.map(slots)
tiles = tiles.assign(
    x0=tiles.x - 0.45,
    x1=tiles.x + 0.45,
    y0=tiles.y + 0.05,
    y1=tiles.y + 0.95,
    ym=tiles.y + 0.5,
    age=tiles.age.astype(int),
    key=tiles.year.isin(KEY),
)[["x", "x0", "x1", "y0", "y1", "ym", "age", "teen", "key"]]

per_games = games.reset_index()
per_games["x"] = per_games.year.map(slots)
per_games["top"] = GUTTER + per_games.adult + 0.75
per_games["bottom"] = -GUTTER - per_games.teen - 0.8
labels = [
    {"x": x, "y": 0, "text": f"{y}*" if y == 2020 else str(y), "gone": y in CANCELLED}
    for y, x in slots.items()
]

ROW_1 = -GUTTER - games.teen.max() - 5.0
ROW_2 = ROW_1 - 1.7
Y_DOMAIN = [ROW_2 - 0.9, GUTTER + games.adult.max() + 1.6]
X_DOMAIN = [-LEFT, len(slots) - 0.5]
X = alt.X("x:Q", scale=alt.Scale(domain=X_DOMAIN, nice=False), axis=None)


def y_enc(field="y"):
    return alt.Y(f"{field}:Q", scale=alt.Scale(domain=Y_DOMAIN, nice=False), axis=None)


def text(rows, **mark):
    """Text layer from rows of x, y, text."""
    return (
        alt.Chart(pd.DataFrame(rows))
        .mark_text(**{"baseline": "middle", **mark})
        .encode(x=X, y=y_enc(), text="text:N")
    )


def note(x, y, head, body, color):
    """Bold headline lines with plain lines under them."""
    head = [head] if isinstance(head, str) else head
    bold = [{"x": x, "y": y - 1.4 * i, "text": t} for i, t in enumerate(head)]
    top = bold[-1]["y"] - 0.15
    plain = [{"x": x, "y": top - 1.3 * (i + 1), "text": t} for i, t in enumerate(body)]
    return alt.layer(
        text(bold, align="left", fontSize=16, fontWeight="bold", color=color),
        text(plain, align="left", fontSize=13, color=ss.SLATE),
    )


# ---------------------------------------------------------------- facts
g, m = games, men
back = medals.groupby("year").returning.sum()
plus_one = int((medals[medals.year == 2020].age + 1 < 20).sum())
no_gdr = medals[(medals.year == 1976) & (medals.noc != "GDR")]
facts = {
    "medals_total": len(medals),
    **{
        f"{k}_{y}": int(g.loc[y, k])
        for y in (1972, 1992, 1996, 2024)
        for k in ("medals", "teen", "adult")
    },
    **{
        f"teen_{k}_pct_{y}": round(g.loc[y, k])
        for y in (1972, 1992, 1996, 2020, 2024)
        for k in ("medal_share", "swimmer_share")
    },
    "returning_medals_1972": int(back[1972]),
    "returning_medals_2024_at_least": int(back[2024]),
    "teen_medals_2020_as_recorded": int(g.loc[2020, "teen"]),
    "teen_medals_2020_if_one_year_older": plus_one,
    "medals_2020": int(g.loc[2020, "medals"]),
    "distinct_teen_medallists_1972": int(medals[(medals.year == 1972) & medals.teen].id.nunique()),
    "distinct_teen_medallists_2024": int(medals[(medals.year == 2024) & medals.teen].id.nunique()),
    "teen_medal_pct_1976": round(g.loc[1976, "medal_share"]),
    "teen_medal_pct_1976_without_east_germany": round(100 * no_gdr.teen.mean()),
    "min_teen_medal_share_pct_1956_1980": round(g.loc[1956:1980, "medal_share"].min(), 1),
    "men_teen_medals_1972": int(m.loc[1972, "teen"]),
    "men_medals_1972": int(m.loc[1972, "medals"]),
    "men_teen_medals_2024": int(m.loc[2024, "teen"]),
    "men_medals_2024": int(m.loc[2024, "medals"]),
    "women_swimmers_age_unknown": int(
        pool[(pool.sex == "F") & pool.age.isna()].drop_duplicates(["id", "year"]).shape[0]
    ),
    "by_games": {
        str(y): {
            "medals": int(r.medals),
            "teen_medals": int(r.teen),
            "teen_medal_share_pct": round(r.medal_share, 1),
            "teen_swimmer_share_pct": round(r.swimmer_share, 1),
        }
        for y, r in g.iterrows()
    },
}
(OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- chart
TEEN, ADULT = ss.PINE, ss.MINT
tile_base = alt.Chart(tiles)
fill = alt.Color("teen:N", scale=alt.Scale(domain=[True, False], range=[TEEN, ADULT]), legend=None)
ink = alt.condition("datum.teen && datum.key", alt.value(ss.WHITE), alt.value(ss.INK))
rects = tile_base.mark_rect().encode(
    x=alt.X("x0:Q", scale=alt.Scale(domain=X_DOMAIN, nice=False), axis=None),
    x2="x1:Q",
    y=y_enc("y0"),
    y2="y1:Q",
    color=fill,
    opacity=alt.condition("datum.key", alt.value(1), alt.value(FADE)),
)
ages = tile_base.mark_text(fontSize=11, baseline="middle", dy=0.5).encode(
    x=X, y=y_enc("ym"), text="age:Q", color=ink
)

counts = alt.Chart(per_games)
top_n = counts.mark_text(fontSize=14, fontWeight="bold", color=ss.INK, baseline="middle").encode(
    x=X, y=y_enc("top"), text="adult:Q"
)
bottom_n = counts.mark_text(fontSize=14, fontWeight="bold", color=TEEN, baseline="middle").encode(
    x=X, y=y_enc("bottom"), text="teen:Q"
)
shares = [
    counts.transform_calculate(y=str(row))
    .mark_text(baseline="middle", **style)
    .encode(x=X, y=y_enc(), text=alt.Text(f"{field}:Q", format=".0f"))
    for row, field, style in (
        (ROW_1, "medal_share", {"fontSize": 13, "fontWeight": "bold", "color": TEEN}),
        (ROW_2, "swimmer_share", {"fontSize": 13, "color": ss.SLATE}),
    )
]
leaders = (
    alt.Chart(
        pd.DataFrame(
            [
                {"x": 19.1, "x2": slots[2024] - 0.5, "y": GUTTER + 36},
                {"x": slots[1972] + 0.5, "x2": 17.8, "y": -GUTTER - 30.65},
            ]
        )
    )
    .mark_rule(color=ss.SLATE)
    .encode(x=X, x2="x2:Q", y=y_enc())
)
band = alt.Chart(pd.DataFrame([{"y": ROW_1 + 1.1}])).mark_rule(color=ss.MIST).encode(y=y_enc())

f = facts
chart = alt.layer(
    band,
    leaders,
    rects,
    ages,
    top_n,
    bottom_n,
    *shares,
    text([r for r in labels if not r["gone"]], fontSize=13, fontWeight="bold", color=ss.INK),
    text([r for r in labels if r["gone"]], fontSize=12, color=ss.SLATE),
    text(
        [
            {"x": r["x"], "y": y, "text": word}
            for r in labels
            if r["gone"]
            for y, word in ((-GUTTER - 0.1, "no"), (-GUTTER - 1.0, "Games"))
        ],
        fontSize=11,
        color=ss.SLATE,
    ),
    text(
        [{"x": -LEFT, "y": GUTTER + 1.9, "text": "Won by adults"}],
        align="left",
        fontSize=16,
        fontWeight="bold",
        color=ss.INK,
    ),
    text(
        [{"x": -LEFT, "y": GUTTER + 0.5, "text": "aged 20 or over"}],
        align="left",
        fontSize=13,
        color=ss.SLATE,
    ),
    text(
        [{"x": -LEFT, "y": -GUTTER - 0.5, "text": "Won by teenagers"}],
        align="left",
        fontSize=16,
        fontWeight="bold",
        color=TEEN,
    ),
    text(
        [{"x": -LEFT, "y": -GUTTER - 1.9, "text": "aged 19 or under"}],
        align="left",
        fontSize=13,
        color=ss.SLATE,
    ),
    text(
        [{"x": -LEFT, "y": ROW_1, "text": "Teenagers' % of medals"}],
        align="left",
        fontSize=13,
        fontWeight="bold",
        color=TEEN,
    ),
    text(
        [{"x": -LEFT, "y": ROW_2, "text": "Teenagers' % of swimmers"}],
        align="left",
        fontSize=13,
        color=ss.SLATE,
    ),
    note(
        13.7,
        GUTTER + 36,
        f"2024: adults win {f['adult_2024']} of {f['medals_2024']}",
        [
            f"At least {f['returning_medals_2024_at_least']} of the {f['medals_2024']} medals went to women",
            "who had been to an earlier Summer Games.",
            f"In 1972 it was {f['returning_medals_1972']} of {f['medals_1972']}.",
        ],
        ss.INK,
    ),
    note(
        18,
        -GUTTER - 30.65,
        f"1972: teenagers win {f['teen_1972']} of {f['medals_1972']}",
        [
            f"They were {f['teen_swimmer_share_pct_1972']}% of the swimmers, so",
            "they won about their share.",
        ],
        TEEN,
    ),
    note(
        20.7,
        -GUTTER - 15.5,
        ["1992 to 1996: teenage medals", f"fall from {f['teen_1992']} to {f['teen_1996']}"],
        [
            f"Teenagers were {f['teen_swimmer_share_pct_1996']}% of the 1996 swimmers:",
            "they kept qualifying but won far less often.",
        ],
        TEEN,
    ),
).properties(width=SLOT * (X_DOMAIN[1] - X_DOMAIN[0]), height=UNIT * (Y_DOMAIN[1] - Y_DOMAIN[0]))

ss.enable()
chart = ss.finish(
    chart,
    title=(
        f"In 1972 teenagers won {f['teen_1972']} of {f['medals_1972']} individual medals in women's swimming. "
        f"In 2024 they won {f['teen_2024']} of {f['medals_2024']}"
    ),
    subtitle=[
        "Every medal in women's individual pool events at the Olympics, 1912 to 2024. "
        "Each tile is one medal; the number is the winner's age.",
    ],
    note=[
        "Relays and open water excluded. A swimmer who won several medals has a tile for each. "
        "Percentages of swimmers count each entrant once per Games and leave out "
        f"{f['women_swimmers_age_unknown']} of unknown age.",
        "* Tokyo 2020 was swum in 2021, but the data gives ages for 2020: adding a year would cut its "
        f"teenage medals from {f['teen_medals_2020_as_recorded']} to {plus_one}. "
        "Returning medallists in 2024 are a minimum, because some athlete IDs changed after 2016.",
    ],
)
ss.save(chart, OUT)
