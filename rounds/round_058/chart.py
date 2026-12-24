"""Track and field against combat sports: which wins each nation more Summer medals, on a map."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
COMBAT = ["Boxing", "Fencing", "Judo", "Taekwondo", "Wrestling"]
FIRST, LAST, MIN_MEDALS = 1996, 2016, 3
W, H, SCALE = 1210, 730, 225
CX, CY = 575, 366  # pixel position of 0 N, 0 E
CLASSES = {
    "combat40": ss.diverging_color(1),
    "combat10": ss.diverging_color(0.72),
    "even": ss.MIST,
    "track10": ss.diverging_color(0.28),
    "track40": ss.diverging_color(0),
    "few": ss.CLOUD,
}
CONTINENTS = ["Africa", "Americas", "Europe", "Oceania", "Asia"]


def project(lat, lon):
    """Equal Earth in pixels, matching the basemap projection."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    m = np.sqrt(3) / 2
    t = np.arcsin(m * np.sin(np.radians(lat)))
    x = np.radians(lon) * np.cos(t) / (m * (a1 + 3 * a2 * t**2 + t**6 * (7 * a3 + 9 * a4 * t**2)))
    y = t * (a1 + a2 * t**2 + t**6 * (a3 + a4 * t**2))
    return CX + SCALE * x, CY - SCALE * y


def group(sport):
    return np.select([sport == "Athletics", sport.isin(COMBAT)], ["track", "combat"], "other")


def classify(r):
    if r.medals < MIN_MEDALS:
        return "few"
    if abs(r.net) < 10:
        return "even"
    side = "track" if r.net > 0 else "combat"
    return side + ("40" if abs(r.net) >= 40 else "10")


def load():
    geo = pd.read_csv(DATA / "reference" / "noc.csv", dtype={"iso_numeric": str}).set_index("noc")
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(FIRST, LAST)].copy()
    o["group"] = group(o.sport)
    o["continent"] = o.noc.map(geo.continent)
    medals = o[o.medal.notna()].drop_duplicates(["games", "event", "medal", "noc"])
    n = medals.groupby(["noc", "group"]).size().unstack(fill_value=0)
    n["medals"] = n.sum(axis=1)
    n["net"] = 100 * (n.track - n.combat) / n.medals
    n["cls"] = n.apply(classify, axis=1)
    return geo, o, medals, n.join(geo)


def compute_facts(o, medals, n):
    table = pd.read_parquet(DATA / "medal_table.parquet")
    table = table[(table.season == "Summer") & table.year.between(FIRST, LAST)]
    facts = {
        "medals_counted": len(medals),
        "medals_official": int(table.total.sum()),
        "nations_with_medals": len(n),
        "nations_coloured": int((n.medals >= MIN_MEDALS).sum()),
    }

    def shares(m):
        return {
            "medals": len(m),
            "track": int((m.group == "track").sum()),
            "combat": int((m.group == "combat").sum()),
            "track_pct": round(100 * (m.group == "track").mean(), 2),
            "combat_pct": round(100 * (m.group == "combat").mean(), 2),
        }

    facts["world"] = shares(medals)
    facts["continents"] = {c: shares(medals[medals.continent == c]) for c in CONTINENTS}
    africa = medals[(medals.continent == "Africa") & ~medals.noc.isin(["KEN", "ETH"])]
    facts["africa_without_kenya_ethiopia"] = shares(africa)
    facts["kenya_ethiopia_medals"] = int(medals.noc.isin(["KEN", "ETH"]).sum())
    facts["asia_without_china"] = shares(
        medals[(medals.continent == "Asia") & (medals.noc != "CHN")]
    )
    # Entrants: athletes counted once per sport per Games; success = any medal in that sport
    e = o.assign(won=o.medal.notna()).groupby(["continent", "group", "sport", "games", "id"])
    e = e.won.max().reset_index()
    for c in ["Africa", "Asia"]:
        k = e[e.continent == c]
        facts[f"{c.lower()}_entrants"] = {
            g: {
                "entrants": int((k.group == g).sum()),
                "share_of_entrants_pct": round(100 * (k.group == g).mean(), 2),
                "won_medal_pct": round(100 * k[k.group == g].won.mean(), 2),
            }
            for g in ["track", "combat"]
        }
    asia = n[(n.continent == "Asia") & (n.medals >= MIN_MEDALS)]
    facts["asian_nations_coloured"] = len(asia)
    facts["asian_nations_combat_ahead"] = int((asia.combat > asia.track).sum())
    isl = n.loc[["JAM", "BAH", "TTO"]]
    facts["jam_bah_tto"] = {"medals": int(isl.medals.sum()), "track": int(isl.track.sum())}
    facts["unmapped_medals"] = int(n[n.iso_numeric.isna()].medals.sum())
    return facts


def label(x, y, t, px=13, weight="normal", color=ss.INK, align="left"):
    return dict(x=x, y=y, t=t, px=px, weight=weight, color=color, align=align)


def main():
    ss.enable()
    geo, o, medals, n = load()
    facts = compute_facts(o, medals, n)
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    sx = alt.Scale(domain=[0, W], nice=False, zero=False)
    sy = alt.Scale(domain=[H, 0], nice=False, zero=False)
    fill = ss.fixed(CLASSES)

    def at(df):
        return alt.Chart(df).encode(
            x=alt.X("x:Q", scale=sx, axis=None), y=alt.Y("y:Q", scale=sy, axis=None)
        )

    # Countries, with each nation's class written into the basemap by ISO number
    world = json.loads((DATA / "reference" / "world_110m.topo.json").read_text(encoding="utf-8"))
    cls = n.dropna(subset=["iso_numeric"]).set_index("iso_numeric").cls
    shapes = [s for s in world["objects"]["countries"]["geometries"] if s.get("id") != "010"]
    for s in shapes:
        s["properties"] = {"cls": cls.get(s.get("id"), "few")}
    world["objects"]["countries"]["geometries"] = shapes
    land = (
        alt.Chart(
            alt.InlineData(world, format=alt.TopoDataFormat(feature="countries", type="topojson"))
        )
        .mark_geoshape(stroke=ss.SLATE, strokeWidth=0.4, strokeOpacity=0.55)
        .encode(color=alt.Color("properties.cls:N", scale=fill, legend=None))
        .project(type="equalEarth", scale=SCALE, translate=[CX, CY])
    )
    drawn = {s.get("id") for s in shapes}
    small = n[(n.medals >= MIN_MEDALS) & n.iso_numeric.notna() & ~n.iso_numeric.isin(drawn)]
    tiny = pd.concat([small, n.loc[["JAM", "BAH", "TTO"]]])[["name", "lat", "lon", "cls"]].copy()
    tiny["x"], tiny["y"] = project(tiny.lat, tiny.lon)
    dots = (
        at(tiny)
        .mark_circle(size=62, stroke=ss.WHITE, strokeWidth=1)
        .encode(color=alt.Color("cls:N", scale=fill, legend=None))
    )
    print(tiny.to_string())

    # Key
    names = ["40 points or more", "10 to 40", "Within 10 points", "10 to 40", "40 points or more"]
    key = pd.DataFrame({"cls": list(CLASSES)[:5], "x": [140.0 * i for i in range(5)], "y": 24.0})
    key = pd.concat([key, pd.DataFrame([{"cls": "few", "x": 760.0, "y": 24.0}])])
    key["x2"], key["y2"] = key.x + 138, key.y + 14
    swatches = (
        at(key)
        .mark_rect(stroke=ss.SLATE, strokeWidth=0.4, strokeOpacity=0.55)
        .encode(x2="x2", y2="y2", color=alt.Color("cls:N", scale=fill, legend=None))
    )
    text = [
        label(140 * i + 69, 50, t, 12, color=ss.SLATE, align="center") for i, t in enumerate(names)
    ]
    text += [
        label(0, 11, "Combat sports win more", 14, "bold", ss.PINE),
        label(698, 11, "Track and field wins more", 14, "bold", ss.BLUE, "right"),
        label(829, 50, "Fewer than 3 medals", 12, color=ss.SLATE, align="center"),
    ]

    # Callouts
    cont, isl = facts["continents"], facts["jam_bah_tto"]
    af, asia = cont["Africa"], cont["Asia"]
    eff = facts["asia_entrants"]
    text += [
        label(605, 436, "Africa", 15, "bold", align="right"),
        label(605, 462, f"{af['track_pct']:.0f}% in track", 24, "bold", ss.BLUE, "right"),
        label(605, 486, "Kenya and Ethiopia won", 12, align="right"),
        label(
            605,
            502,
            f"{facts['kenya_ethiopia_medals']} of {af['medals']} medals. Without",
            12,
            align="right",
        ),
        label(
            605,
            518,
            f"them it is still {facts['africa_without_kenya_ethiopia']['track_pct']:.0f}%",
            12,
            align="right",
        ),
        label(758, 436, "Asia", 15, "bold"),
        label(758, 462, f"{asia['combat_pct']:.0f}% in combat", 24, "bold", ss.PINE),
        label(758, 486, f"Only {asia['track_pct']:.0f}% in track, though track", 12),
        label(758, 502, f"took {eff['track']['share_of_entrants_pct']:.0f}% of its entrants:", 12),
        label(758, 518, f"{eff['track']['won_medal_pct']:.0f}% of them won a medal,", 12),
        label(758, 534, f"against {eff['combat']['won_medal_pct']:.0f}% in combat", 12),
        label(228, 300, "Jamaica, Bahamas, Trinidad", 13, "bold", align="right"),
        label(228, 317, f"{isl['track']} of {isl['medals']} medals in track", 12, align="right"),
    ]
    jx, jy = project(*geo.loc["JAM", ["lat", "lon"]])
    lead = pd.DataFrame([dict(x=234, y=301, x2=jx - 6, y2=jy)])
    leader = at(lead).mark_rule(color=ss.INK, strokeWidth=1).encode(x2="x2", y2="y2")

    # Continent table
    top = 640
    cols = [*CONTINENTS, "World"]
    text += [
        label(0, top + 28, "Share won in track and field", 13, 600, ss.BLUE),
        label(0, top + 52, "Share won in combat sports", 13, 600, ss.PINE),
        label(0, top + 76, "All medals", 13, color=ss.SLATE),
    ]
    for i, c in enumerate(cols):
        s = facts["world"] if c == "World" else cont[c]
        x, w = 330 + 170 * i, "bold" if c in ("Africa", "Asia") else "normal"
        text += [
            label(x, top, c, 13, "bold", align="right"),
            label(x, top + 28, f"{s['track_pct']:.0f}%", 15, w, ss.BLUE, "right"),
            label(x, top + 52, f"{s['combat_pct']:.0f}%", 15, w, ss.PINE, "right"),
            label(x, top + 76, f"{s['medals']:,}", 13, color=ss.SLATE, align="right"),
        ]
    rules = pd.DataFrame({"x": 0, "x2": 1184, "y": [top + 13, top + 64]})
    lines = at(rules).mark_rule(color=ss.MIST, strokeWidth=1).encode(x2="x2")

    layers = [land, leader, dots, swatches, lines]
    for (px, weight, color, align), g in pd.DataFrame(text).groupby(
        ["px", "weight", "color", "align"]
    ):
        mark = dict(fontSize=px, fontWeight=weight, color=color, align=align, baseline="middle")
        layers.append(at(g[["x", "y", "t"]]).mark_text(**mark).encode(text="t:N"))
    chart = alt.layer(*layers).resolve_scale(color="independent").properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"Africa wins {af['track_pct']:.0f}% of its Summer Olympic medals in track and field;",
            f"Asia wins {asia['track_pct']:.0f}% there and {asia['combat_pct']:.0f}% in combat sports",
        ],
        subtitle=[
            "Each nation's share of medals won in track and field, compared with its share won in combat sports (boxing, fencing, judo,",
            f"taekwondo, wrestling). Six Summer Games, {FIRST}-{LAST}. Colour shows which share is larger, and by how many percentage points.",
        ],
        note=[
            "One medal per event, however large the team. Combat sports have more medals to win, partly because most give two bronzes per class.",
            "Entrants are athletes counted once per sport per Games. Dots mark nations too small to see. Many shares rest on few medals. French Guiana is coloured with France.",
            f"Not on the map: {facts['unmapped_medals']} medals won by Serbia and Montenegro, Kosovo and independent athletes. "
            "Continents follow the Olympic associations, so Turkey and the Caucasus count as Europe.",
            "Starts in 1996, the first Summer Games after the Soviet Union, Czechoslovakia and Yugoslavia had all broken up; stops in 2016 because later team records are incomplete.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
