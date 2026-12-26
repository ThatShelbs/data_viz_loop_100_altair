"""Round 083: how many countries it takes to hold a majority of Summer Olympic golds."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H = 1500, 625
BASE = 390  # y of the flat side of both half-circles
INNER, STEP = 130, 21  # radius of the first row of seats, distance between rows
PANELS = {1988: {"cx": 393, "title_x": 0, "rows": 8}, 2024: {"cx": 1170, "title_x": 760, "rows": 9}}
SHORT = {
    "URS": "Soviet Union",
    "GDR": "East Germany",
    "USA": "United States",
    "CHN": "China",
    "JPN": "Japan",
    "AUS": "Australia",
    "FRA": "France",
    "NED": "Netherlands",
    "GBR": "Great Britain",
    "KOR": "South Korea",
}
# Countries that split up or united since 1960, each counted as one throughout.
REUNITED = {
    "Soviet Union": "URS EUN RUS ROC UKR BLR KAZ UZB GEO ARM AZE LTU LAT EST MDA KGZ TJK TKM AIN",
    "Germany": "GER FRG GDR EUA",
    "Czechoslovakia": "TCH CZE SVK",
    "Yugoslavia": "YUG SCG SRB CRO SLO MNE BIH MKD KOS",
}
LIFT = {"NED": 6, "GBR": 30}
MERGE = {code: name for name, codes in REUNITED.items() for code in codes.split()}


def majority(golds: pd.Series) -> int:
    """Smallest number of nations whose golds add up to more than half."""
    ranked = golds.sort_values(ascending=False).cumsum()
    return int((ranked * 2 <= golds.sum()).sum()) + 1


def seats(total: int, rows: int, cx: float) -> pd.DataFrame:
    """Seat positions, ordered by angle from the left end of the half-circle to the right."""
    radii = INNER + STEP * np.arange(rows)
    exact = total * radii / radii.sum()
    counts = np.floor(exact).astype(int)
    counts[np.argsort(-(exact - counts), kind="stable")[: total - counts.sum()]] += 1
    out = [(np.pi * i / (n - 1), r) for r, n in zip(radii, counts) for i in range(n)]
    df = pd.DataFrame(out, columns=["angle", "r"]).sort_values(["angle", "r"], ignore_index=True)
    return df.assign(x=cx - df.r * np.cos(df.angle), y=BASE - df.r * np.sin(df.angle))


medals = pd.read_parquet("data/medal_table.parquet")
medals = medals[(medals.season == "Summer") & (medals.year >= 1960)]
any_medal = medals  # also used for a check on all medals, reported in facts.json
medals = medals[medals.gold > 0]

table = []
for year, games in medals.groupby("year"):
    golds = games.set_index("noc")["gold"].astype(int)
    merged = games.groupby(games.noc.replace(MERGE))["gold"].sum().astype(int)
    table.append(
        {
            "year": int(year),
            "golds": int(golds.sum()),
            "needed": majority(golds),
            "needed_reunited": majority(merged),
            "top_three_share_pct": round(100 * golds.nlargest(3).sum() / golds.sum(), 1),
            "needed_all_medals": majority(
                any_medal[any_medal.year == year].set_index("noc")["total"].astype(int)
            ),
        }
    )
table = pd.DataFrame(table)

seat_rows, texts, leaders, facts_panels = [], [], [], {}


def text(x, y, s, size=13, color=ss.SLATE, weight="normal", align="left"):
    texts.append(dict(x=x, y=y, s=s, size=size, color=color, weight=weight, align=align))


for year, p in PANELS.items():
    cx = p["cx"]
    golds = medals[medals.year == year].set_index("noc")["gold"].astype(int)
    golds = golds.sort_values(ascending=False, kind="stable")
    if year == 2024:  # United States and China are level on 40 golds; list the US first
        golds = pd.concat([golds[["USA", "CHN"]], golds.drop(["USA", "CHN"])])
    total, k = int(golds.sum()), majority(golds)
    bloc = golds.iloc[:k]
    seat = seats(total, p["rows"], cx)
    owner = np.repeat(np.arange(len(golds)), golds.to_numpy())
    seat["kind"] = np.where(owner >= k, "other", np.where(owner % 2 == 0, "a", "b"))
    seat_rows.append(seat)
    outer = INNER + STEP * (p["rows"] - 1)
    start = 0
    for noc, n in bloc.items():
        mid = np.pi * (start + n / 2) / total
        start += int(n)
        x, y = cx - (outer + 18) * np.cos(mid), BASE - (outer + 18) * np.sin(mid)
        align = "right"
        if noc in LIFT and year == 2024:  # crowded near the top: lift the label on a thin leader
            rim = cx - outer * np.cos(mid)
            y = BASE - outer - 18 - LIFT[noc]
            leaders.append({"x": rim, "y": y - 7, "y2": BASE - outer * np.sin(mid) - 11})
            x = rim - 6
        elif mid > np.pi / 2:  # just past the halfway line
            x, align = cx + 10, "left"
        text(x, y, f"{SHORT[noc]} {n}", 13, ss.INK, "bold", align)
    held = int(bloc.sum())
    text(cx, BASE - 62, str(k), 60, ss.BLUE, "bold", "center")
    text(cx, BASE - 21, "countries", 15, ss.BLUE, "bold", "center")
    text(cx, BASE - 1, f"{held} of {total} golds", 14, ss.SLATE, "normal", "center")
    text(cx + outer * 0.72 + 14, BASE - outer * 0.72 - 24, "Everyone else", 13, ss.SLATE, "bold")
    text(cx + outer * 0.72 + 14, BASE - outer * 0.72 - 6, f"{total - held} golds", 13)
    text(p["title_x"], 14, f"{'Seoul' if year == 1988 else 'Paris'} {year}", 20, ss.INK, "bold")
    text(cx + 8, BASE - outer - 52, "Halfway line", 12, ss.INK, "normal")
    p["outer"] = outer
    facts_panels[str(year)] = {
        "golds": total,
        "countries_needed": k,
        "bloc_golds": held,
        "other_golds": total - held,
        "golds_of_one_country_fewer": int(bloc.iloc[:-1].sum()),
        "bloc": {SHORT[noc]: int(n) for noc, n in bloc.items()},
        "top_three_share_pct": round(100 * golds.iloc[:3].sum() / total, 1),
    }

# Aligned table: every Summer Games since 1960
TX0, TDX, TY = 325, 71.5, 505
text(0, TY, "Every Summer Games since 1960", 13, ss.INK, "bold")
text(0, TY + 38, "Countries needed for a majority of golds", 13, ss.BLUE, "bold")
text(0, TY + 76, "Counting split or united countries as one", 13)
bands = []
for i, row in table.iterrows():
    x = TX0 + TDX * i
    key = row.year in PANELS
    text(
        x,
        TY,
        str(int(row.year)),
        13,
        ss.INK if key else ss.SLATE,
        "bold" if key else "normal",
        "center",
    )
    text(x, TY + 38, str(int(row.needed)), 24 if key else 19, ss.BLUE, "bold", "center")
    text(
        x,
        TY + 76,
        str(int(row.needed_reunited)),
        16,
        ss.SLATE,
        "bold" if key else "normal",
        "center",
    )
    if key:
        bands.append({"x": x - 28, "x2": x + 28, "y": TY - 20, "y2": TY + 98})

early, late = table[table.year <= 1992].needed, table[table.year >= 1996].needed
spans = []
for lo, hi, label in [
    (0, len(early) - 1, f"1960-1992: {early.min()} to {early.max()} countries"),
    (len(early), len(table) - 1, f"1996-2024: {late.min()} to {late.max()} countries"),
]:
    spans.append({"x": TX0 + TDX * lo - 28, "x2": TX0 + TDX * hi + 28, "y": TY - 30})
    text(TX0 + TDX * lo - 28, TY - 44, label, 14, ss.INK, "bold")

ss.enable()
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)

band = (
    alt.Chart(pd.DataFrame(bands))
    .mark_rect(color=ss.MIST, opacity=0.6)
    .encode(X, Y, x2="x2", y2="y2")
)
seat_df = pd.concat(seat_rows)
lines = pd.DataFrame(
    [{"x": p["cx"], "y": BASE - p["outer"] - 60, "y2": BASE - INNER + 16} for p in PANELS.values()]
)
layers = [
    band,
    alt.Chart(lines).mark_rule(color=ss.INK, strokeWidth=2).encode(X, Y, y2="y2"),
    alt.Chart(pd.DataFrame(leaders)).mark_rule(color=ss.SLATE, strokeWidth=1).encode(X, Y, y2="y2"),
    alt.Chart(pd.DataFrame(spans)).mark_rule(color=ss.SLATE, strokeWidth=1).encode(X, Y, x2="x2"),
]
for kind, color, opacity in [("other", ss.SLATE, 0.25), ("a", ss.BLUE, 1), ("b", ss.SKY, 1)]:
    layers.append(
        alt.Chart(seat_df[seat_df.kind == kind])
        .mark_circle(size=215, color=color, opacity=opacity)
        .encode(X, Y)
    )
words = pd.DataFrame(texts)
for (size, color, weight, align), g in words.groupby(["size", "color", "weight", "align"]):
    layers.append(
        alt.Chart(g)
        .mark_text(size=size, color=color, fontWeight=weight, align=align, baseline="middle")
        .encode(X, Y, text="s:N")
    )

facts = {
    "panels": facts_panels,
    "by_games": table.to_dict("records"),
    "min_needed_1960_1992": int(early.min()),
    "max_needed_1960_1992": int(early.max()),
    "min_needed_1996_2024": int(late.min()),
    "max_needed_1996_2024": int(late.max()),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

words_for = {3: "three", 8: "eight"}
k88, k24 = (facts_panels[y]["countries_needed"] for y in ("1988", "2024"))
chart = ss.finish(
    alt.layer(*layers).properties(width=W, height=H),
    title=f"In 1988, {words_for[k88]} countries won most of the Olympic golds; in 2024 it took {words_for[k24]}",
    subtitle=[
        "Each dot is one gold medal at the Summer Games, seated like a parliament with the biggest winners from the left.",
        "Blue shades: the fewest countries that together hold more than half of the golds.",
    ],
    note=[
        "Golds as recorded in the medal table, one per winning team or athlete; shared golds count for each winner. Boycotts thinned the field in 1976, 1980 and 1984. Russia had no team in 2024.",
        "Last row: the former Soviet states (with the 2024 neutral athletes), the former Yugoslavia, the former Czechoslovakia, and East and West Germany each count as one country throughout.",
    ],
)
ss.save(chart, HERE)
