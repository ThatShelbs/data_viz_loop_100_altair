"""Seesaws: how far apart two Olympic partners' weights are, against two rivals in the same event."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
TEAM = ["year", "season", "event", "noc", "team"]

o = pd.read_parquet("data/olympics.parquet")
o = o[o.year <= 2016].drop_duplicates()
names = pd.Series(o.event.unique())


def find(pattern):
    return names[names.str.contains(pattern, regex=True)].tolist()


SPORTS = {
    "Synchronized diving": find(r"^Diving .*Synchronized"),
    "Artistic swimming duet": ["Synchronized Swimming Women's Duet"],
    "Rowing pairs and doubles": find(r"^Rowing (?:Men|Women)'s (?:Coxless Pairs|Double Sculls)$"),
    "Canoe and kayak doubles": find(r"^Canoeing .*Doubles"),
    "Tennis doubles": find(r"^Tennis (?:Men|Women)'s Doubles$"),
    "Badminton doubles": find(r"^Badminton (?:Men|Women)'s Doubles$"),
    "Table tennis doubles": find(r"^Table Tennis (?:Men|Women)'s Doubles$"),
    "Beach volleyball": find(r"^Beach Volleyball"),
    "Two-person bobsleigh": find(r"^Bobsleigh (?:Men|Women)'s Two$"),
    "Two-person keelboat": find(r"^Sailing (?:Men's|Mixed) Two Person Keelboat$"),
    "Luge doubles": find(r"^Luge .*Doubles$"),
    "Two-person dinghy": find(r"^Sailing .*Two Person (?:Heavyweight )?Dinghy$"),
}


def measure(events, rng):
    """Mean gap between partners, and between athletes of different teams in the same event."""
    x = o[o.event.isin(events)]
    teams = x.groupby(TEAM).agg(
        n=("id", "nunique"), sexes=("sex", "nunique"), known=("weight", "count")
    )
    pairs = teams[(teams.n == 2) & (teams.sexes == 1)]
    keep = pairs[pairs.known == 2].reset_index()[TEAM]
    y = x.merge(keep, on=TEAM).sort_values([*TEAM, "id"], kind="stable")
    rows = []
    for (year, _), d in y.groupby(["year", "event"]):
        w = d.weight.to_numpy().reshape(-1, 2)
        if len(w) < 3:
            continue
        gaps = np.abs(w[:, None, :, None] - w[None, :, None, :]).mean(axis=(2, 3))
        rivals = (gaps.sum(axis=1) - np.diag(gaps)) / (len(w) - 1)
        rows += [(year, a.max(), a.min(), r) for a, r in zip(w, rivals)]
    p = pd.DataFrame(rows, columns=["year", "heavy", "light", "rivals"])
    p["gap"] = p.heavy - p.light
    by_games = p.groupby("year")[["gap", "rivals"]].sum().to_numpy()
    draws = by_games[rng.integers(0, len(by_games), (4000, len(by_games)))].sum(axis=1)
    lo, hi = np.percentile(100 * draws[:, 0] / draws[:, 1], [2.5, 97.5])
    return {
        "pairs": len(p),
        "all_same_sex_pairs": len(pairs),
        "first": int(p.year.min()),
        "last": int(p.year.max()),
        "heavier_kg": round(p.heavy.mean(), 1),
        "lighter_kg": round(p.light.mean(), 1),
        "partner_gap_kg": round(p.gap.mean(), 1),
        "rival_gap_kg": round(p.rivals.mean(), 1),
        "gap_index": round(100 * p.gap.mean() / p.rivals.mean(), 1),
        "gap_index_ci95": [round(lo, 1), round(hi, 1)],
        "difference_pct": round(100 * p.gap.mean() / p.rivals.mean() - 100),
    }


rng = np.random.default_rng(48)
stats = {k: measure(v, rng) for k, v in SPORTS.items()}
order = sorted(stats, key=lambda k: stats[k]["gap_index"])

# Disclosed in insight.md: each dinghy event alone, and the two-person sailing classes not drawn
side = np.random.default_rng(480)
dinghy_events = {e: measure([e], side) for e in SPORTS["Two-person dinghy"]}
other_sailing = {
    "Skiff": measure(find(r"^Sailing .*Skiff$"), side),
    "Multihull": measure(find(r"^Sailing Mixed Multihull$"), side),
}

# Check on rowing: compare partners with compatriots who rowed in the other kind of boat
r = o[o.event.isin(SPORTS["Rowing pairs and doubles"])].dropna(subset=["weight"])
m = r.merge(r, on=["year", "noc", "sex"])
m = m[(m.event_x < m.event_y) & (m.id_x != m.id_y)]
total = sum(s["pairs"] for s in stats.values())
every = sum(s["all_same_sex_pairs"] for s in stats.values())
facts = {
    "by_sport": {k: stats[k] for k in order},
    "dinghy_by_event": dinghy_events,
    "sailing_classes_not_drawn": other_sailing,
    "pairs_total": total,
    "coverage_pct": round(100 * total / every),
    "first_year": min(s["first"] for s in stats.values()),
    "last_year": max(s["last"] for s in stats.values()),
    "rowing_compatriots_other_boat_gap_kg": round((m.weight_x - m.weight_y).abs().mean(), 1),
    "rowing_compatriots_comparisons": len(m),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

# Layout in pixels: 4 columns, 3 rows. A beam's end-to-end drop is 130 px at index 100.
CELL_W, CELL_H, HALF, DROP, CX, CY = 325, 350, 112, 130, 140, 206
W, H = 4 * CELL_W - 20, 3 * CELL_H - 35
beams, ghosts, discs, pivots, texts = [], [], [], [], []
for i, name in enumerate(order):
    s = stats[name]
    x0, y0 = (i % 4) * CELL_W, (i // 4) * CELL_H
    cx, cy = x0 + CX, y0 + CY
    d = s["difference_pct"]
    clear = s["gap_index_ci95"][1] < 100 or s["gap_index_ci95"][0] > 100
    color = ss.SLATE if not clear else ss.BLUE if d < 0 else ss.INK
    word = "No different" if not clear else f"{abs(d)}% {'closer' if d < 0 else 'further apart'}"
    tilt = DROP / 2 * s["gap_index"] / 100
    beams.append((cx - HALF, cy + tilt, cx + HALF, cy - tilt, color))
    ghosts.append((cx - HALF, cy + DROP / 2, cx + HALF, cy - DROP / 2))
    for side, kg in ((-1, s["heavier_kg"]), (1, s["lighter_kg"])):
        radius = np.sqrt(5.9 * kg)
        dx = 92 * side
        discs.append((cx + dx, cy - tilt * dx / HALF - radius - 3, np.pi * radius**2, kg, color))
    pivots += [(i, k, cx + a, cy + b) for k, (a, b) in enumerate([(0, 3), (-22, 92), (22, 92)])]
    texts.append((x0, y0 + 58, name, word, color, s))

beams = pd.DataFrame(beams, columns=["x", "y", "x2", "y2", "color"])
ghosts = pd.DataFrame(ghosts, columns=["x", "y", "x2", "y2"])
discs = pd.DataFrame(discs, columns=["x", "y", "size", "kg", "color"])
discs["label"] = discs.kg.map("{:.0f}".format)
pivots = pd.DataFrame(pivots, columns=["i", "k", "x", "y"])
pivots = pd.concat([pivots, pivots[pivots.k == 0].assign(k=3)])
labels = pd.DataFrame(
    [
        (x, y, n, w, c, f"{s['partner_gap_kg']} kg apart; rivals {s['rival_gap_kg']} kg")
        for x, y, n, w, c, s in texts
    ],
    columns=["x", "y", "name", "word", "color", "detail"],
)
ground = ghosts.assign(y=beams.index // 4 * CELL_H + CY + 93)
# Wedge between the two beams, one triangle on each side of the pivot
wedges = pd.DataFrame(
    [
        (f"{i}{e}", k, px, py, b.color)
        for i, (b, g) in enumerate(zip(beams.itertuples(), ghosts.itertuples()))
        for e, (bx, by, gy) in enumerate([(b.x, b.y, g.y), (b.x2, b.y2, g.y2)])
        for k, (px, py) in enumerate(
            [
                ((b.x + b.x2) / 2, (b.y + b.y2) / 2),
                (bx, by),
                (bx, gy),
                ((b.x + b.x2) / 2, (b.y + b.y2) / 2),
            ]
        )
    ],
    columns=["i", "k", "x", "y", "color"],
)
heads = pd.DataFrame(
    {
        "y": [r * CELL_H for r in range(3)],
        "text": [
            "Partners who move in time",
            "Partners who share a court",
            "Partners who share a sled or a sailing boat",
        ],
    }
)

X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)
COLOR = alt.Color("color:N", scale=None)


def text(data, field, dy=0, **style):
    return (
        alt.Chart(data)
        .mark_text(align="left", baseline="middle", dy=dy, **style)
        .encode(x=X, y=Y, text=f"{field}:N")
    )


def segments(data, **style):
    return alt.Chart(data).mark_rule(**style).encode(x=X, y=Y, x2="x2:Q", y2="y2:Q")


head_rules = pd.DataFrame({"x": 0, "x2": W, "y": heads.y + 16, "y2": heads.y + 16})
key = pd.DataFrame({"x": [CX + HALF + 6], "y": [CY - DROP / 2 - 3], "t": ["Rivals"]})
heavy = pd.DataFrame(
    {"x": [CX - 92, CX + 92], "y": [CY + 107] * 2, "t": ["Heavier partner", "Lighter partner"]}
)
ss.enable()
chart = alt.layer(
    segments(head_rules, color=ss.MIST, strokeWidth=1.5),
    text(heads.assign(x=0), "text", fontSize=15, fontWeight="bold", color=ss.SLATE),
    segments(ground.assign(y2=ground.y), color=ss.MIST, strokeWidth=2),
    alt.Chart(pivots)
    .mark_line(filled=True, fill=ss.SLATE, fillOpacity=0.35, strokeWidth=0)
    .encode(x=X, y=Y, detail="i:N", order="k:Q"),
    alt.Chart(wedges)
    .mark_line(filled=True, fillOpacity=0.22, strokeWidth=0)
    .encode(x=X, y=Y, detail="i:N", order="k:Q", fill=alt.Fill("color:N", scale=None)),
    segments(ghosts, color=ss.SLATE, strokeWidth=2, strokeDash=[5, 4]),
    segments(beams, strokeWidth=6, strokeCap="round").encode(color=COLOR),
    alt.Chart(discs)
    .mark_circle(opacity=1)
    .encode(x=X, y=Y, size=alt.Size("size:Q", scale=None), color=COLOR),
    alt.Chart(discs)
    .mark_text(color=ss.WHITE, fontWeight="bold", fontSize=15, baseline="middle")
    .encode(x=X, y=Y, text="label:N"),
    text(labels, "name", dy=-18, fontSize=14, fontWeight="bold", color=ss.INK),
    text(labels, "word", dy=7, fontSize=23, fontWeight="bold").encode(color=COLOR),
    text(labels, "detail", dy=31, fontSize=13, color=ss.SLATE),
    text(key, "t", fontSize=12, color=ss.SLATE),
    alt.Chart(heavy).mark_text(fontSize=12, color=ss.SLATE).encode(x=X, y=Y, text="t:N"),
).properties(width=W, height=H)

first, last = stats[order[0]], stats[order[-1]]
chart = ss.finish(
    chart,
    title=[
        f"Synchronized divers are {-first['difference_pct']}% closer in weight to their partner than to rivals;",
        f"two-person dinghy crews are {last['difference_pct']}% further apart",
    ],
    subtitle=[
        "Average weight gap between two Olympic partners of the same sex, against the gap between athletes on rival teams in the same event.",
        "The steeper the solid beam, the bigger the gap between partners. Dashed beam: the gap between rivals, drawn at the same tilt for every sport.",
        "Discs show the average weight of the heavier and the lighter partner, in kilograms.",
    ],
    note=[
        f"{total:,} pairs, {facts['first_year']}-{facts['last_year']}: {facts['coverage_pct']}% of same-sex pairs in these events; "
        "the rest lack a recorded weight or had too few rivals. A pair counts once per event and Games. Years vary by sport.",
        "Every difference except bobsleigh's is larger than chance would explain (95% intervals, resampling whole Games). "
        "Lightweight rowing and mixed-sex pairs are excluded.",
        "Keelboat and dinghy include open events when both sailors are the same sex. "
        "Two-person skiffs and multihulls are not shown.",
    ],
)
ss.save(chart, HERE)
