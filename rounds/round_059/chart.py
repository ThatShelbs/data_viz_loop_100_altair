"""Which nations win Summer medals in the same mix of sports? Closest matches on a map, 1992-2016."""

import json
from math import hypot, radians
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
MIN_MEDALS = 30
SHORT = {"GBR": "Great Britain", "USA": "United States", "KOR": "South Korea", "PRK": "North Korea"}
SHORT |= {"RUS": "Russia", "CZE": "Czechia"}
SPORT = {"Athletics": "track and field", "Equestrianism": "riding"}
W, MAP_H, H = 1300, 500, 720
SCALE = W / radians(350)  # equirectangular, 170W to 180E
CX, CY = W * 170 / 350, 310
# Arc height as a share of its length (default 0.2, bulging north); negative bulges south
BEND = {("AUS", "USA"): -0.193, ("CHN", "KOR"): -0.2, ("DEN", "NZL"): 0.27, ("CUB", "UZB"): 0.24}
BEND |= {("BUL", "PRK"): 0.13, ("KAZ", "TUR"): 0.12, ("ETH", "JAM"): 0.06, ("ESP", "GBR"): 0.05}
# Long links steered clear of other nations: the two control points of a cubic curve, west to east
ROUTE = {
    ("JPN", "USA"): ((480, -50), (1130, -60)),
    ("GBR", "NZL"): ((490, 270), (960, 190)),
    ("AUS", "GBR"): ((380, 300), (850, 410)),
}
# Label offsets from the dot: dx, dy, align
LABEL = {
    "CUB": (-9, 0, "right"), "UZB": (9, 5, "left"), "DEN": (-61, -16, "right"),
    "NZL": (0, 15, "center"), "GBR": (-9, -4, "right"), "JAM": (9, 8, "left"),
    "ETH": (9, 5, "left"), "USA": (-9, 6, "right"), "CAN": (-9, 0, "right"),
    "BRA": (0, 15, "center"), "RSA": (0, 15, "center"), "AUS": (0, 16, "left"),
    "JPN": (9, 6, "left"), "PRK": (-9, 0, "right"), "BUL": (-2, 32, "center"), "CHN": (0, 15, "center"),
    "RUS": (9, 0, "left"), "KAZ": (10, -6, "left"), "IRI": (6, 14, "center"),
    "TUR": (-4, 15, "left"), "FRA": (-13, 14, "left"), "GER": (-2, 52, "center"),
}  # fmt: skip
# Leaders for labels set away from their dot: offsets of the two ends from the dot
LEADER = {"DEN": (-6, -2, -58, -15), "GER": (0, 6, -1, 44), "BUL": (0, 6, -1, 24)}


def project(lat, lon):
    return CX + SCALE * radians(lon), CY - SCALE * radians(lat)


def medal_counts():
    """Medals by nation and sport: one per event, nation and medal colour."""
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(1992, 2016) & o.medal.notna()].copy()
    o["noc"] = o.noc.replace({"EUN": "RUS"})
    m = o.drop_duplicates(["games", "event", "noc", "medal"])
    t = m.pivot_table(index="noc", columns="sport", values="event", aggfunc="count", fill_value=0)
    return t[t.sum(axis=1) >= MIN_MEDALS]


def arc(a, b, bend, steps=60):
    """Quadratic curve between two points, lifted by bend x length at right angles."""
    (x1, y1), (x2, y2) = sorted([a, b])
    d = hypot(x2 - x1, y2 - y1)
    nx, ny = (y2 - y1) / d, -(x2 - x1) / d
    u = np.linspace(0, 1, steps)
    lift = 4 * u * (1 - u) * bend * d
    return pd.DataFrame(
        {
            "x": x1 + (x2 - x1) * u + nx * lift,
            "y": y1 + (y2 - y1) * u + ny * lift,
            "o": range(steps),
        }
    )


def route(a, b, controls, steps=60):
    """Cubic curve from the western point to the eastern one."""
    a, b = sorted([a, b])
    u = np.linspace(0, 1, steps)
    w = [(1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u**2 * (1 - u), u**3]
    x, y = (sum(k * q[c] for k, q in zip(w, (a, *controls, b))) for c in (0, 1))
    return pd.DataFrame({"x": x, "y": y, "o": range(steps)})


def main():
    ss.enable()
    t = medal_counts()
    ids = list(t.index)
    at = {i: k for k, i in enumerate(ids)}
    geo = pd.read_csv(DATA / "reference" / "noc.csv", dtype=str).set_index("noc")
    name = {i: SHORT.get(i, geo.name[i]) for i in ids}
    cont = np.array([geo.continent[i] for i in ids])
    p = t.div(t.sum(axis=1), axis=0).values
    overlap = np.minimum(p[:, None, :], p[None, :, :]).sum(axis=2)
    s = overlap.copy()
    np.fill_diagonal(s, -1)
    # A tie goes to a nation on the same continent, so the headline count is conservative
    match = [
        max(np.flatnonzero(s[i] > s[i].max() - 1e-9), key=lambda j: cont[j] == cont[i])
        for i in range(len(ids))
    ]
    away = cont != cont[match]

    # Checks: shuffled continents, and Cuba's match when every nation's medals are resampled
    rng = np.random.default_rng(59)
    shuffled = np.array(
        [(q != q[match]).sum() for q in (rng.permutation(cont) for _ in range(4000))]
    )
    cub = at["CUB"]
    wins = []
    for _ in range(1000):
        b = np.array([rng.multinomial(t.loc[i].sum(), p[at[i]]) for i in ids], float)
        o = np.minimum(b / b.sum(axis=1, keepdims=True), b[cub] / b[cub].sum()).sum(1)
        o[cub] = -1
        wins.append(ids[int(o.argmax())])

    def pct(v):
        return round(100 * float(v))

    pairs = {}
    for i in range(len(ids)):
        a, b = ids[i], ids[match[i]]
        key = tuple(sorted((a, b)))
        mutual = match[match[i]] == i
        both = np.minimum(p[i], p[match[i]])
        top = [t.columns[k] for k in np.argsort(-both, kind="stable")[:2] if both[k] > 0]
        shared = ", ".join(SPORT.get(c, c.lower()) for c in top)
        pairs[key] = {
            "a": a, "b": b, "mutual": bool(mutual), "overlap": overlap[i, match[i]],
            "away": bool(away[i]), "shared": shared[0].upper() + shared[1:],
        }  # fmt: skip
    if ("CUB", "UZB") in pairs:
        pairs[("CUB", "UZB")] |= {"a": "CUB", "b": "UZB"}
    cross = sorted((v for v in pairs.values() if v["away"]), key=lambda v: -v["overlap"])
    f = {
        "nations": len(ids),
        "closest_match_on_another_continent": int(away.sum()),
        "crossing_links": len(cross),
        "crossing_links_mutual": sum(v["mutual"] for v in cross),
        "expected_if_continents_shuffled": round(float(shuffled.mean()), 1),
        "shuffles_at_or_below_observed_pct": round(100 * float((shuffled <= away.sum()).mean()), 2),
        "cuba_uzbekistan_overlap_pct": pct(overlap[cub, at["UZB"]]),
        "cuba_kazakhstan_overlap_pct": pct(overlap[cub, at["KAZ"]]),
        "cuba_jamaica_overlap_pct": pct(overlap[cub, at["JAM"]]),
        "cuba_match_when_resampled_pct": {
            k: pct(v) for k, v in pd.Series(wins).value_counts(normalize=True).items()
        },
        "medals": {name[i]: int(t.loc[i].sum()) for i in ids},
        "boxing_judo_wrestling_pct": {
            name[i]: pct(t.loc[i, ["Boxing", "Judo", "Wrestling"]].sum() / t.loc[i].sum())
            for i in ("CUB", "UZB")
        },
        "rowing_sailing_pct": {
            name[i]: pct(t.loc[i, ["Rowing", "Sailing"]].sum() / t.loc[i].sum())
            for i in ("DEN", "NZL")
        },
        "median_overlap_pct": pct(np.median(overlap[np.triu_indices(len(ids), 1)])),
        "pairs": [
            {**v, "a": name[v["a"]], "b": name[v["b"]], "overlap": pct(v["overlap"])}
            for v in pairs.values()
        ],
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")
    print({k: v for k, v in f.items() if k not in ("pairs", "medals")})
    print([(v["a"], v["b"], v["mutual"], pct(v["overlap"]), v["shared"]) for v in cross])

    ex = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, W], nice=False))
    ey = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[H, 0], nice=False))

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    world = json.loads((DATA / "reference" / "world_110m.topo.json").read_text(encoding="utf-8"))
    shapes = world["objects"]["countries"]["geometries"]
    world["objects"]["countries"]["geometries"] = [g for g in shapes if g.get("id") != "010"]
    layers = [
        alt.Chart(
            alt.Data(values=world, format=alt.TopoDataFormat(feature="countries", type="topojson"))
        )
        .mark_geoshape(color=ss.MIST, stroke=ss.WHITE, strokeWidth=0.8, clip=True)
        .project(type="equirectangular", scale=SCALE, translate=[CX, CY])
    ]
    xy = {i: project(float(geo.lat[i]), float(geo.lon[i])) for i in ids}

    def draw(key, **mark):
        ends = xy[key[0]], xy[key[1]]
        line = route(*ends, ROUTE[key]) if key in ROUTE else arc(*ends, BEND.get(key, 0.2))
        return alt.Chart(line).mark_line(strokeCap="round", **mark).encode(x=ex, y=ey, order="o:Q")

    star = [("DEN", "NZL"), ("CUB", "UZB")]
    layers += [
        draw(k, color=ss.SLATE, strokeWidth=1.3, opacity=0.7)
        for k, v in pairs.items()
        if not v["away"]
    ]
    layers += [
        draw(k, color=ss.BLUE, strokeWidth=1.8, opacity=0.5)
        for k, v in pairs.items()
        if v["away"] and k not in star
    ]
    layers += [
        draw(star[0], color=ss.BLUE, strokeWidth=3),
        draw(star[1], color=ss.BLUE, strokeWidth=5.5),
    ]
    dots = pd.DataFrame([(*xy[i], bool(away[at[i]])) for i in ids], columns=["x", "y", "away"])
    for flag, color, size in ((False, ss.SLATE, 28), (True, ss.BLUE, 60)):
        layers.append(
            alt.Chart(dots[dots.away == flag])
            .mark_point(
                shape="circle",
                filled=True,
                color=color,
                opacity=1,
                size=size,
                stroke=ss.WHITE,
                strokeWidth=1,
            )
            .encode(x=ex, y=ey)
        )
    for i, (x1, y1, x2, y2) in LEADER.items():
        (x, y), rows = xy[i], [(x1, y1, 0), (x2, y2, 1)]
        ends = pd.DataFrame([(x + a, y + b, o) for a, b, o in rows], columns=["x", "y", "o"])
        layers.append(
            alt.Chart(ends).mark_line(color=ss.INK, strokeWidth=0.8).encode(x=ex, y=ey, order="o:Q")
        )
    for i, (dx, dy, align) in LABEL.items():
        row = [(xy[i][0] + dx, xy[i][1] + dy, name[i])]
        key = i in ("CUB", "UZB")
        style = {
            "align": align,
            "fontSize": 15 if key else 12,
            "fontWeight": "bold" if key else 600,
        }
        layers.append(
            text(row, **style, color=ss.WHITE, stroke=ss.WHITE, strokeWidth=3.5, opacity=0.85)
        )
        layers.append(text(row, **style, color=ss.BLUE if key else ss.INK))

    # List of the crossing pairs, in two columns under the map
    y0, row_h, half = MAP_H + 62, 25, (len(cross) + 1) // 2
    layers.append(
        text(
            [(0, MAP_H + 18, "The matches that cross continents")],
            fontSize=16,
            fontWeight="bold",
            color=ss.INK,
        )
    )
    both_ways = [f"{name[v['a']]}-{name[v['b']]}" for v in cross if v["mutual"]]
    layers.append(
        text(
            [
                (
                    0,
                    MAP_H + 38,
                    f"{len(cross)} links cover {away.sum()} nations, because {len(both_ways)} pairs are mutual: {', '.join(both_ways[:-1])} and {both_ways[-1]}.",
                )
            ],
            fontSize=13,
            color=ss.SLATE,
        )
    )
    for k, v in enumerate(cross):
        x, y = (0, 455)[k // half], y0 + row_h * (k % half)
        hot = {v["a"], v["b"]} in ({"CUB", "UZB"}, {"DEN", "NZL"})
        label = f"{name[v['a']]} {'↔' if v['mutual'] else '→'} {name[v['b']]}"
        weight = "bold" if hot else "normal"
        layers += [
            text(
                [(x + 34, y, f"{pct(v['overlap'])}%")],
                align="right",
                fontSize=13,
                fontWeight="bold",
                color=ss.BLUE,
            ),
            text([(x + 46, y, label)], fontSize=13, fontWeight=weight, color=ss.INK),
            text([(x + 236, y, v["shared"])], fontSize=12, color=ss.SLATE),
        ]
    r, b = f["rowing_sailing_pct"], f["boxing_judo_wrestling_pct"]
    big = {"fontSize": 16, "fontWeight": "bold", "color": ss.INK}
    body = {"fontSize": 13, "color": ss.SLATE, "lineHeight": 18, "baseline": "top"}
    layers += [
        text([(930, MAP_H + 18, "Cuba fights like Uzbekistan")], **{**big, "color": ss.BLUE}),
        text(
            [
                (
                    930,
                    MAP_H + 34,
                    f"Boxing, judo and wrestling: {b['Cuba']}% of Cuba's {t.loc['CUB'].sum()}\nmedals, {b['Uzbekistan']}% of Uzbekistan's {t.loc['UZB'].sum()}. Cuba's overlap\nwith its neighbor Jamaica is {f['cuba_jamaica_overlap_pct']}%.",
                )
            ],
            **body,
        ),
        text([(930, MAP_H + 122, "Denmark sails like New Zealand")], **big),
        text(
            [
                (
                    930,
                    MAP_H + 138,
                    f"Rowing and sailing: {r['Denmark']}% of Denmark's medals,\n{r['New Zealand']}% of New Zealand's.",
                )
            ],
            **body,
        ),
    ]
    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            "By the sports it wins in, Cuba's closest Olympic match is Uzbekistan.",
            f"{f['closest_match_on_another_continent']} of {len(ids)} nations have their closest match on another continent",
        ],
        subtitle=[
            f"Each line links a nation to the one whose mix of medals by sport is most like its own. {len(ids)} nations with at least {MIN_MEDALS} medals, Summer Games 1992-2016.",
            "Blue: the match is on another continent. Grey: same continent. Percentages: the share of their medal mix the two have in common, sport by sport.",
        ],
        note=[
            "↔ each is the other's closest match; → one way only. Beside each pair: the sports they share most. A team medal counts once. Ties go to the same continent.",
            f"Geography still counts: if continents did not matter, about {f['expected_if_continents_shuffled']:.0f} of {len(ids)} matches would cross. Continents follow the Olympic associations, so Turkey is in Europe.",
            f"Cuba's next closest is Kazakhstan, at {f['cuba_kazakhstan_overlap_pct']}%. Russia includes the 1992 Unified Team. Medals later stripped may be included. Stops at 2016: later team records are incomplete.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
