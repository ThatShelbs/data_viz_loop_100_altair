"""Hexbin map: which sport is the best guess for an Olympian of a given height and weight."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DX, DY = 7, 5  # hexagon pitch: 7 kg across, 5 cm between rows
PX = 8.1  # pixels per kg
PY = PX * DX * np.sqrt(3) / 2 / DY  # pixels per cm that make the hexagons regular
MIN_N = 20
YDOM = (-36, 36)
XDOM = {"M": (-37, 57), "F": (-33, 43)}
SHORT = {
    "Running": "Run", "Jumping": "Jump", "Throwing": "Throw", "Swimming": "Swim",
    "Weightlifting": "Lift", "Wrestling": "Wrestle", "Basketball": "Basket",
    "Volleyball": "Volley", "Gymnastics": "Gym", "Rowing": "Row", "Canoeing": "Canoe",
    "Boxing": "Box", "Shooting": "Shoot", "Sailing": "Sail",
}  # fmt: skip


def discipline(sport, event):
    """Every sport as recorded, except track and field, which splits into five."""
    if sport != "Athletics":
        return sport
    if any(k in event for k in ("Throw", "Shot", "Discus", "Javelin", "Hammer")):
        return "Throwing"
    if "Jump" in event or "Vault" in event:
        return "Jumping"
    if "athlon" in event:
        return "Combined events"
    return "Walking" if "Walk" in event else "Running"


def nearest_cell(dw, dh):
    """Row and column of the nearest hexagon centre; the average body sits at (0, 0)."""
    options = []
    for odd in (0, 1):
        r = np.round((dh / DY - odd) / 2) * 2 + odd
        k = np.round(dw / DX - odd / 2) + odd / 2
        gap = (dw / DX - k) ** 2 + ((dh / DY - r) * np.sqrt(3) / 2) ** 2
        options.append((r, k, gap))
    even, odd = options
    first = even[2] <= odd[2]
    return np.where(first, even[0], odd[0]), np.where(first, even[1], odd[1])


def outline(cells, group):
    """Edges of the hexagons in `group` that no other member shares."""
    inside = set(zip(cells.r[group], cells.k[group]))
    a, b = DX / 2, DY * 2 / 3  # half width, centre-to-tip height
    corner = [(0, b), (a, b / 2), (a, -b / 2), (0, -b), (-a, -b / 2), (-a, b / 2)]
    neighbour = [(1, 0.5), (0, 1), (-1, 0.5), (-1, -0.5), (0, -1), (1, -0.5)]
    rows = []
    for r, k in sorted(inside):
        for i, (dr, dk) in enumerate(neighbour):
            if (r + dr, k + dk) not in inside:
                (x1, y1), (x2, y2) = corner[i], corner[(i + 1) % 6]
                x, y = k * DX, r * DY
                rows.append({"x": x + x1, "y": y + y1, "x2": x + x2, "y2": y + y2})
    return pd.DataFrame(rows)


o = pd.read_parquet("data/olympics.parquet")
o = o[(o.season == "Summer") & o.year.between(1992, 2016)]
known = o[o.height.notna() & o.weight.notna()]
people = known.sort_values(["id", "year", "event"]).drop_duplicates("id").copy()
people["group"] = [discipline(s, e) for s, e in zip(people.sport, people.event)]

cells, every, facts = {}, {}, {"athletes": int(o.id.nunique()), "athletes_with_size": len(people)}
facts["coverage_pct"] = round(100 * len(people) / o.id.nunique(), 1)
facts["groups"] = int(people.group.nunique())
for sex in "MF":
    p = people[people.sex == sex].copy()
    mean_h, mean_w = p.height.mean(), p.weight.mean()
    dw, dh = p.weight - mean_w, p.height - mean_h
    p["r"], p["k"] = nearest_cell(dw.to_numpy(), dh.to_numpy())
    c = p.groupby(["r", "k", "group"]).size().rename("m").reset_index()
    c = c.sort_values(["m", "group"], ascending=[False, True])
    by = c.groupby(["r", "k"])
    t = c.drop_duplicates(["r", "k"]).set_index(["r", "k"])
    t["n"], t["kinds"] = by.m.sum(), by.size()
    t["second"] = by.m.apply(lambda s: s.iloc[1] if len(s) > 1 else 0)
    t["rivals"] = by.m.apply(lambda s: (s == s.iloc[0] - 1).sum())
    t = t.reset_index()
    t["share"] = t.m / t.n
    # Guess each athlete from the others in the cell only: a tie is split evenly,
    # and an athlete alone in a cell cannot be guessed.
    ahead, tied = t.m - 1 > t.second, (t.m - 1 == t.second) & (t.m > 1)
    t["loo"] = np.select([(t.m > 1) & ahead, tied], [t.m, t.m / (1 + t.rivals)], 0)
    t["x"], t["y"] = t.k * DX, t.r * DY
    t["name"] = t.group.map(lambda g: SHORT.get(g, g))
    t["pct"] = (100 * t.share).round().astype(int).astype(str) + "%"
    ring = (t.r.abs() + (t.k.abs() - t.r.abs() / 2).clip(lower=0)).round()
    t["centre"] = ring <= 1
    t["edge"] = np.hypot(t.x / dw.std(), t.y / dh.std()) >= 3
    every[sex] = t
    all_edge = t[t.edge]
    t = t[t.n >= MIN_N].reset_index(drop=True)
    cells[sex] = t
    centre, edge, mid = t[t.centre], t[t.edge], t[(t.r == 0) & (t.k == 0)].iloc[0]
    other = t[~t.centre & ~t.edge]
    facts[sex] = {
        "athletes": len(p),
        "mean_height_cm": round(mean_h, 1),
        "mean_weight_kg": round(mean_w, 1),
        "sd_height_cm": round(dh.std(), 1),
        "sd_weight_kg": round(dw.std(), 1),
        "hexagons": len(t),
        "drawn_athletes_pct": round(100 * t.n.sum() / len(p), 1),
        "all_right_pct": round(100 * t.m.sum() / t.n.sum(), 2),
        "average_hexagons": len(centre),
        "average_athletes": int(centre.n.sum()),
        "average_right_pct": round(100 * centre.m.sum() / centre.n.sum(), 2),
        "extreme_hexagons": len(edge),
        "extreme_athletes": int(edge.n.sum()),
        "extreme_share_of_athletes_pct": round(100 * edge.n.sum() / len(p), 1),
        "extreme_athletes_all_cells": int(all_edge.n.sum()),
        "extreme_athletes_not_drawn": int(all_edge.n.sum() - edge.n.sum()),
        "extreme_all_cells_share_of_athletes_pct": round(100 * all_edge.n.sum() / len(p), 1),
        "other_hexagons_half_right_or_more": int((other.share >= 0.5).sum()),
        "other_hexagons_highest_pct": round(100 * other.share.max(), 1),
        "extreme_right_pct": round(100 * edge.m.sum() / edge.n.sum(), 2),
        "extreme_right_pct_leave_one_out": round(100 * edge["loo"].sum() / edge.n.sum(), 1),
        "average_right_pct_leave_one_out": round(100 * centre["loo"].sum() / centre.n.sum(), 1),
        "central_hexagon_top": mid.group,
        "central_hexagon_top_pct": round(100 * mid.share, 1),
        "central_hexagon_groups": int(mid.kinds),
        "groups": int(p.group.nunique()),
    }
both = pd.concat(cells.values())
for key, part in (("average", both[both.centre]), ("extreme", both[both.edge])):
    facts[f"{key}_right_pct"] = round(100 * part.m.sum() / part.n.sum(), 2)
    facts[f"{key}_right_pct_leave_one_out"] = round(100 * part["loo"].sum() / part.n.sum(), 1)
    facts[f"{key}_athletes"] = int(part.n.sum())
wide = pd.concat(every.values())
wide = wide[wide.edge]
missing = int(wide.n.sum()) - facts["extreme_athletes"]
facts["extreme_athletes_all_cells"] = int(wide.n.sum())
facts["extreme_athletes_not_drawn"] = missing
facts["extreme_not_drawn_pct"] = round(100 * missing / wide.n.sum(), 1)
facts["extreme_right_pct_all_cells"] = round(100 * wide.m.sum() / wide.n.sum(), 1)
facts["extreme_right_pct_all_cells_leave_one_out"] = round(
    100 * wide["loo"].sum() / wide.n.sum(), 1
)
facts["other_hexagons_half_right_or_more"] = sum(
    facts[sex]["other_hexagons_half_right_or_more"] for sex in "MF"
)
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8", newline="\n")

ss.enable()
HEX = "M0,-1L0.866,-0.5L0.866,0.5L0,1L-0.866,0.5L-0.866,-0.5Z"
RADIUS = PX * DX / np.sqrt(3)
# Stops sit on the ramp's own swatches: share 0 is 85% along the ramp, share 1 is its dark end.
STOPS = [0.85, *(i / 10 for i in range(8, -1, -1))]
COLOR = alt.Scale(
    type="linear",
    domain=[1 - t / 0.85 for t in STOPS],
    range=[ss.ramp_color(t) for t in STOPS],
    interpolate="rgb",
)


def panel(sex, heading):
    t, f = cells[sex], facts[sex]
    lo, hi = XDOM[sex]
    x = alt.X(
        "x:Q",
        scale=alt.Scale(domain=[lo, hi], nice=False),
        title="Weight compared with the average",
        axis=alt.Axis(
            values=list(range(-30, 51, 10)),
            grid=False,
            labelExpr=f"datum.value == 0 ? ['Average', '{f['mean_weight_kg']:.0f} kg'] : "
            "(datum.value > 0 ? '+' : '\u2212') + abs(datum.value) + ' kg'",
        ),
    )
    y = alt.Y(
        "y:Q",
        scale=alt.Scale(domain=list(YDOM), nice=False),
        title="Height compared with the average" if sex == "M" else None,
        axis=alt.Axis(
            values=list(range(-30, 31, 10)),
            grid=False,
            labelExpr=f"datum.value == 0 ? ['Average', '{f['mean_height_cm']:.0f} cm'] : "
            "(datum.value > 0 ? '+' : '\u2212') + abs(datum.value) + ' cm'",
        ),
    )
    zero = pd.DataFrame({"x": [0], "y": [0]})
    cross = alt.Chart(zero).mark_rule(color=ss.MIST, strokeWidth=1.5)
    hexes = (
        alt.Chart(t[["x", "y", "share"]])
        .mark_point(shape=HEX, size=(2 * RADIUS - 2.5) ** 2, filled=True, opacity=1)
        .encode(x=x, y=y, color=alt.Color("share:Q", scale=COLOR, legend=None))
    )
    ink = alt.condition("datum.share >= 0.47", alt.value(ss.WHITE), alt.value(ss.INK))
    label = alt.Chart(t[["x", "y", "share", "name", "pct"]]).encode(x=x, y=y, color=ink)
    names = label.mark_text(dy=-6, fontSize=11.5, fontWeight=600).encode(text="name:N")
    shares = label.mark_text(dy=10, fontSize=11).encode(text="pct:N")
    edges = pd.concat([outline(t, t.centre), outline(t, t.edge)])
    border = (
        alt.Chart(edges)
        .mark_rule(color=ss.INK, strokeWidth=3, strokeCap="round")
        .encode(x=x, y=y, x2="x2:Q", y2="y2:Q")
    )

    def words(px, py, text, size, color, weight="normal"):
        return (
            alt.Chart(pd.DataFrame({"x": [px], "y": [py]}))
            .mark_text(
                align="left", baseline="top", text=text, fontSize=size, color=color,
                fontWeight=weight, lineHeight=size + 5,
            )
            .encode(x=x, y=y)
        )  # fmt: skip

    left, right, low = lo + 1, {"M": 30, "F": 21}[sex], -11.5
    color = ss.SEX[sex]
    n, total = f["central_hexagon_groups"], f["groups"]
    found = f"all {total}" if n == total else f"{n} of the {total}"
    notes = [
        words(left, 35.5, heading, 20, color, "bold"),
        words(left, 31, f"Average build: {f['average_right_pct']:.0f}% right", 15, ss.INK, "bold"),
        words(
            left,
            28.6,
            [
                "The seven outlined middle cells",
                f"hold {f['average_athletes']:,} athletes. At the",
                f"very centre, {found} sports",
                "are represented.",
            ],
            13,
            ss.SLATE,
        ),
        words(
            right, low, f"Extreme build: {f['extreme_right_pct']:.0f}% right", 15, ss.INK, "bold"
        ),
        words(
            right,
            low - 2.4,
            [
                f"The {f['extreme_hexagons']} outlined outer cells",
                f"hold {f['extreme_athletes']:,} athletes, {f['extreme_share_of_athletes_pct']:.0f}%",
                f"of all {heading.lower()}. Another {f['extreme_athletes_not_drawn']}",
                "are in cells too sparse to draw.",
            ],
            13,
            ss.SLATE,
        ),
    ]
    layers = [cross.encode(x=x), cross.encode(y=y), hexes, border, names, shares, *notes]
    return alt.layer(*layers).properties(width=(hi - lo) * PX, height=(YDOM[1] - YDOM[0]) * PY)


chart = alt.hconcat(panel("M", "Men"), panel("F", "Women"), spacing=24)
chart = ss.finish(
    chart,
    title=[
        "The best guess of an Olympian's sport from height and weight is right",
        f"{facts['average_right_pct']:.0f}% of the time for an average build "
        f"and {facts['extreme_right_pct']:.0f}% for an extreme build",
    ],
    subtitle=[
        "Each hexagon groups athletes of similar height and weight, and names their most common "
        "sport with its share. Darker means easier to guess.",
        f"{facts['athletes_with_size']:,} athletes at the Summer Games of 1992-2016. "
        "Track and field is split into running, walking, jumping, throwing and combined events.",
        "The title combines men and women; the panels show each separately.",
    ],
    note=[
        "Cells are 7 kg wide with rows 5 cm apart. Extreme: at least 3 standard deviations from "
        "the average, height and weight combined.",
        f"Cells with fewer than {MIN_N} athletes are not drawn, and the extreme figures "
        f"cover drawn cells only. That leaves out {facts['extreme_athletes_not_drawn']} of the "
        f"{facts['extreme_athletes_all_cells']:,} athletes of extreme build "
        f"({facts['extreme_not_drawn_pct']:.0f}%).",
        f"Height and weight are known for {facts['coverage_pct']:.0f}% of athletes. "
        "Each athlete counts once, at their first Games in the period.",
        "Lift is weightlifting. Bigger sports are likelier "
        "to be the most common. Stops at 2016 because body-size records are sparse from 2020.",
    ],
)
ss.save(chart, HERE)
