"""Track map: the midpoint of Olympic nations and the midpoint of Olympic medals, era by era."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = Path("data")
ERAS = [(1924, 1936), (1948, 1956), (1960, 1972), (1976, 1988), (1992, 2004), (2008, 2024)]
W, H, SCALE, LON0, LAT0 = 1100, 850, 960, 5.0, 32.0
RUSSIA = ["RUS", "ROC", "AIN"]  # placed at Moscow, like the Soviet Union
KM = np.pi * 6371 / 180  # kilometres per degree of latitude


def project(lat, lon):
    """Azimuthal equidistant around (LAT0, LON0), matching the basemap, in pixels."""
    p, p0 = np.radians(lat), np.radians(LAT0)
    d = np.radians(np.asarray(lon, float) - LON0)
    c = np.arccos(np.sin(p0) * np.sin(p) + np.cos(p0) * np.cos(p) * np.cos(d))
    k = SCALE * np.where(c < 1e-9, 1, c / np.sin(np.maximum(c, 1e-9)))
    x = W / 2 + k * np.cos(p) * np.sin(d)
    y = H / 2 - k * (np.cos(p0) * np.sin(p) - np.sin(p0) * np.cos(p) * np.cos(d))
    return x, y


def midpoint(weight, geo):
    """Weighted median latitude and longitude of the nations in weight."""
    w = weight[weight.index.isin(geo.index)]
    out = []
    for c in ("lat", "lon"):
        v = pd.DataFrame({"v": geo.loc[w.index, c], "w": w}).sort_values("v")
        out.append(float(v.v.iloc[np.searchsorted(v.w.cumsum(), v.w.sum() / 2)]))
    return tuple(out)


def load():
    geo = pd.read_csv(DATA / "reference" / "noc.csv", keep_default_na=False, na_values=[""])
    geo = geo.set_index("noc")[["lat", "lon"]]
    geo.loc[RUSSIA] = geo.loc["URS"].to_numpy()
    geo = geo.dropna()
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.year != 1906)]
    early = o[(o.year < 1924) & (o.sport != "Art Competitions")].groupby("year").noc.nunique()
    o = o[o.year >= 1924]
    is_art = o.sport == "Art Competitions"
    art = o[is_art & o.medal.notna()].drop_duplicates(["year", "event", "noc", "medal"])
    art = art.groupby(["year", "noc"]).size()
    m = pd.read_parquet(DATA / "medal_table.parquet")
    m = m[(m.season == "Summer") & (m.year >= 1924)].groupby(["year", "noc"]).total.sum()
    medals = m.sub(art.reindex(m.index, fill_value=0))
    assert (medals >= 0).all()
    return geo, o[~is_art].groupby(["year", "noc"]).id.nunique(), medals, early


def main() -> None:
    ss.enable()
    geo, teams, medals, early = load()
    rows = []
    for a, b in ERAS:
        era = f"{a}-{str(b)[2:]}"
        t = teams.loc[a:b].groupby("noc")
        sets = {
            "nations": t.size(),
            "athletes": t.sum(),
            "medals": medals.loc[a:b].groupby("noc").sum(),
        }
        sets["medals_without_usa"] = sets["medals"].drop("USA")
        for k, w in sets.items():
            lat, lon = midpoint(w, geo)
            w = w[w.index.isin(geo.index)]
            south = 100 * w[(geo.lat[w.index] < 30)].sum() / w.sum()
            rows.append({"k": k, "era": era, "lat": lat, "lon": lon, "south": south})
    t = pd.DataFrame(rows)
    t["x"], t["y"] = project(t.lat, t.lon)
    path = {k: g.reset_index(drop=True) for k, g in t.groupby("k")}
    nat, med, ath = path["nations"], path["medals"], path["athletes"]
    south_km = {k: (g.lat.iloc[0] - g.lat.iloc[-1]) * KM for k, g in path.items()}

    xs, ys = alt.Scale(domain=[0, W], nice=False), alt.Scale(domain=[H, 0], nice=False)

    def pos(**extra):
        return {
            "x": alt.X("x:Q", scale=xs, axis=None),
            "y": alt.Y("y:Q", scale=ys, axis=None),
            **extra,
        }

    def text(items, color=ss.INK, size=14, weight="normal", align="left", **kw):
        f = pd.DataFrame(items, columns=["x", "y", "s"])
        m = dict(align=align, color=color, fontSize=size, fontWeight=weight, baseline="middle")
        return alt.Chart(f).mark_text(**m, **kw).encode(**pos(text="s:N"))

    world = json.loads((DATA / "reference" / "world_110m.topo.json").read_text(encoding="utf-8"))
    land = (
        alt.Chart(
            alt.Data(values=world, format=alt.TopoDataFormat(feature="countries", type="topojson"))
        )
        .mark_geoshape(color=ss.MIST, stroke=ss.WHITE, strokeWidth=1, clip=True)
        .project(
            type="azimuthalEquidistant",
            rotate=[-LON0, -LAT0, 0],
            scale=SCALE,
            translate=[W / 2, H / 2],
        )
    )
    places = {
        "FRANCE": (48.3, 1.2), "SPAIN": (39.8, -4), "POLAND": (52.3, 17.0), 
        "ALGERIA": (24.8, 2.5), "LIBYA": (27.3, 18.3), "EGYPT": (26.8, 29.5), "MALI": (18.3, -2),
        "NIGER": (15.6, 8.2), "CHAD": (13.6, 18.4), "SUDAN": (16, 30.5), "ITALY": (44.9, 9.0),
        "GERMANY": (51.3, 8.0),
    }  # fmt: skip
    where = [(*map(float, project(la, lo)), n) for n, (la, lo) in places.items()]
    layers = [land, text(where, ss.SLATE, 11, opacity=0.75)]

    def track(g, color):
        body = alt.Chart(g).mark_line(color=color, strokeWidth=5, strokeJoin="round")
        dots = alt.Chart(g.iloc[:-1]).mark_point(
            color=color, size=130, stroke=ss.WHITE, strokeWidth=2, opacity=1
        )
        end = alt.Chart(g.iloc[[-1]]).mark_point(
            color=color, size=620, stroke=ss.WHITE, strokeWidth=3, opacity=1
        )
        return [body.encode(**pos(order="era:O")), dots.encode(**pos()), end.encode(**pos())]

    layers += track(nat, ss.BLUE) + track(med, ss.INK)

    # Era labels: (row, dx, dy, align)
    def eras(g, spec, color):
        for i, dx, dy, align, label in spec:
            last = i == len(g) - 1
            at = [(g.x[i] + dx, g.y[i] + dy, label or g.era[i])]
            yield text(at, color, 16 if last else 13, "bold", align)

    layers += eras(
        nat,
        [
            (0, -13, 0, "right", None), (1, -13, 0, "right", None), (2, -13, 0, "right", None),
            (3, -13, 6, "right", None), (4, -4, -17, "center", None), (5, 22, 0, "left", None),
        ],
        ss.BLUE,
    )  # fmt: skip
    layers += eras(
        med,
        [
            (0, -13, 0, "right", None), (1, 2, -34, "center", "1948-56"), (3, 0, -18, "center", "and 1976-88"),
            (2, 13, 0, "left", None), (4, 13, 0, "left", None), (5, 20, 10, "left", None),
        ],
        ss.INK,
    )  # fmt: skip

    def block(x, y, head, lines, color):
        yield text([(x, y, head)], color, 18, "bold")
        yield text([(x, y + 25 + 20 * i, s) for i, s in enumerate(lines)], ss.INK, 14)

    km = {k: f"{round(v, -2):,.0f} km" for k, v in south_km.items()}
    last = ath.era.iloc[-1]
    layers += block(  # over the Atlantic, level with the start of the medal path
        175, 122, "Midpoint of the medals",
        [
            f"About {km['medals']} south, from Switzerland",
            "to the sea off southern Italy, after a",
            f"swing east and back around {med.era.iloc[2]}",
        ],
        ss.INK,
    )  # fmt: skip
    layers += block(  # inside Algeria, clear of every border
        396, 470, "Midpoint of the nations",
        [f"About {km['nations']} south, from", "the sea off Tuscany to Chad"], ss.BLUE,
    )  # fmt: skip
    layers += block(
        0, 300, "The medals match the athletes",
        [
            "The athletes' midpoint also moved about",
            f"{km['athletes']} south. In {last} it is almost",
            "the same spot as the medals' midpoint.",
            "",
            f"In {last}, nations south of 30°N were",
            f"{nat.south.iloc[-1]:.0f}% of the teams, but had",
            f"{ath.south.iloc[-1]:.0f}% of the athletes",
            f"and {med.south.iloc[-1]:.0f}% of the medals.",
        ],
        ss.INK,
    )  # fmt: skip
    px_km = 1000 / 6371 * SCALE
    bar = pd.DataFrame({"x": [W - 20 - px_km], "y": [H - 18], "x2": [W - 20]})
    layers += [
        alt.Chart(bar).mark_rule(color=ss.SLATE, strokeWidth=2).encode(**pos(x2="x2:Q")),
        text([(W - 20 - px_km / 2, H - 31, "1,000 km")], ss.SLATE, 12, align="center"),
    ]

    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"The midpoint of Olympic nations has moved {round(south_km['nations'], -2):,.0f} km south, into Chad.",
            f"The midpoint of the medals has moved only {round(south_km['medals'], -2):,.0f} km south",
        ],
        subtitle=[
            "Summer Games, 1924-2024, in six periods. At each midpoint, half of the teams (blue) or medals (black) come from",
            "nations further north and half from further south; likewise east and west. Large dots: 2008-2024.",
        ],
        note=[
            "Each nation sits at one label point, so a midpoint is approximate and one large nation can hold it in place. "
            "Russia and the Soviet Union are placed at Moscow.",
            f"Without the United States the medal midpoint moves {south_km['medals_without_usa']:,.0f} km south, from Germany to Bulgaria. "
            "A nation counts once per Games it entered; a medal counts once per event.",
            "Refugee, independent and mixed teams have no location and are left out, as are Art Competitions. "
            "Athletes listed without a nation (2020-2024) are not counted.",
            f"The Games before 1924, with {early.min()} to {early.max()} nations each, are left out. Modern borders.",
        ],
    )
    ss.save(chart, HERE)

    facts = {
        "km_south": {k: round(v) for k, v in south_km.items()},
        "km_south_rounded": {k: int(round(v, -2)) for k, v in south_km.items()},
        "midpoints": {
            k: {r.era: {"lat": round(r.lat, 1), "lon": round(r.lon, 1)} for r in g.itertuples()}
            for k, g in path.items()
        },
        "share_south_of_30N_pct": {
            k: {r.era: round(r.south, 1) for r in g.itertuples()} for k, g in path.items()
        },
        "team_entries": {f"{a}-{b}": int(len(teams.loc[a:b])) for a, b in ERAS},
        "medals_counted": {f"{a}-{b}": int(medals.loc[a:b].sum()) for a, b in ERAS},
        "nations_per_games_before_1924": [int(early.min()), int(early.max())],
        "nations_first_last": [int(len(teams.loc[1924])), int(len(teams.loc[2024]))],
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
