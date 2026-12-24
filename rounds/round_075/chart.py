"""Voronoi map: the world divided by nearest Summer Olympic host city."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.spatial import SphericalVoronoi

from src import slipstream as ss

HERE = Path(__file__).parent
EARTH_KM = 6371
FOCUS = "Athens"
EUROPE = ["Athens", "Paris", "London", "Stockholm", "Antwerp", "Amsterdam", "Berlin"]
EUROPE += ["Helsinki", "Rome", "Munich", "Moscow", "Barcelona"]

ss.enable()

# ---------- data ----------
editions = pd.read_parquet("data/editions.parquet")
olympics = pd.read_parquet("data/olympics.parquet", columns=["noc", "games"])
noc = pd.read_csv("data/reference/noc.csv", dtype={"iso_numeric": str}, keep_default_na=False)

held = editions[(editions.season == "Summer") & editions.games.isin(olympics.games.unique())]
hosts = held.sort_values("year").drop_duplicates("city_english")
hosts = hosts[["city_english", "host_noc", "lat", "lon"]].rename(columns={"city_english": "host"})
hosts = hosts.astype({"lat": float, "lon": float}).reset_index(drop=True)

teams = set(olympics.loc[olympics.games == "2024 Summer", "noc"].dropna()) - {"AIN", "EOR"}
nations = noc[noc.noc.isin(teams)].copy()
nations["lat"] = nations.lat.astype(float)
nations["lon"] = nations.lon.astype(float)


def unit(df):
    la, lo = np.radians(df.lat.to_numpy()), np.radians(df.lon.to_numpy())
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def km(a, b):
    return EARTH_KM * np.arccos(np.clip(unit(a) @ unit(b).T, -1, 1))


d = km(nations, hosts)
ranked = np.sort(d, axis=1)
nations["host"] = hosts.host.to_numpy()[d.argmin(axis=1)]
nations["km"] = ranked[:, 0]
nations["margin"] = ranked[:, 1] - ranked[:, 0]
nations["focus"] = nations.host == FOCUS
hosts["n"] = hosts.host.map(nations.host.value_counts()).fillna(0).astype(int)

# What if Kenya hosted: nations closer to Kenya's label point than to any past host
kenya = nations[nations.noc == "KEN"]
kenya_wins = km(nations, kenya)[:, 0] < nations.km

# ---------- Voronoi cells on the sphere ----------
sv = SphericalVoronoi(unit(hosts), radius=1)
sv.sort_vertices_of_regions()
cells = []
for i, region in enumerate(sv.regions):
    v = sv.vertices[region]
    if np.dot(np.cross(v[0], v[1]), sv.points[i]) > 0:  # d3-geo wants clockwise rings
        v = v[::-1]
    ring = [
        [
            round(float(np.degrees(np.arctan2(y, x))), 4),
            round(float(np.degrees(np.arcsin(np.clip(z, -1, 1)))), 4),
        ]
        for x, y, z in v
    ]
    cells.append(
        {
            "type": "Feature",
            "properties": {"host": hosts.host[i]},
            "geometry": {"type": "Polygon", "coordinates": [ring + ring[:1]]},
        }
    )
world = json.loads(Path("data/reference/world_110m.topo.json").read_text(encoding="utf-8"))

# ---------- facts ----------
order = ["Africa", "Oceania", "Asia", "Americas", "Europe"]
by_cont = {}
for c in order:
    g = nations[nations.continent == c]
    top = g.host.value_counts()
    by_cont[c] = {
        "nations": len(g),
        "median_km": round(float(g.km.median())),
        "top_host": top.index[0],
        "top_host_n": int(top.iloc[0]),
        "summer_games_hosted": int(
            held[(held.edition_id != 48)].host_noc.map(noc.set_index("noc").continent).eq(c).sum()
        ),
    }
africa = nations[nations.continent == "Africa"]
af_hosts = {k: int(v) for k, v in africa.host.value_counts().items()}
facts = {
    "host_cities": len(hosts),
    "nations": len(nations),
    "athens_nations": int(nations.focus.sum()),
    "africa_nations": len(africa),
    "africa_nearest_host": af_hosts,
    "africa_nearest_host_in_europe": sum(v for k, v in af_hosts.items() if k in EUROPE),
    "africa_athens_close_calls_under_150km": int((africa.focus & (africa.margin < 150)).sum()),
    "africa_other_close_calls_with_athens": africa[
        ~africa.focus & (africa.margin < 150)
    ].name.tolist(),
    "by_continent": by_cont,
    "africa_vs_europe_median_ratio": round(
        by_cont["Africa"]["median_km"] / by_cont["Europe"]["median_km"], 1
    ),
    "kenya_would_be_nearest_for": int(kenya_wins.sum()),
    "kenya_would_be_nearest_for_africa": int((kenya_wins & (nations.continent == "Africa")).sum()),
    "kenya_to_athens_km": round(float(kenya.km.iloc[0])),
    "nations_nearest_by_host": dict(zip(hosts.host, hosts.n.tolist())),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")

# ---------- map layers ----------
land = alt.Data(values=world, format=alt.TopoDataFormat(feature="countries", type="topojson"))
other = alt.Data(values=[c for c in cells if c["properties"]["host"] != FOCUS])
focus = alt.Data(values=[c for c in cells if c["properties"]["host"] == FOCUS])


def text(df, dx=0, dy=0, **kw):
    kw = {
        "align": "left",
        "baseline": "middle",
        "fontSize": 13,
        "color": ss.INK,
        "clip": True,
        "lineBreak": "\n",
        **kw,
    }
    return (
        alt.Chart(df)
        .mark_text(dx=dx, dy=dy, **kw)
        .encode(longitude="lon:Q", latitude="lat:Q", text="label:N")
    )


def base_map(dot, star):
    geo = [
        alt.Chart(land).mark_geoshape(fill=ss.MIST, stroke=ss.WHITE, strokeWidth=0.6, clip=True),
        alt.Chart(focus).mark_geoshape(
            fill=ss.BLUE, fillOpacity=0.2, stroke=ss.BLUE, strokeWidth=2, clip=True
        ),
        alt.Chart(other).mark_geoshape(
            filled=False, stroke=ss.SLATE, strokeWidth=1, strokeOpacity=0.7, clip=True
        ),
    ]
    # keep the highlighted border on top of its neighbours' borders
    geo.append(
        alt.Chart(focus).mark_geoshape(filled=False, stroke=ss.BLUE, strokeWidth=2.2, clip=True)
    )
    pos = {"longitude": "lon:Q", "latitude": "lat:Q"}
    for flag, color in ((False, ss.SLATE), (True, ss.BLUE)):
        pts = nations.loc[nations.focus == flag, ["lon", "lat"]]
        geo.append(
            alt.Chart(pts)
            .mark_point(filled=True, size=dot, color=color, opacity=1, clip=True)
            .encode(**pos)
        )
    geo.append(
        alt.Chart(hosts[["lon", "lat"]])
        .mark_point(
            shape="diamond",
            filled=True,
            size=star,
            color=ss.INK,
            opacity=1,
            stroke=ss.WHITE,
            strokeWidth=1.2,
            clip=True,
        )
        .encode(**pos)
    )
    return geo


# label offsets: (dx, dy, align)
WORLD = {
    "St. Louis": (0, -16, "center"), "Los Angeles": (-10, 0, "right"),
    "Mexico City": (18, 26, "right"), "Montreal": (10, -8, "left"), "Atlanta": (-7, 17, "left"),
    "Rio de Janeiro": (11, 8, "left"), "Tokyo": (11, 0, "left"), "Seoul": (8.5, 20, "center"),
    "Beijing": (-10, -8, "right"), "Sydney": (11, 0, "left"), "Melbourne": (-8, 14, "right"),
}  # fmt: skip
EU = {
    "Athens": (12, 12, "left"), "Paris": (0, 17, "center"), "London": (-10, -6, "right"),
    "Stockholm": (-10, -8, "right"), "Antwerp": (-66, 14, "right"), "Amsterdam": (5, -23, "center"),
    "Berlin": (11, 0, "left"), "Helsinki": (10, -12, "left"), "Rome": (-10, 6, "right"),
    "Munich": (0, -15, "center"), "Moscow": (0, 17, "center"), "Barcelona": (0, 18, "center"),
}  # fmt: skip


def host_labels(spec, size):
    out = []
    for name, (dx, dy, align) in spec.items():
        row = hosts[hosts.host == name].assign(label=lambda t: t.host + " " + t.n.astype(str))
        if name == "Seoul":  # its cell is narrower than the label on one line
            row["label"] = row.label.str.replace(" ", "\n")
        out.append(
            text(
                row[["lon", "lat", "label"]],
                dx,
                dy,
                align=align,
                fontSize=size,
                fontWeight="bold",
                color=ss.BLUE if name == FOCUS else ss.INK,
            )
        )
    return out


W = 1240
f = facts
callout = [
    text(pd.DataFrame({"lon": [60], "lat": [-30], "label": [f"Athens {f['athens_nations']}"]}),
         fontSize=24, fontWeight="bold", color=ss.BLUE),
    text(pd.DataFrame({"lon": [60], "lat": [-30], "label": [f"Nearest host for {f['athens_nations']} nations,"]}),
         dy=24, fontSize=13, color=ss.INK),
    text(pd.DataFrame({"lon": [60], "lat": [-30], "label": [f"{af_hosts[FOCUS]} of them in Africa"]}),
         dy=42, fontSize=13, color=ss.INK),
]  # fmt: skip
world_map = (
    alt.layer(*base_map(16, 110), *host_labels(WORLD, 12), *callout)
    .project(type="equalEarth", rotate=[-11, 0, 0], scale=W / 5.43, translate=[W / 2, 304])
    .properties(width=W, height=608)
)

EW, EH = 610, 440
EU_SCALE, EU_CENTER = 640, (17, 50.5)


def shifted(lon, lat, dx, dy):
    """Longitude and latitude of the point (dx, dy) pixels away on the Europe map."""
    y = np.arcsinh(np.tan(np.radians(lat))) - dy / EU_SCALE
    return lon + np.degrees(dx / EU_SCALE), np.degrees(np.arctan(np.sinh(y)))


# Antwerp's cell is smaller than its name: the label sits outside, tied to the diamond by a leader
ant = hosts[hosts.host == "Antwerp"].iloc[0]
(x1, y1), (x2, y2) = shifted(ant.lon, ant.lat, -62, 13), shifted(ant.lon, ant.lat, -7, 1.5)
leader = (
    alt.Chart(pd.DataFrame({"lon": [x1], "lat": [y1], "lon2": [x2], "lat2": [y2]}))
    .mark_rule(color=ss.INK, strokeWidth=1)
    .encode(longitude="lon:Q", latitude="lat:Q", longitude2="lon2:Q", latitude2="lat2:Q")
)
europe_map = (
    alt.layer(*base_map(26, 150), leader, *host_labels(EU, 12))
    .project(type="mercator", center=list(EU_CENTER), scale=EU_SCALE, translate=[EW / 2, EH / 2])
    .properties(
        width=EW,
        height=EH,
        view=alt.ViewConfig(stroke=ss.MIST),
        title=alt.TitleParams(
            f"Europe enlarged: {len(EUROPE)} host cities share the continent",
            fontSize=15, anchor="start", offset=8, frame="group",
        ),
    )
)  # fmt: skip

# ---------- table and what-if ----------
PW = 570
lines = []


def put(x, y, s, **kw):
    lines.append({"x": x, "y": y, "s": s, "kw": kw})


bold = {"fontWeight": "bold"}
right = {"align": "right"}
put(0, 10, "How far is the nearest host city?", fontSize=15, **bold)
for x, a, b in ((215, "Summer Games", "held there"), (365, "Median distance", "to nearest host")):
    put(x, 44, a, color=ss.SLATE, **right)
    put(x, 60, b, color=ss.SLATE, **right)
put(400, 60, "Most common nearest host", color=ss.SLATE)
for i, c in enumerate(order):
    r, y = by_cont[c], 90 + i * 32
    kw = {"fontSize": 14, "color": ss.BLUE if c == "Africa" else ss.INK}
    kw["fontWeight"] = "bold" if c == "Africa" else "normal"
    put(0, y, c, **kw)
    put(215, y, str(r["summer_games_hosted"]), **kw, **right)
    put(365, y, f"{r['median_km']:,} km", **kw, **right)
    put(400, y, f"{r['top_host']}, {r['top_host_n']} of {r['nations']}", **kw)
put(0, 284, "What one African Games would change", fontSize=15, **bold)
put(
    0, 312, str(f["kenya_would_be_nearest_for"]), fontSize=34, color=ss.PINE, baseline="top", **bold
)
put(58, 322, "nations are closer to Kenya than to any past host city,", fontSize=14)
put(58, 342, f"{f['kenya_would_be_nearest_for_africa']} of them in Africa. Kenya itself is "
    f"{f['kenya_to_athens_km']:,} km from Athens.", fontSize=14)  # fmt: skip


def panel_text(row):
    kw = {"align": "left", "baseline": "middle", "fontSize": 12, "color": ss.INK, **row["kw"]}
    return (
        alt.Chart(pd.DataFrame([{"x": row["x"], "y": row["y"], "s": row["s"]}]))
        .mark_text(**kw)
        .encode(
            x=alt.X("x:Q", scale=alt.Scale(domain=[0, PW]), axis=None),
            y=alt.Y("y:Q", scale=alt.Scale(domain=[EH, 0]), axis=None),
            text="s:N",
        )
    )


table = alt.layer(*[panel_text(r) for r in lines]).properties(width=PW, height=EH)

chart = alt.vconcat(world_map, alt.hconcat(europe_map, table, spacing=56), spacing=22)
chart = ss.finish(
    chart,
    title=[
        "Africa has never hosted the Summer Olympics;",
        f"for {af_hosts[FOCUS]} of its {len(africa)} nations, the nearest host is {FOCUS}",
    ],
    subtitle=[
        f"The world divided by nearest Summer host city, 1896-2024. Everywhere inside a border is "
        f"closer to that city than to the other {len(hosts) - 1}.",
        f"Diamonds: host cities, with the number of nations nearest to each. "
        f"Dots: the {len(nations)} nations that competed at Paris 2024.",
    ],
    note=[
        "Shortest distance over the globe, from one central point per nation (placed to within "
        "about a degree). The count for Kenya includes Kenya itself.",
        "Stockholm counts as a host city for 1912. Nations are national Olympic committees; "
        "continents follow the Olympic associations. Refugee and neutral teams are left out.",
        f"Games held: {sum(r['summer_games_hosted'] for r in by_cont.values())} Summer Games, "
        "counting the 1906 Intercalated Games and not the cancelled ones.",
    ],
)
ss.save(chart, HERE)
