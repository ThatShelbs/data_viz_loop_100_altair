"""Whole Olympic careers as an iceberg: slab area is the share of athletes by best outcome."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H = 1240, 850
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)

# Silhouette of the berg in pixels: y, left edge, right edge
SHAPE = np.array(
    [
        (0, 452, 470),
        (34, 424, 492),
        (62, 372, 508),
        (96, 352, 566),
        (128, 306, 584),
        (170, 288, 634),
        (205, 240, 650),
        (262, 214, 716),
        (300, 140, 772),
        (372, 104, 800),
        (440, 122, 812),
        (510, 96, 776),
        (585, 158, 762),
        (650, 196, 690),
        (715, 282, 668),
        (770, 332, 596),
        (820, 428, 520),
    ],
    dtype=float,
)


def careers() -> pd.DataFrame:
    """One row per athlete who debuted 1948-2000, followed to 2016."""
    o = pd.read_parquet("data/olympics.parquet")
    o = o[(o.sport != "Art Competitions") & (o.year != 1906) & (o.year <= 2016)]
    o = o.assign(
        medal_any=o.medal.notna().astype("int64"),
        gold=(o.medal == "Gold").fillna(False).astype("int64"),
    ).sort_values(["id", "year"], kind="stable")
    a = o.groupby("id").agg(
        debut=("year", "min"),
        games=("games", "nunique"),
        events=("event", "nunique"),
        medal_any=("medal_any", "max"),
        gold=("gold", "max"),
        noc=("noc", "first"),
    )
    a = a[a.debut.between(1948, 2000)].copy()
    none, once = a.medal_any == 0, a.games == 1
    a["slab"] = np.select(
        [a.gold == 1, a.medal_any == 1, none & ~once, none & once & (a.events > 1)],
        ["gold", "silver_bronze", "returned", "once_several"],
        "once_one_event",
    )
    a["once_no_medal"] = none & once
    return a


def edges(y):
    return np.interp(y, SHAPE[:, 0], SHAPE[:, 1]), np.interp(y, SHAPE[:, 0], SHAPE[:, 2])


def cut_heights(shares):
    """Heights at which horizontal cuts leave slabs whose areas match the shares."""
    y = np.linspace(0, SHAPE[-1, 0], 20001)
    left, right = edges(y)
    width = right - left
    area = np.concatenate([[0], np.cumsum((width[1:] + width[:-1]) / 2)])
    return np.interp(np.concatenate([[0], np.cumsum(shares)]), area / area[-1], y)


def words(x, y, text, size=14, color=ss.SLATE, bold=False, align="left"):
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y]}))
        .mark_text(
            text=text,
            fontSize=size,
            color=color,
            align=align,
            baseline="middle",
            fontWeight="bold" if bold else "normal",
        )
        .encode(x=X, y=Y)
    )


def rule(x, y, x2, y2, color=ss.SLATE, width=1.0):
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y], "x2": [x2], "y2": [y2]}))
        .mark_rule(color=color, strokeWidth=width)
        .encode(x=X, y=Y, x2="x2:Q", y2="y2:Q")
    )


def main() -> None:
    ss.enable()
    a = careers()
    order = ["gold", "silver_bronze", "returned", "once_several", "once_one_event"]
    counts = a.slab.value_counts().reindex(order)
    shares = counts / len(a)
    size = a.noc.map(a.groupby("noc").size()).astype(int)

    def once(mask):
        return round(100 * float(a.once_no_medal[mask].mean()), 1)

    groups = {
        "small": once(size <= 100),
        "large": once(size > 2000),
        "soviet": once(a.noc == "URS"),
        "d1948_1964": once(a.debut <= 1964),
        "d1968_1984": once(a.debut.between(1965, 1984)),
        "d1988_2000": once(a.debut >= 1985),
    }
    facts = {
        "athletes": len(a),
        "count": {k: int(v) for k, v in counts.items()},
        "share_pct": {k: round(100 * float(v), 1) for k, v in shares.items()},
        "once_no_medal_pct": once(a.debut > 0),
        "once_no_medal_count": int(a.once_no_medal.sum()),
        "any_medal_pct": round(100 * float((a.medal_any == 1).mean()), 1),
        "no_medal_pct": round(100 * float((a.medal_any == 0).mean()), 1),
        "once_no_medal_pct_by_group": groups,
        "small_nations": int((a.groupby("noc").size() <= 100).sum()),
        "large_nations": int((a.groupby("noc").size() > 2000).sum()),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    cuts = cut_heights(shares.to_numpy())
    water, deep = cuts[2], cuts[3]
    fills = [ss.INK, ss.SLATE, ss.SKY, ss.BLUE, ss.BLUE]
    sea = pd.DataFrame({"x": [0], "x2": [W], "y": [water], "y2": [H]})
    layers = [
        alt.Chart(sea).mark_rect(color=ss.CLOUD).encode(x=X, x2="x2:Q", y=Y, y2="y2:Q"),
        rule(0, water, W, water, ss.SKY, 2),
    ]
    for i, fill in enumerate(fills):
        inner = SHAPE[(SHAPE[:, 0] > cuts[i]) & (SHAPE[:, 0] < cuts[i + 1]), 0]
        ys = np.concatenate([[cuts[i]], inner, [cuts[i + 1]]])
        left, right = edges(ys)
        ring = pd.DataFrame({"x": [*right, *left[::-1]], "y": [*ys, *ys[::-1]]})
        ring["o"] = range(len(ring))
        layers.append(
            alt.Chart(ring)
            .mark_line(filled=True, color=fill, strokeWidth=0, interpolate="linear-closed")
            .encode(x=X, y=Y, order="o:Q")
        )
    for y in cuts[1:5]:
        left, right = edges(y)
        layers.append(rule(left, y, right, y, ss.WHITE, 2.5))

    pct = {k: f"{100 * v:.0f}%" for k, v in shares.items()}
    mid = [(cuts[i] + cuts[i + 1]) / 2 for i in range(5)]
    cx = 455
    total = facts["once_no_medal_pct"]
    bx, px = 850, 880
    layers += [
        rule(500, 52, 560, 52),
        words(568, 52, f"{pct['gold']} won gold", 16, ss.INK, True),
        words(cx, mid[1] - 11, pct["silver_bronze"], 24, ss.WHITE, True, "center"),
        words(cx, mid[1] + 14, "won silver or bronze, never gold", 14, ss.WHITE, align="center"),
        words(cx, mid[2] - 12, pct["returned"], 26, ss.INK, True, "center"),
        words(cx, mid[2] + 14, "came back at least once, no medal", 15, ss.INK, align="center"),
        words(cx, mid[3] - 12, pct["once_several"], 26, ss.WHITE, True, "center"),
        words(cx, mid[3] + 14, "one Games, several events, no medal", 15, ss.WHITE, align="center"),
        words(cx, mid[4] - 50, pct["once_one_event"], 64, ss.WHITE, True, "center"),
        words(cx, mid[4] + 4, "one Games, one event, no medal", 19, ss.WHITE, True, "center"),
        words(8, water - 16, "Won a medal", 13, ss.SLATE, True),
        words(8, water + 18, "Never did", 13, ss.SLATE, True),
        words(px, water - 60, f"{facts['any_medal_pct']:.0f}%", 34, ss.INK, True),
        words(px, water - 28, "ever won an Olympic medal", 15),
        rule(bx, deep + 3, bx, SHAPE[-1, 0], ss.BLUE, 2),
        rule(bx - 10, deep + 3, bx, deep + 3, ss.BLUE, 2),
        rule(bx - 10, SHAPE[-1, 0], bx, SHAPE[-1, 0], ss.BLUE, 2),
        words(px, deep + 32, f"{total:.0f}%", 58, ss.BLUE, True),
        words(px, deep + 76, "went to one Games", 18, ss.INK, True),
        words(px, deep + 100, "and won no medal", 18, ss.INK, True),
        words(px, deep + 124, f"{facts['once_no_medal_count']:,} of {len(a):,} athletes", 14),
    ]
    table = [
        ("That share by country", None),
        ("Countries with 100 athletes or fewer", "small"),
        ("Countries with more than 2,000", "large"),
        ("Soviet Union", "soviet"),
        ("That share by first Games", None),
        ("1948-1964", "d1948_1964"),
        ("1968-1984", "d1968_1984"),
        ("1988-2000", "d1988_2000"),
    ]
    y = deep + 172
    for label, key in table:
        if key is None:
            y += 8 if label.endswith("Games") else 0
            layers.append(words(px, y, label, 14, ss.INK, True))
        else:
            layers.append(words(px, y, label, 14))
            layers.append(words(1210, y, f"{groups[key]:.0f}%", 14, ss.INK, True, "right"))
        y += 25

    chart = ss.finish(
        alt.layer(*layers).properties(width=W, height=H),
        title="Six in ten Olympians go to one Games and never win a medal",
        subtitle=[
            f"Best result of a whole Olympic career, for all {len(a):,} athletes who first competed at the Summer or Winter Games of 1948-2000.",
            "The area of each slab is its share of athletes.",
        ],
        note=[
            "Careers are followed to 2016. A team medal counts for every member. Art Competitions are left out, and so are athletes who first competed before 1948.",
            "Countries are grouped by how many of these athletes they sent; an athlete counts for the first country represented. Shares are rounded, so they may not add up exactly.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
