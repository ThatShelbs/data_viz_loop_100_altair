"""Medals won by nations inside and outside the tropics, Summer against Winter, on two maps."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
TROPIC = 23.44
W, H, SCALE = 1140, 526, 212
CX, CY = W / 2 - 20, 291  # pixel position of 0 N, 0 E
RADIUS = 1.12  # bubble radius in px for one medal; radius grows with the square root
NOT_NATIONS = ["Alpinism", "Art Competitions"]


def project(lat, lon):
    """Equal Earth, matching the basemap projection, in pixels."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    m = np.sqrt(3) / 2
    t = np.arcsin(m * np.sin(np.radians(lat)))
    x = np.radians(lon) * np.cos(t)
    x = x / (m * (a1 + 3 * a2 * t**2 + t**6 * (7 * a3 + 9 * a4 * t**2)))
    y = t * (a1 + a2 * t**2 + t**6 * (a3 + a4 * t**2))
    return CX + SCALE * x, CY - SCALE * y


def load():
    geo = pd.read_csv(DATA / "reference" / "noc.csv", dtype={"iso_numeric": str})
    geo = geo.dropna(subset=["lat"]).set_index("noc")
    geo["tropical"] = geo.lat.abs() < TROPIC
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[~o.sport.isin(NOT_NATIONS)].copy()
    # 2018-2026 rows without a nation take it from the same athlete's other rows at those Games
    known = o.dropna(subset=["noc"]).drop_duplicates(["id", "games"])[["id", "games", "noc"]]
    o = o.drop(columns="noc").merge(known, on=["id", "games"], how="left")
    people = o.drop_duplicates(["id", "games"])
    medals = pd.read_parquet(DATA / "medal_table.parquet")
    return geo, people, medals


def nations(season, geo, people, medals):
    won = medals[medals.season == season].groupby("noc").total.sum()
    sent = people[people.season == season].groupby("noc").size()
    d = geo.join(won.rename("medals")).join(sent.rename("sent"))
    d = d[d.medals.notna() | d.sent.notna()].fillna({"medals": 0, "sent": 0})
    d["x"], d["y"] = project(d.lat, d.lon)
    d["size"] = np.pi * RADIUS**2 * d.medals
    return d.reset_index()[["noc", "name", "lat", "tropical", "medals", "sent", "x", "y", "size"]]


def world_map(d, texts, lines):
    sx = alt.Scale(domain=[0, W], nice=False, zero=False)
    sy = alt.Scale(domain=[H, 0], nice=False, zero=False)

    def at(df):
        return alt.Chart(df).encode(
            x=alt.X("x:Q", scale=sx, axis=None), y=alt.Y("y:Q", scale=sy, axis=None)
        )

    top, bottom = project(TROPIC, 0)[1], project(-TROPIC, 0)[1]
    edge = pd.DataFrame({"x": 0, "x2": W, "y": [top], "y2": [bottom]})
    band = at(edge).mark_rect(color=ss.BLUE, opacity=0.09).encode(x2="x2", y2="y2")
    world = json.loads((DATA / "reference" / "world_110m.topo.json").read_text(encoding="utf-8"))
    shapes = world["objects"]["countries"]["geometries"]
    world["objects"]["countries"]["geometries"] = [s for s in shapes if s.get("id") != "010"]
    land = (
        alt.Chart(
            alt.InlineData(world, format=alt.TopoDataFormat(feature="countries", type="topojson"))
        )
        .mark_geoshape(color=ss.SLATE, opacity=0.17, stroke=ss.WHITE, strokeWidth=0.5, clip=True)
        .project(type="equalEarth", scale=SCALE, translate=[CX, CY])
    )
    size = alt.Size("size:Q", scale=None, legend=None)
    # A white outline would swallow the smallest circles, so only larger ones get it
    outline = alt.condition("datum.medals >= 10", alt.value(0.8), alt.value(0))
    d = d.sort_values("medals", ascending=False)
    rest = d[~d.tropical & (d.medals > 0)]
    warm = d[d.tropical & (d.medals > 0)]
    none = d[d.tropical & (d.medals == 0)]
    layers = [
        band,
        land,
        at(rest)
        .mark_circle(color=ss.SLATE, opacity=0.5, stroke=ss.WHITE)
        .encode(size=size, strokeWidth=outline),
        at(none).mark_point(filled=False, stroke=ss.BLUE, strokeWidth=1.3, size=26, opacity=0.9),
        at(warm)
        .mark_circle(color=ss.BLUE, opacity=0.85, stroke=ss.WHITE)
        .encode(size=size, strokeWidth=outline),
    ]
    if len(lines):
        layers.append(at(lines).mark_rule(color=ss.INK, strokeWidth=1).encode(x2="x2", y2="y2"))
        layers.append(
            at(lines.assign(x=lines.cx, y=lines.cy)).mark_point(
                filled=False, stroke=ss.INK, strokeWidth=1.5, size=200, opacity=1
            )
        )
    for (px, weight, color, align), g in texts.groupby(["px", "weight", "color", "align"]):
        layers.append(
            at(g)
            .mark_text(fontSize=px, fontWeight=weight, color=color, align=align, baseline="middle")
            .encode(text="t:N")
        )
    return alt.layer(*layers).properties(width=W, height=H)


def label(x, y, t, px=12, weight="normal", color=ss.INK, align="left"):
    return dict(x=x, y=y, t=t, px=px, weight=weight, color=color, align=align)


def main():
    ss.enable()
    geo, people, medals = load()
    facts, maps, tables = {"tropic_latitude": TROPIC}, [], {}
    for season in ["Summer", "Winter"]:
        d = nations(season, geo, people, medals)
        tables[season] = d
        warm, rest = d[d.tropical], d[~d.tropical]
        total = int(medals[medals.season == season].total.sum())
        facts[season.lower()] = {
            "all_medals": total,
            "tropical_medals": int(warm.medals.sum()),
            "tropical_medal_share_pct": round(100 * warm.medals.sum() / total, 2),
            "tropical_nations": int((warm.sent > 0).sum()),
            "tropical_nations_with_medal": int((warm.medals > 0).sum()),
            "tropical_athlete_appearances": int(warm.sent.sum()),
            "tropical_athlete_share_pct": round(100 * warm.sent.sum() / d.sent.sum(), 2),
            "tropical_medals_per_100": round(100 * warm.medals.sum() / warm.sent.sum(), 2),
            "other_medals_per_100": round(100 * rest.medals.sum() / rest.sent.sum(), 2),
            "medals_tropic_to_35N": int(d[d.lat.between(TROPIC, 35)].medals.sum()),
            "medals_south_of_tropics": int(d[d.lat <= -TROPIC].medals.sum()),
            "top_tropical": warm.nlargest(6, "medals")
            .set_index("name")
            .medals.astype(int)
            .to_dict(),
        }
    s, w = facts["summer"], facts["winter"]
    # Winter medals expected if the tropics had the same shortfall per athlete as in Summer
    gap = s["tropical_medals_per_100"] / s["other_medals_per_100"]
    w["expected_at_other_rate"] = round(
        w["tropical_athlete_appearances"] * w["other_medals_per_100"] / 100, 1
    )
    w["expected_at_summer_gap"] = round(w["expected_at_other_rate"] * gap, 1)
    w["expected_at_tropical_summer_rate"] = round(
        w["tropical_athlete_appearances"] * s["tropical_medals_per_100"] / 100, 1
    )
    facts["summer_rate_ratio"] = round(gap, 2)
    border = ["MEX", "TPE", "BAN", "KSA", "UAE"]
    w["athletes_without_nation_2018_2026"] = int(
        ((people.season == "Winter") & people.noc.isna()).sum()
    )
    facts["border_nations"] = {
        k: int(t[t.noc.isin(border)].medals.sum()) for k, t in tables.items()
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    pos = {k: t.set_index("noc") for k, t in tables.items()}

    def big(season, noc, name, dx=0, dy=0, align="center", color=ss.INK, below=False):
        p = pos[season].loc[noc]
        text = f"{name} {int(p.medals):,}"
        return label(
            p.x + dx, p.y + dy, text, 12, 600 if color == ss.BLUE else "normal", color, align
        )

    left = 14
    usa, china = pos["Summer"].loc["USA"], pos["Summer"].loc["CHN"]
    st = [
        label(0, 12, "Summer Games", 20, "bold"),
        label(left, 262, f"{s['tropical_medals']:,} medals", 24, "bold", ss.BLUE),
        label(left, 284, "won by nations in the tropics,", 13, "normal", ss.INK),
        label(left, 301, f"{s['tropical_medal_share_pct']:.0f}% of all Summer medals", 13),
        label(usa.x, usa.y - 8, "United States", 12, 600, align="center"),
        label(usa.x, usa.y + 8, f"{int(usa.medals):,}", 12, 600, align="center"),
        big("Summer", "CUB", "Cuba", 18, -6, "left", ss.BLUE),
        big("Summer", "BRA", "Brazil", 16, 0, "left", ss.BLUE),
        big("Summer", "KEN", "Kenya", 14, 0, "left", ss.BLUE),
        label(china.x, china.y - 8, "China", 12, 600, align="center"),
        label(china.x, china.y + 8, f"{int(china.medals):,}", 12, 600, align="center"),
        big("Summer", "AUS", "Australia", 0, 38),
    ]
    b = pos["Winter"].loc["BRA"]
    wt = [
        label(0, 12, "Winter Games", 20, "bold"),
        label(left, 262, "1 medal", 24, "bold", ss.BLUE),
        label(left, 284, f"for {w['tropical_nations']} tropical nations, in at least", 13),
        label(left, 301, f"{w['tropical_athlete_appearances']} athlete appearances. At their", 13),
        label(
            left,
            318,
            f"Summer success rate: {w['expected_at_tropical_summer_rate']:.0f} medals",
            13,
        ),
        label(b.x + 54, b.y + 34, "Brazil, 2026", 13, "bold", ss.BLUE),
        label(b.x + 54, b.y + 51, "Tropics' only Winter medal", 12),
        big("Winter", "NOR", "Norway", -26, -8, "right"),
        big("Winter", "USA", "United States", 0, 30),
        big("Winter", "CHN", "China", 0, 20),
        big("Winter", "AUS", "Australia", 0, 16),
    ]
    lead = pd.DataFrame([dict(x=b.x + 7, y=b.y + 4, x2=b.x + 50, y2=b.y + 32, cx=b.x, cy=b.y)])
    band_y = project(TROPIC, 0)[1] + 11
    for t in (st, wt):
        t.append(label(W - 6, band_y, "Tropics", 12, 600, ss.BLUE, "right"))
    maps = [
        world_map(tables["Summer"], pd.DataFrame(st), []),
        world_map(tables["Winter"], pd.DataFrame(wt), lead),
    ]
    chart = ss.finish(
        alt.vconcat(*maps, spacing=8),
        title=f"The tropics have won {s['tropical_medals']:,} Summer Olympic medals but only one Winter medal",
        subtitle=[
            "Medals won by each nation, 1896-2026. Circle area shows medals, on the same scale in both maps.",
            "Blue: nations in the tropics. Blue ring: a tropical nation that competed but never won. Grey: medal winners elsewhere.",
        ],
        note=[
            "A nation is in the tropics if its map label point lies within 23.44 degrees of the equator. One medal per event, IOC convention.",
            "Mexico, Taiwan, Bangladesh, Saudi Arabia and the UAE sit just outside the line; "
            f"they have {facts['border_nations']['Summer']} Summer medals and no Winter medals.",
            "Nations are shown as they competed, on modern borders. Neutral, refugee and mixed teams have no location and are not drawn.",
            "Athletes are counted once per Games. "
            f"{w['athletes_without_nation_2018_2026']} Winter athletes since 2018 have no nation in the data, so tropical entries may be higher.",
            "India's 1924 alpinism prize, given to a mixed team, is left out.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
