"""Circular calendar of every Summer and Winter Games since 1924."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
R0, PX_PER_YEAR = 80, 3.2
R_EDGE = 416
SOLID, PALE = 1.0, 0.38
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
X = alt.X("x:Q", scale=alt.Scale(domain=[-450, 850], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[450, -450], nice=False), axis=None)


def radius(year):
    return R0 + (year - 1924) * PX_PER_YEAR


def turn(date):
    """Share of the year gone at the start of that day; 0 = 1 January, at 12 o'clock."""
    first = pd.Timestamp(date.year, 1, 1)
    return (date - first).days / (366 if date.is_leap_year else 365)


def xy(share, r):
    return r * np.sin(2 * np.pi * share), -r * np.cos(2 * np.pi * share)


def arc(start, end, r, n=40):
    x, y = xy(np.linspace(start, end, n), r)
    return pd.DataFrame({"x": x, "y": y, "o": range(n)})


def line(df, **mark):
    return alt.Chart(df).mark_line(**mark).encode(X, Y, order="o:Q", detail="g:N")


def text(rows, **mark):
    """rows: (x, y, text)."""
    df = pd.DataFrame(rows, columns=["x", "y", "t"])
    opts = {"align": "left", "baseline": "middle", "color": ss.INK, "fontSize": 12} | mark
    return alt.Chart(df).mark_text(**opts).encode(X, Y, text="t:N")


def load():
    e = pd.read_parquet("data/editions.parquet")
    # Held Games since 1924; the 1956 Stockholm equestrian events (edition 48) are not a Games.
    e = e[(e.year >= 1924) & e.opening_ceremony.notna() & (e.edition_id != 48)].copy()
    e["start"] = e.opening_ceremony.map(turn)
    e["end"] = (e.closing_ceremony + pd.Timedelta(days=1)).map(turn)  # closing day included
    e["outside"] = (e.opening_ceremony.dt.month < 7) | (e.closing_ceremony.dt.month > 8)
    return e.sort_values("year")


def build_facts(e):
    summer, winter = e[e.season == "Summer"], e[e.season == "Winter"]
    day = {y: summer.set_index("year").opening_ceremony[y].replace(year=2001) for y in (1964, 2020)}
    facts = {"summer_games": len(summer), "winter_games": len(winter)}
    for a, b in [(1924, 1952), (1956, 1988), (1992, 2024)]:
        s = summer[summer.year.between(a, b)]
        facts[f"outside_{a}_{b}"] = int(s.outside.sum())
        facts[f"games_{a}_{b}"] = len(s)
        facts[f"outside_hosts_{a}_{b}"] = [
            f"{r.city_english} {r.year}" for r in s[s.outside].itertuples()
        ]
    gap = (day[1964] - day[2020]).days
    md = "%m-%d"
    late = summer[summer.year >= 2004]
    facts |= {
        "tokyo_1964_opening": day[1964].strftime(md),
        "tokyo_2020_opening": day[2020].strftime(md),
        "tokyo_days_earlier": gap,
        "tokyo_weeks_earlier": round(gap / 7),
        "winter_earliest_opening": winter.opening_ceremony.dt.strftime(md).min(),
        "winter_latest_closing": winter.closing_ceremony.dt.strftime(md).max(),
        "since_2004_games": len(late),
        "since_2004_earliest_opening": late.opening_ceremony.dt.strftime(md).min(),
        "since_2004_latest_closing": late.closing_ceremony.dt.strftime(md).max(),
        "southern_hosts": [
            f"{r.city_english} {r.year}: {r.opening_ceremony:%m-%d} to {r.closing_ceremony:%m-%d}"
            for r in summer[summer.lat < 0].itertuples()
        ],
    }
    return facts


def nice(md):
    d = pd.Timestamp(f"2000-{md}")
    return f"{d.day} {d.month_name()}"


def dial(e):
    month_start = [turn(pd.Timestamp(2001, m, 1)) for m in range(1, 13)] + [1.0]
    jul, sep = month_start[6], month_start[8]
    wedge = pd.concat([arc(jul, sep, R_EDGE), arc(sep, jul, R0 - 14)]).assign(g="w")
    wedge["o"] = range(len(wedge))
    spokes = pd.concat(
        pd.DataFrame({"x": x, "y": y, "o": [0, 1], "g": i})
        for i, s in enumerate(month_start[:12])
        for x, y in [xy(s, np.array([R0 - 14, R_EDGE]))]
    )
    decades = [1924, 1956, 1992, 2024]
    rings = pd.concat(arc(0, 1, radius(y), 200).assign(g=y) for y in decades)
    names = [
        (*xy((a + b) / 2, R_EDGE + 16), m)
        for m, a, b in zip(MONTHS, month_start[:-1], month_start[1:])
    ]
    key = [n for n in names if n[2] in ("Jul", "Aug")]
    layers = [
        line(wedge, filled=True, fill=ss.MIST, stroke=None, opacity=0.75),
        line(rings, color=ss.MIST, strokeWidth=1),
        line(spokes, color=ss.MIST, strokeWidth=1),
        text([n for n in names if n not in key], align="center", color=ss.SLATE, fontSize=13),
        text(key, align="center", fontSize=14, fontWeight="bold"),
    ]
    # Year scale along the empty side of the dial
    scale = [(*xy(0.353, radius(y)), str(y)) for y in decades]
    for halo in (True, False):
        opts = {"stroke": ss.WHITE, "strokeWidth": 5} if halo else {}
        layers.append(text(scale, align="center", color=ss.SLATE, fontSize=11, **opts))

    groups = [
        (e[e.season == "Winter"], ss.SKY, SOLID),
        (e[(e.season == "Summer") & ~e.outside], ss.BLUE, PALE),
        (e[(e.season == "Summer") & e.outside], ss.BLUE, SOLID),
    ]
    for (rows, color, opacity), width in zip(groups, (5, 9, 9)):
        rows = rows[rows.city_english != "Tokyo"]
        df = pd.concat(
            arc(r.start, r.end, radius(r.year)).assign(g=r.games) for r in rows.itertuples()
        )
        layers.append(line(df, color=color, opacity=opacity, strokeWidth=width))
    tokyo = e[e.city_english == "Tokyo"]
    df = pd.concat(
        arc(r.start, r.end, radius(r.year)).assign(g=r.games) for r in tokyo.itertuples()
    )
    layers.append(line(df, color=ss.INK, strokeWidth=9))
    return layers


def dial_labels(e):
    at = e[e.season == "Summer"].set_index("year")

    def spot(year, where, dr):
        """A point beside an arc: where = 0 opening day, 1 closing day; dr = pixels outward."""
        g = at.loc[year]
        return xy(g.start + (g.end - g.start) * where, radius(year) + dr)

    left = [
        (*spot(1956, 0.5, 14), "Melbourne 1956"),
        (*spot(1968, 0.5, 10), "Mexico City 1968"),
        (*spot(1972, 0.72, 11), "Munich 1972"),
        (*spot(2000, 1.1, -5), "Sydney 2000"),
    ]
    right = [(*spot(1960, 0.8, -10), "Rome 1960"), (*spot(1988, 0.75, -10), "Seoul 1988")]
    x, y = spot(2020, 0.09, 0)
    x2, y2 = spot(2020, 0.09, 56)
    leader = pd.DataFrame({"x": [x, x2], "y": [y, y2], "o": [0, 1], "g": 0})
    return [
        text(left, align="right"),
        text(right),
        text([(*spot(1964, 0.5, -10), "Tokyo 1964")], fontWeight="bold", fontSize=13),
        line(leader, color=ss.INK, strokeWidth=1),
        text([(x2 - 5, y2 + 2, "Tokyo 2020")], align="right", fontWeight="bold", fontSize=13),
    ]


def side(f):
    x = 500
    layers = [
        text([(x, -385, "Summer Games whose opening or closing")], fontSize=15, fontWeight="bold"),
        text([(x, -364, "ceremony was outside July and August")], fontSize=15, fontWeight="bold"),
    ]
    eras = [("1924-1952", 1924, 1952), ("1956-1988", 1956, 1988), ("1992-2024", 1992, 2024)]
    notes = [
        "Opening and closing ceremonies|both in July or August",
        "Melbourne, Rome, Tokyo, Mexico City,|Munich, Seoul",
        "Sydney",
    ]
    for i, ((label, a, b), note) in enumerate(zip(eras, notes)):
        y = -315 + 78 * i
        hero = i == 1
        layers += [
            text(
                [(x, y, f"{f[f'outside_{a}_{b}']} of {f[f'games_{a}_{b}']}")],
                fontSize=28,
                fontWeight="bold",
                color=ss.BLUE if hero else ss.SLATE,
            ),
            text([(x + 98, y - 10, label)], fontSize=14, fontWeight="bold"),
            text(
                [(x + 98, y + 9 + 17 * k, s) for k, s in enumerate(note.split("|"))],
                fontSize=12.5,
                color=ss.SLATE,
            ),
        ]
    blocks = [
        (
            -40,
            f"Tokyo: {f['tokyo_weeks_earlier']} weeks earlier",
            ss.INK,
            [
                f"Its first Games opened on {nice(f['tokyo_1964_opening'])}.",
                f"Its second opened on {nice(f['tokyo_2020_opening'])},",
                "in the middle of summer.",
            ],
        ),
        (
            75,
            "Down south, July and August are winter",
            ss.INK,
            [
                "Melbourne and Sydney both opened in spring.",
                "Rio de Janeiro, in the tropics, held its",
                "2016 Games in August.",
            ],
        ),
        (
            190,
            "The Winter Games barely moved",
            ss.INK,
            [
                f"All {f['winter_games']} opened and closed between",
                f"{nice(f['winter_earliest_opening'])} and {nice(f['winter_latest_closing'])}.",
            ],
        ),
    ]
    for y, head, color, lines in blocks:
        layers.append(text([(x, y, head)], fontSize=15, fontWeight="bold", color=color))
        rows = [(x, y + 22 + 18 * k, s) for k, s in enumerate(lines)]
        layers.append(text(rows, fontSize=13, color=ss.SLATE))
    keys = [
        (ss.BLUE, SOLID, "Summer Games, outside July and August"),
        (ss.BLUE, PALE, "Summer Games, within July and August"),
        (ss.INK, SOLID, "Tokyo's Summer Games: 1964 outside, 2020 within"),
        (ss.SKY, SOLID, "Winter Games"),
    ]
    for i, (color, opacity, label) in enumerate(keys):
        y = 310 + 24 * i
        swatch = pd.DataFrame({"x": [x, x + 26], "y": [y, y], "o": [0, 1], "g": 0})
        width = 5 if color == ss.SKY else 9
        layers.append(line(swatch, color=color, opacity=opacity, strokeWidth=width))
        layers.append(text([(x + 36, y, label)], fontSize=13, color=ss.SLATE))
    return layers


def main():
    ss.enable()
    e = load()
    f = build_facts(e)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")
    chart = alt.layer(*dial(e), *dial_labels(e), *side(f)).properties(width=1300, height=900)
    chart = ss.finish(
        chart,
        title=[
            "Six of the nine Summer Olympics in 1956-1988 strayed outside July and August;",
            "only one of nine has since",
        ],
        subtitle=[
            "The circle is one year, read clockwise from January at the top. Each arc is one Games, from opening to closing ceremony.",
            "The earliest Games, in 1924, are nearest the centre; the latest are at the rim. The shaded wedge is July and August.",
        ],
        note=[
            "Starts in 1924, the first year with both Summer and Winter Games. Some earlier Games have no opening or closing date in the data. The three periods were chosen after seeing the dates.",
            "Tokyo 2020 was held in 2021. The 1956 equestrian events, held in Stockholm in June, are left out. The data does not say why dates were chosen.",
            "Counts use ceremony dates only: some Games, especially early ones, held events well before the opening ceremony.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
