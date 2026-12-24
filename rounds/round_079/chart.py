"""Pies sized by total: artists among Summer Olympic competitors, 1924-1948."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
GAMES = {1924: "Paris", 1928: "Amsterdam", 1932: "Los Angeles", 1936: "Berlin", 1948: "London"}
KEY = 1932
WIDTH, HEIGHT = 1300, 818
MAX_RADIUS = 120
COLUMN = 260
ROW_Y = {"All": 192, "Europe": 628}
HEAD_Y = {"All": 50, "Europe": 508}


def count(d):
    artists = set(d.loc[d.sport == "Art Competitions", "id"])
    everyone = set(d["id"])
    sport = set(d.loc[d.sport != "Art Competitions", "id"])
    return {
        "competitors": len(everyone),
        "artists": len(artists),
        "athletes": len(everyone - artists),
        "in_both": len(artists & sport),
        "artist_pct": round(100 * len(artists) / len(everyone), 1),
    }


def main():
    ss.enable()
    o = pd.read_parquet("data/olympics.parquet", columns=["id", "noc", "year", "season", "sport"])
    o = o[(o.season == "Summer") & o.year.between(1912, 1948)]
    noc = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False)
    o["continent"] = o.noc.map(noc.set_index("noc").continent)
    everyone = {int(y): count(d) for y, d in o.groupby("year")}
    europe = {int(y): count(d) for y, d in o[o.continent == "Europe"].groupby("year")}

    biggest = max(everyone[y]["competitors"] for y in GAMES)
    rows = []
    for group, table in (("All", everyone), ("Europe", europe)):
        for i, (year, city) in enumerate(GAMES.items()):
            c = table[year]
            rows.append(
                {
                    "group": group,
                    "x": COLUMN * (i + 0.5),
                    "y": ROW_Y[group],
                    "r": MAX_RADIUS * np.sqrt(c["competitors"] / biggest),
                    "turn": 2 * np.pi * c["artists"] / c["competitors"],
                    "key": year == KEY,
                    "head": f"{city} {year}",
                    "pct": f"{100 * c['artists'] / c['competitors']:.0f}%",
                    "artists": f"{c['artists']:,} artists",
                    "athletes": f"{c['athletes']:,} athletes",
                }
            )
    pies = pd.DataFrame(rows).assign(zero=0.0, full=2 * np.pi)

    d32 = o[o.year == KEY]
    nations_art = set(d32.loc[d32.sport == "Art Competitions", "noc"])
    nations_sport = set(d32.loc[d32.sport != "Art Competitions", "noc"])
    a28, a32 = europe[1928], europe[1932]
    fall = 100 * (1 - a32["athletes"] / a28["athletes"])
    belgium = count(d32[d32.noc == "BEL"])
    # What the share would have been had Europe sent as many athletes as in 1928
    extra = a28["athletes"] - a32["athletes"]
    share_if = 100 * everyone[KEY]["artists"] / (everyone[KEY]["competitors"] + extra)
    facts = {
        "all": everyone,
        "europe": europe,
        "headline_artist_pct_1932": round(everyone[KEY]["artist_pct"]),
        "europe_athletes_fall_pct_1928_1932": round(fall),
        "europe_artists_1928": a28["artists"],
        "europe_artists_1932": a32["artists"],
        "artist_pct_1932_if_europe_sent_1928_athletes": round(share_if, 1),
        "nations_with_artists_but_no_athletes_1932": len(nations_art - nations_sport),
        "belgium_1932": belgium,
        "non_europe_artists_1928": everyone[1928]["artists"] - a28["artists"],
        "non_europe_artists_1932": everyone[1932]["artists"] - a32["artists"],
        "usa_artists_1928": count(o[(o.year == 1928) & (o.noc == "USA")])["artists"],
        "usa_artists_1932": count(d32[d32.noc == "USA"])["artists"],
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")

    x = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)

    def slices(start, end, color, strong, faint):
        return (
            alt.Chart(pies)
            .mark_arc(color=color, stroke=ss.WHITE, strokeWidth=1.5)
            .encode(
                x=x,
                y=y,
                theta=alt.Theta(f"{start}:Q", scale=None),
                theta2=f"{end}:Q",
                radius=alt.Radius("r:Q", scale=None),
                opacity=alt.condition("datum.key", alt.value(strong), alt.value(faint)),
            )
        )

    def label(data, field, dy=0, **mark):
        return (
            alt.Chart(data).mark_text(dy=dy, **mark).encode(x=x, y=y, text=alt.Text(f"{field}:N"))
        )

    layers = [
        alt.Chart(pd.DataFrame({"x": [2 * COLUMN], "x2": [3 * COLUMN], "y": [32], "y2": [HEIGHT]}))
        .mark_rect(color=ss.CLOUD)
        .encode(x=x, x2="x2", y=y, y2="y2"),
        slices("turn", "full", ss.SLATE, 0.4, 0.22),
        slices("zero", "turn", ss.BLUE, 1, 0.55),
    ]
    for is_key in (True, False):
        part = pies[pies.key == is_key]
        tone = ss.BLUE if is_key else ss.SLATE
        layers += [
            label(
                part.assign(y=part.group.map(HEAD_Y)),
                "head",
                fontSize=15,
                fontWeight="bold",
                color=ss.INK,
            ),
            label(
                part.assign(y=part.y + np.where(part.group == "All", 146, 128)),
                "pct",
                fontSize=32 if is_key else 22,
                fontWeight="bold",
                color=tone,
            ),
            label(
                part.assign(y=part.y + np.where(part.group == "All", 173, 155)),
                "artists",
                fontSize=14,
                fontWeight="bold",
                color=tone,
            ),
            label(
                part.assign(y=part.y + np.where(part.group == "All", 192, 174)),
                "athletes",
                fontSize=14,
                color=ss.SLATE,
            ),
        ]
    heads = pd.DataFrame(
        {
            "x": [0, 0],
            "y": [12, 434],
            "t": ["All competitors", "Competitors from Europe only"],
        }
    )
    reasons = pd.DataFrame(
        {
            "x": [144, 0, 0],
            "y": [12, 457, 476],
            "t": [
                f"In 1932 Europe sent far fewer athletes, and the host, the United States, entered "
                f"{facts['usa_artists_1932']} artists, up from {facts['usa_artists_1928']} in 1928",
                "From 1928 to 1932 the pie shrank but the blue slice did not:",
                f"{fall:.0f}% fewer athletes, {a32['artists'] - a28['artists']} more artists",
            ],
        }
    )
    layers += [
        label(heads, "t", align="left", fontSize=17, fontWeight="bold", color=ss.INK),
        label(reasons, "t", align="left", fontSize=14, color=ss.SLATE),
    ]

    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    both = sum(everyone[g]["in_both"] for g in GAMES)
    chart = ss.finish(
        chart,
        title=f"At the 1932 Olympics, {everyone[KEY]['artist_pct']:.0f}% of competitors were artists",
        subtitle=[
            "Medals were once given for painting, sculpture, architecture, music and literature. "
            "Summer Games, 1924-1948.",
            "Pie area is the number of people who competed; the blue slice is those who entered "
            "the art contests.",
        ],
        note=[
            f"Each person counts once per Games. The {both} people who entered both art and sport "
            "at one Games count as artists.",
            f"Art contests ran from 1912 to 1948. Not drawn: 1912 ({everyone[1912]['artists']} "
            f"artists, {everyone[1912]['artist_pct']:.0f}%) and 1920 "
            f"({everyone[1920]['artists']} artists, under 1%).",
            "Europe follows the Olympic associations, so it includes Turkey. "
            "The data does not record whether artists travelled to the Games.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
