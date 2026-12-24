"""Round 095: paired Voronoi treemaps, Finland's medals by sport against Africa's by nation."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
PX_PER_MEDAL = 510  # area of one medal, square pixels, the same in both circles
WIDTH, HEIGHT = 1420, 690
CY = 345
PERIODS = [(1906, 1952), (1956, 1996), (1998, 2026)]


# ---------- medals ----------
def load():
    table = pd.read_parquet(DATA / "medal_table.parquet")
    entries = pd.read_parquet(DATA / "olympics.parquet")
    noc = pd.read_csv(DATA / "reference" / "noc.csv", dtype={"iso_numeric": str})
    africa = noc[noc.continent == "Africa"]
    won = entries[entries.medal.notna()].drop_duplicates()
    keys = ["games", "noc", "sport", "event", "medal"]
    events = won.groupby(keys).size().reset_index(name="people")
    # One row per medal; Finland shared the 1948 pommel horse gold three ways (three medals).
    events["n"] = 1
    horse = (
        (events.games == "1948 Summer")
        & (events.noc == "FIN")
        & events.event.str.contains("Pommelled Horse")
    )
    events.loc[horse, "n"] = events.loc[horse, "people"]

    art = events[events.sport == "Art Competitions"].groupby(["games", "noc"]).n.sum()
    both = table[(table.noc == "FIN") | table.noc.isin(africa.noc)].copy()
    both["art"] = [int(art.get((g, n), 0)) for g, n in zip(both.games, both.noc)]
    both["medals"] = both.total - both.art
    both["noc"] = both.noc.replace({"UAR": "EGY"})
    both["side"] = np.where(both.noc == "FIN", "Finland", "Africa")

    fin = events[(events.noc == "FIN") & (events.sport != "Art Competitions")].copy()
    fin["season"] = fin.games.str.split().str[1]
    sports = fin.groupby(["season", "sport"]).n.sum().reset_index()
    by_season = both[both.side == "Finland"].groupby("season").medals.sum()
    missing = by_season - sports.groupby("season").n.sum()
    assert missing["Summer"] == 0
    sports.loc[len(sports)] = ["Winter", "Sport not recorded", int(missing["Winter"])]
    return both, sports, africa


# ---------- power diagram ----------
def clip(poly, a, b):
    """Keep the part of a convex polygon where a.x <= b."""
    d = poly @ a - b
    if (d <= 0).all():
        return poly
    if (d > 0).all():
        return poly[:0]
    nxt, dn = np.roll(poly, -1, axis=0), np.roll(d, -1)
    out = []
    for p, q, u, v in zip(poly, nxt, d, dn):
        if u <= 0:
            out.append(p)
        if (u <= 0) != (v <= 0):
            out.append(p + (q - p) * u / (u - v))
    return np.array(out)


def area_centroid(poly):
    if len(poly) < 3:
        return 0.0, None
    x, y = poly.T
    xn, yn = np.roll(x, -1), np.roll(y, -1)
    c = x * yn - xn * y
    a = c.sum() / 2
    return abs(a), np.array([((x + xn) * c).sum(), ((y + yn) * c).sum()]) / (6 * a)


def cells(sites, w, border):
    out = []
    sq = (sites**2).sum(1)
    for i in range(len(sites)):
        poly = border
        for j in np.argsort(((sites - sites[i]) ** 2).sum(1)):
            if j == i or len(poly) == 0:
                continue
            poly = clip(poly, 2 * (sites[j] - sites[i]), sq[j] - sq[i] - w[j] + w[i])
        out.append(poly)
    return out


def voronoi_treemap(sites, values):
    """Move sites to cell centres, then tune weights until each area matches its value."""
    target = np.asarray(values, float) * PX_PER_MEDAL
    t = np.linspace(0, 2 * np.pi, 145)[:-1]
    # radius of the 144-gon whose area is exactly the total
    r = np.sqrt(target.sum() / (72 * np.sin(2 * np.pi / 144)))
    border = np.c_[r * np.cos(t), r * np.sin(t)]
    sites, w = np.array(sites, float) * r, target / np.pi
    for step in range(260):
        polys = cells(sites, w, border)
        ac = [area_centroid(p) for p in polys]
        areas = np.array([a for a, _ in ac])
        if step > 90 and (abs(areas / target - 1)).max() < 0.004:
            break
        if step < 90:
            for i, (_, c) in enumerate(ac):
                if c is not None:
                    sites[i] += 0.5 * (c - sites[i])
        w += 0.35 * (target - areas)
    return polys, float(abs(areas / target - 1).max()), r


def label_spot(poly, centre, width, height):
    """Place a label box inside a cell: enough clearance first, then close to the centre."""
    edge = np.roll(poly, -1, axis=0) - poly
    normal = np.c_[-edge[:, 1], edge[:, 0]] / np.hypot(*edge.T)[:, None]
    if ((centre - poly) * normal).sum(1).mean() < 0:
        normal = -normal
    lo, hi = poly.min(0), poly.max(0)
    grid = np.stack(np.meshgrid(*[np.linspace(a, b, 41) for a, b in zip(lo, hi)]), -1)
    points = np.vstack([centre, grid.reshape(-1, 2)])
    reach = np.abs(normal[:, 0]) * width / 2 + np.abs(normal[:, 1]) * height / 2
    gap = ((points[:, None] - poly[None]) * normal[None]).sum(2) - reach[None]
    clearance = gap.min(1)
    score = 6 * np.minimum(clearance, 6) - np.hypot(*(points - centre).T)
    best = int(score.argmax())
    return points[best], float(clearance[best])


NAMES = {
    "Athletics": "Track and field",
    "Cross Country Skiing": "Cross-country skiing",
    "Speed Skating": "Speed skating",
    "Ski Jumping": "Ski jumping",
    "Nordic Combined": "Nordic combined",
    "Ice Hockey": "Ice hockey",
    "Modern Pentathlon": "Modern pentathlon",
    "Figure Skating": "Figure skating",
}


def main():
    ss.enable()
    both, sports, africa = load()
    totals = both.groupby("side").medals.sum()
    nations = both[both.side == "Africa"].groupby("noc").medals.sum().reset_index()
    nations = nations[nations.medals > 0].merge(africa, on="noc")
    nations = nations.sort_values("medals", ascending=False).reset_index(drop=True)
    sports = sports.sort_values(["n", "season", "sport"], ascending=[False, True, True])
    sports = sports.reset_index(drop=True)
    assert sports.n.sum() == totals["Finland"] and nations.medals.sum() == totals["Africa"]

    # Starting positions: Africa by geography; Finland with summer left, winter right.
    geo = np.c_[(nations.lon - 17) / 48, -(nations.lat - 3) / 48]
    rng = np.random.default_rng(95)
    fx = np.where(sports.season == "Summer", -0.36, 0.5) + rng.uniform(-0.28, 0.28, len(sports))
    fy = rng.uniform(-0.75, 0.75, len(sports))
    fin_polys, fin_err, r_fin = voronoi_treemap(np.c_[fx, fy], sports.n)
    afr_polys, afr_err, r_afr = voronoi_treemap(geo, nations.medals)
    assert max(fin_err, afr_err) < 0.02, (fin_err, afr_err)

    cx = {"Finland": 285, "Africa": 865}
    shape_rows, label_rows = [], []
    unlabelled = {"Finland": [], "Africa": []}

    def add(side, polys, names, values, seasons):
        for k, (poly, name, n, season) in enumerate(zip(polys, names, values, seasons)):
            closed = np.vstack([poly, poly[:1]])
            for o, (x, y) in enumerate(closed):
                shape_rows.append((f"{side}{k}", o, x + cx[side], y + CY, season))
            if n < 5:
                unlabelled[side].append((name, int(n)))
                continue
            _, c = area_centroid(poly)
            big = n >= 60
            size = 19 if big else 14 if n >= 20 else 12 if n >= 10 else 11
            words = [name] if big and len(name) < 16 else name.split(" ")
            if name == "Cross-country skiing":
                words = ["Cross-country", "skiing"]
            lines = [*words, str(n)]
            step = size * 1.2
            box = 0.53 * size * max(map(len, lines)), step * len(lines)
            c, clearance = label_spot(poly, c, *box)
            if clearance < 1.5:
                unlabelled[side].append((name, int(n)))
                continue
            for i, line in enumerate(lines):
                y = c[1] + CY + (i - (len(lines) - 1) / 2) * step
                ink = "ink" if season == "Winter" else "white"
                label_rows.append((c[0] + cx[side], y, line, size, ink))

    fin_names = [NAMES.get(s, s) for s in sports.sport]
    add("Finland", fin_polys, fin_names, sports.n, sports.season)
    add("Africa", afr_polys, nations.name, nations.medals, ["Summer"] * len(nations))
    shapes = pd.DataFrame(shape_rows, columns=["cell", "o", "x", "y", "season"])
    labels = pd.DataFrame(label_rows, columns=["x", "y", "text", "size", "ink"])

    # ---------- facts ----------
    def span(side, lo, hi):
        d = both[(both.side == side) & both.year.between(lo, hi)]
        return int(d.medals.sum())

    periods = {
        f"{lo}-{hi}": {s: span(s, lo, hi) for s in ("Finland", "Africa")} for lo, hi in PERIODS
    }
    last5 = [2008, 2012, 2016, 2020, 2024]
    afr5 = [span("Africa", y, y) for y in last5]
    fin5 = [span("Finland", y, y + 2) for y in last5]  # each Summer Games plus the next Winter
    african_nocs = africa[~africa.noc.isin(["UAR", "RHO"])]
    season = both[both.side == "Finland"].groupby("season").medals.sum()
    facts = {
        "finland_medals": int(totals["Finland"]),
        "africa_medals": int(totals["Africa"]),
        "lead": int(totals["Finland"] - totals["Africa"]),
        "finland_summer": int(season["Summer"]),
        "finland_winter": int(season["Winter"]),
        "african_committees": len(african_nocs),
        "african_medal_nations": len(nations),
        "top3_african_medals": int(nations.medals[:3].sum()),
        "top3_african_share_pct": round(100 * nations.medals[:3].sum() / totals["Africa"], 1),
        "periods": periods,
        "africa_last_five_summers": afr5,
        "africa_mean_last_five_summers": sum(afr5) / 5,
        "finland_same_four_year_cycles": fin5,
        "finland_mean_per_cycle": sum(fin5) / 5,
        "finland_1906_medals": span("Finland", 1906, 1906),
        "finland_without_1906": int(totals["Finland"] - span("Finland", 1906, 1906)),
        "art_medals_excluded": both.groupby("side").art.sum().astype(int).to_dict(),
        "finland_sport_not_recorded": int(sports[sports.sport == "Sport not recorded"].n.sum()),
        "finland_by_sport": {f"{a}, {b}": int(n) for a, b, n in sports.values.tolist()},
        "africa_by_nation": dict(zip(nations.name, nations.medals.astype(int).tolist())),
        "african_nations_without_medal": len(african_nocs) - len(nations),
        "unlabelled_cells": unlabelled,
        "max_area_error_pct": round(100 * max(fin_err, afr_err), 2),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=1), encoding="utf-8", newline="\n")

    # ---------- chart ----------
    X = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)
    Y = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)
    layers = []
    for name, color in ss.SEASON.items():
        layers.append(
            alt.Chart(shapes[shapes.season == name])
            .mark_line(filled=True, fill=color, stroke=ss.WHITE, strokeWidth=2.5)
            .encode(x=X, y=Y, detail="cell:N", order="o:Q")
        )

    def text(rows, size, color=ss.INK, weight="normal", align="left"):
        d = pd.DataFrame(rows, columns=["x", "y", "text"])
        layers.append(
            alt.Chart(d)
            .mark_text(
                fontSize=size, color=color, fontWeight=weight, align=align, baseline="middle"
            )
            .encode(x=X, y=Y, text="text:N")
        )

    for (size, ink), d in labels.groupby(["size", "ink"]):
        color = ss.INK if ink == "ink" else ss.WHITE
        text(d[["x", "y", "text"]].values.tolist(), size, color, 600, "center")

    f = facts
    top = CY - max(r_fin, r_afr)
    text(
        [
            (cx["Finland"], top - 48, f"Finland: {f['finland_medals']} medals"),
            (cx["Africa"], top - 48, f"All of Africa: {f['africa_medals']} medals"),
        ],
        22,
        weight="bold",
        align="center",
    )
    text(
        [
            (cx["Finland"], top - 22, "One nation, split by sport"),
            (
                cx["Africa"],
                top - 22,
                f"{f['african_medal_nations']} medal-winning nations; "
                f"the other {f['african_nations_without_medal']} have none",
            ),
        ],
        14,
        ss.SLATE,
        align="center",
    )
    bottom = CY + max(r_fin, r_afr)
    text(
        [(cx["Finland"] - 16, bottom + 26, f"Summer Games {f['finland_summer']}")],
        14,
        ss.BLUE,
        "bold",
        "right",
    )
    text(
        [(cx["Finland"] + 34, bottom + 26, f"Winter Games {f['finland_winter']}")],
        14,
        ss.INK,
        "bold",
    )
    text(
        [(cx["Africa"], bottom + 26, f"Summer Games {f['africa_medals']}, Winter Games 0")],
        14,
        ss.BLUE,
        "bold",
        "center",
    )
    key = pd.DataFrame({"x": [cx["Finland"] + 20], "y": [bottom + 26]})
    layers.append(alt.Chart(key).mark_square(size=170, color=ss.SKY, opacity=1).encode(x=X, y=Y))

    # Side table: medals per period
    x0, c1, c2 = 1175, 1330, 1410
    y0 = 150
    text([(x0, y0, "Africa is catching up fast")], 16, weight="bold")
    text([(x0, y0 + 26, "Medals won in each period")], 13, ss.SLATE)
    text([(c1, y0 + 62, "Finland"), (c2, y0 + 62, "Africa")], 13, ss.INK, "bold", "right")
    rules = [y0 + 78]
    for i, (p, v) in enumerate(periods.items()):
        y = y0 + 102 + i * 42
        last = i == len(periods) - 1
        text([(x0, y, p)], 14, ss.INK if last else ss.SLATE, "bold" if last else "normal")
        for col, side in ((c1, "Finland"), (c2, "Africa")):
            text(
                [(col, y, str(v[side]))],
                18,
                ss.BLUE if last and side == "Africa" else ss.INK,
                "bold" if last else "normal",
                "right",
            )
        rules.append(y + 21)
    lines = pd.DataFrame({"x": x0, "x2": c2, "y": rules})
    layers.append(alt.Chart(lines).mark_rule(color=ss.MIST).encode(x=X, x2="x2:Q", y=Y))
    y1 = y0 + 262
    text([(x0, y1, "On course to overtake")], 16, weight="bold")
    body = [
        f"Africa trails by {f['lead']} medals. It has won",
        f"about {f['africa_mean_last_five_summers']:.0f} at each of the last five",
        f"Summer Games; Finland wins about {f['finland_mean_per_cycle']:.0f}",
        "in four years, Winter included.",
        "At that pace Africa goes ahead",
        "at the next Summer Games.",
    ]
    text([(x0, y1 + 26 + i * 20, s) for i, s in enumerate(body)], 13, ss.SLATE)

    afr_small = ", ".join(f"{name} {n}" for name, n in unlabelled["Africa"])
    fin_small = {}
    for name, n in unlabelled["Finland"]:  # figure skating has a Summer and a Winter cell
        fin_small[name.lower()] = fin_small.get(name.lower(), 0) + n
    fin_small.pop("sport not recorded")
    fin_small = ", ".join(f"{name} {n}" for name, n in fin_small.items())

    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=f"Finland has won more Olympic medals than all of Africa, {f['finland_medals']} to {f['africa_medals']}",
        subtitle=[
            f"One nation against {f['african_committees']}: medals from every Summer and Winter "
            "Games up to 2026. A team medal counts once.",
            "Every medal takes up the same area in both circles. "
            "Dark blue: Summer Games. Light blue: Winter Games.",
        ],
        note=[
            f"Unlabelled cells, with their medals. Africa: {afr_small}.",
            f"Finland: {fin_small}, and {f['finland_sport_not_recorded']} Winter medals from 2022 "
            "and 2026 whose sport the data does not record.",
            "Art competition medals are left out (Finland "
            f"{f['art_medals_excluded']['Finland']}, South Africa "
            f"{f['art_medals_excluded']['Africa']}). Finland's {f['finland_1906_medals']} medals "
            "from the 1906 Games, which the IOC does not recognise, are in; without them it "
            f"still leads, {f['finland_without_1906']} to {f['africa_medals']}.",
            "Egypt includes the United Arab Republic (1960 and 1964). "
            "South Africa was excluded from 1964 to 1988. No Winter Games medal has gone to Africa.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
