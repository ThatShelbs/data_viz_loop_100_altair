"""Chord diagram: Olympians who changed national team, split by whether the country or the athlete changed."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
R, CX, CY, W, H = 308, 600, 385, 1120, 770

SOVIET = "RUS UKR BLR KAZ LTU EST LAT UZB AZE MDA GEO ARM KGZ TJK TKM".split()
YUGO = "SCG SRB CRO SLO BIH MKD MNE KOS".split()
# Code changes caused by a state splitting, merging, renaming or being suspended: (from, to, first, last)
REDRAWN = (
    [(a, b, 1952, 2016) for a in ("URS", "EUN") for b in ["EUN", *SOVIET]]
    + [("RUS", b, 1920, 1936) for b in ("EST", "LAT", "LTU", "FIN", "POL")]
    + [(a, b, 1952, 2016) for a in ("GER", "FRG", "GDR", "SAA") for b in ("GER", "FRG", "GDR")]
    + [("BOH", "TCH", 1920, 1936), ("HUN", "TCH", 1920, 1936), ("AUT", "TCH", 1920, 1936)]
    + [("TCH", b, 1994, 2016) for b in ("CZE", "SVK")]
    + [(a, b, 1992, 2016) for a in ("YUG", "IOA", "SCG") for b in ["IOA", *YUGO]]
    + [("EGY", "UAR", 1960, 1960), ("UAR", "EGY", 1964, 1972), ("SYR", "UAR", 1960, 1960)]
    + [("UAR", "SYR", 1964, 1972), ("IND", "PAK", 1948, 1956), ("JPN", "KOR", 1948, 1948)]
    + [("GBR", "IRL", 1924, 1928), ("FRA", "ALG", 1964, 1964)]
    + [("AUS", "ANZ", 1908, 1912), ("ANZ", "AUS", 1920, 1924), ("ANZ", "NZL", 1920, 1924)]
    + [("NZL", "ANZ", 1908, 1912), ("MAL", "MAS", 1964, 1972), ("NBO", "MAS", 1964, 1964)]
    + [("SGP", "MAS", 1964, 1964), ("MAS", "SGP", 1968, 1968)]
    + [(a, "WIF", 1960, 1960) for a in ("JAM", "TTO", "BAR")]
    + [("WIF", b, 1964, 1972) for b in ("JAM", "TTO", "BAR")]
    + [("AHO", "ARU", 1988, 2016), ("AHO", "NED", 2012, 2016), ("AHO", "IOA", 2012, 2016)]
    + [("IOA", b, 2016, 2016) for b in ("ARU", "NED", "SSD")]
    + [("IOA", "TLS", 2004, 2004), ("KUW", "IOA", 2016, 2016), ("IND", "IOA", 2014, 2014)]
    + [("IOA", "IND", 2014, 2018), ("RHO", "ZIM", 1964, 1980), ("ZIM", "RHO", 1960, 1960)]
    + [("VNM", "VIE", 1980, 1996), ("SUD", "SSD", 2016, 2016), ("ALB", "KOS", 2016, 2016)]
)

NODES = [  # clockwise from the top
    ("URS", "Soviet Union", "s"),
    ("EUN", "Unified Team, 1992", "s"),
    ("RUS", "Russia", "s"),
    ("UKR", "Ukraine", "s"),
    ("BLR", "Belarus", "s"),
    ("KAZ", "Kazakhstan", "s"),
    ("XSU", "11 other ex-Soviet states", "s"),
    ("AFR", "Africa", "w"),
    ("ASO", "Asia and Oceania", "w"),
    ("AME", "Americas", "w"),
    ("EUR", "Rest of Europe", "w"),
    ("XYU", "Croatia, Slovenia, others", "y"),
    ("SRB", "Serbia", "y"),
    ("SCG", "Serbia and Montenegro", "y"),
    ("IOA", "Independents, 1992", "y"),
    ("YUG", "Yugoslavia", "y"),
    ("SVK", "Slovakia", "c"),
    ("CZE", "Czechia", "c"),
    ("TCH", "Czechoslovakia", "c"),
    ("GDR", "East Germany", "g"),
    ("GER", "Germany (to 1964, from 1992)", "g"),
    ("FRG", "West Germany", "g"),
]


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_parquet("data/olympics.parquet", columns=["id", "year", "season", "noc", "sport"])
    d = d[(d.year <= 2016) & (d.sport != "Art Competitions") & d.noc.notna() & (d.noc != "UNK")]
    d = d.assign(t=d.year + np.where(d.season == "Summer", 0.5, 0.0))
    d = d.drop_duplicates(["id", "t", "noc"])
    assert not d.duplicated(["id", "t"]).any(), "an athlete has two teams at one Games"
    d = d.sort_values(["id", "t"])
    d["prev"], d["prev_year"] = d.groupby("id").noc.shift(), d.groupby("id").year.shift()
    return d, d[d.prev.notna() & (d.prev != d.noc)].copy()


def node_of(code: str, year: int, continent: dict) -> str:
    if code == "IOA" and year >= 2000:
        return "ASO"  # suspended or new countries, 2000-2016: Kuwait, India, Timor-Leste
    if code == "BOH":
        return "TCH"
    if code in {n[0] for n in NODES}:
        return code
    if code in SOVIET:
        return "XSU"
    if code in YUGO:
        return "XYU"
    return {"Europe": "EUR", "Africa": "AFR", "Americas": "AME"}.get(continent[code], "ASO")


def xy(theta, r):
    return CX + r * np.sin(theta), CY - r * np.cos(theta)


def ribbon(a0, a1, b0, b1, r_from, r_to):
    """Outline of one chord: rim arc, curve across, rim arc, curve back."""
    gap = abs((((a0 + a1) - (b0 + b1)) / 2 + np.pi) % (2 * np.pi) - np.pi)
    pull = 1 - min(0.95, 0.22 + 0.8 * gap / (0.75 * np.pi))
    s = np.linspace(0, 1, 20)

    def curve(p, q, rp, rq):
        pts = [np.array(xy(*v)) for v in ((p, rp), (p, rp * pull), (q, rq * pull), (q, rq))]
        w = [(1 - s) ** 3, 3 * s * (1 - s) ** 2, 3 * s**2 * (1 - s), s**3]
        return sum(np.outer(wi, pi) for wi, pi in zip(w, pts))

    arc_a = np.column_stack(xy(np.linspace(a0, a1, 6), r_from))
    arc_b = np.column_stack(xy(np.linspace(b0, b1, 6), r_to))
    return np.vstack([arc_a, curve(a1, b0, r_from, r_to), arc_b, curve(b1, a0, r_to, r_from)])


def main() -> None:
    ss.enable()
    everyone, sw = load()
    noc = pd.read_csv("data/reference/noc.csv", dtype=str)
    continent = dict(zip(noc.noc, noc.continent))
    rule = {(a, b): (lo, hi) for a, b, lo, hi in REDRAWN}
    sw["redrawn"] = [
        (p, n) in rule and rule[p, n][0] <= y <= rule[p, n][1]
        for p, n, y in zip(sw.prev, sw.noc, sw.year)
    ]
    sw["a"] = [node_of(c, y, continent) for c, y in zip(sw.prev, sw.prev_year)]
    sw["b"] = [node_of(c, y, continent) for c, y in zip(sw.noc, sw.year)]

    n, red = len(sw), int(sw.redrawn.sum())
    moved = sw[~sw.redrawn]
    left_soviet = moved.prev.isin({"URS", "EUN", *SOVIET}) & (moved.prev_year >= 1952)
    facts = {
        "changes": n,
        "athletes": int(sw.id.nunique()),
        "all_athletes": int(everyone.id.nunique()),
        "redrawn": red,
        "redrawn_pct": round(100 * red / n),
        "redrawn_pct_1dp": round(100 * red / n, 1),
        "switched": n - red,
        "switched_athletes": int(moved.id.nunique()),
        "switched_pct": round(100 * (n - red) / n),
        "switched_athletes_per_1000": round(1000 * moved.id.nunique() / everyone.id.nunique(), 1),
        "switched_from_ex_soviet": int(left_soviet.sum()),
        "switched_from_ex_soviet_pct": round(100 * left_soviet.mean()),
        "switched_since_1992": int((moved.year >= 1992).sum()),
        "changes_since_1992": int((sw.year >= 1992).sum()),
        "redrawn_soviet": int((sw.redrawn & sw.prev.isin(["URS", "EUN"])).sum()),
        "redrawn_german": int((sw.redrawn & sw.prev.isin(["GER", "FRG", "GDR"])).sum()),
        "top_destinations_of_switchers": moved.noc.value_counts().head(8).to_dict(),
        "redrawn_pairs": sw[sw.redrawn].groupby(["prev", "noc"]).size().pipe(
            lambda s: {f"{a}>{b}": int(v) for (a, b), v in s.items()}
        ),
        "switched_pairs": moved.groupby(["prev", "noc"]).size().pipe(
            lambda s: {f"{a}>{b}": int(v) for (a, b), v in s.items()}
        ),
    }  # fmt: skip
    (HERE / "facts.json").write_text(json.dumps(facts, indent=1), encoding="utf-8")

    # Node angles: one unit of rim per change leaving or arriving
    flows = sw.groupby(["a", "b", "redrawn"]).size().rename("n").reset_index()
    order = [k for k, _, _ in NODES]
    size = {k: int(flows.n[flows.a == k].sum() + flows.n[flows.b == k].sum()) for k in order}
    small, wide = np.radians(1.1), np.radians(6)
    gaps = [
        wide if NODES[i][2] != NODES[(i + 1) % len(NODES)][2] else small for i in range(len(NODES))
    ]
    unit = (2 * np.pi - sum(gaps)) / sum(size.values())
    start, angle = {}, wide / 2
    for k, g in zip(order, gaps):
        start[k] = angle
        angle += size[k] * unit + g
    mid = {k: start[k] + size[k] * unit / 2 for k in order}

    # Slots inside each node, sorted so neighbouring chords do not cross
    ends = []
    for i, f in enumerate(flows.itertuples()):
        for me, other, kind in ((f.a, f.b, 0), (f.b, f.a, 1)):
            dist = (mid[other] - mid[me]) % (2 * np.pi)
            ends.append((me, -dist, kind, f.redrawn, i, f.n))
    slot, used = {}, dict.fromkeys(order, 0)
    for me, _, kind, _, i, cnt in sorted(ends):
        a0 = start[me] + used[me] * unit
        slot[i, kind] = (a0, a0 + cnt * unit)
        used[me] += cnt

    parts = []
    for i, f in enumerate(flows.itertuples()):
        # The old-team end is tucked 2 px under the rim so that its white edge leaves no gap
        pts = ribbon(*slot[i, 0], *slot[i, 1], R + 2, R - 13)
        parts.append(
            pd.DataFrame(pts, columns=["x", "y"]).assign(
                i=np.arange(len(pts)), chord=i, redrawn=f.redrawn
            )
        )
    chords = pd.concat(parts)

    rim = []
    for k, name, _ in NODES:
        th = np.linspace(start[k], start[k] + size[k] * unit, 40)
        pts = np.vstack([np.column_stack(xy(th, R)), np.column_stack(xy(th[::-1], R + 13))])
        rim.append(pd.DataFrame(pts, columns=["x", "y"]).assign(i=np.arange(len(pts)), node=name))
    rim = pd.concat(rim)

    labels = pd.DataFrame(
        [
            {
                "name": nm,
                "x": xy(mid[k], R + 24)[0],
                "y": xy(mid[k], R + 24)[1] - 10 * max(0, np.cos(mid[k])) ** 4,
                "big": size[k] > 100,
            }
            for k, nm, _ in NODES
        ]
    )

    x = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)

    def shape(df, detail, color, opacity, **kw):
        return (
            alt.Chart(df)
            .mark_line(filled=True, fill=color, fillOpacity=opacity, interpolate="linear", **kw)
            .encode(x=x, y=y, detail=detail, order="i:Q")
        )

    def text(df, size_, color, weight="normal", align="left"):
        return (
            alt.Chart(df)
            .mark_text(
                fontSize=size_, color=color, fontWeight=weight, align=align, baseline="middle"
            )
            .encode(x=x, y=y, text="name:N")
        )

    edge = {"stroke": ss.WHITE, "strokeWidth": 0.8}
    layers = [
        shape(chords[chords.redrawn], "chord:N", ss.BLUE, 0.42, **edge),
        shape(chords[~chords.redrawn], "chord:N", ss.PINE, 0.85, strokeWidth=0),
        shape(rim, "node:N", ss.INK, 1, strokeWidth=0),
    ]
    for big, weight, color, fs in ((True, "bold", ss.INK, 14), (False, "normal", ss.SLATE, 12)):
        for right in (True, False):
            sub = labels[(labels.big == big) & ((labels.x >= CX) == right)]
            if len(sub):
                layers.append(text(sub, fs, color, weight, "left" if right else "right"))

    def block(x0, y0, head, lines, color):
        rows = pd.DataFrame(
            {"name": lines, "x": x0, "y": [y0 + 28 + 19 * j for j in range(len(lines))]}
        )
        top = pd.DataFrame({"name": [head], "x": [x0], "y": [y0]})
        return [text(top, 19, color, "bold"), text(rows, 13, ss.SLATE)]

    layers += block(
        0, 20, "The country changed",
        [f"{red:,} of {n:,} changes ({facts['redrawn_pct']}%). States split, merged, were",
         "renamed or were suspended. The end of the Soviet Union",
         f"caused {facts['redrawn_soviet']}; Germany's division and reunion caused {facts['redrawn_german']}."], ss.BLUE,
    )  # fmt: skip
    layers += block(
        0, H - 105, "The athlete switched",
        [f"{n - red} changes ({facts['switched_pct']}%), {facts['switched_from_ex_soviet_pct']}% of",
         "them by athletes leaving a", "Soviet or ex-Soviet team."], ss.PINE,
    )  # fmt: skip

    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title="About 3 in 4 Olympic flag changes happened because the country changed, not the athlete",
        subtitle=[
            f"All {n:,} times an Olympian competed for a different team than at their previous Games, Summer and Winter, 1896-2016.",
            "Ribbon width shows the number of changes. Each ribbon touches the rim at the old team and stops short of it at the new one.",
        ],
        note=[
            "Any move from the Soviet Union or the 1992 Unified Team to a former Soviet republic counts as the country changing, and likewise for Yugoslavia.",
            "A change is counted at each new team, so one athlete can appear more than once: "
            f"{facts['athletes']:,} athletes in all. Bohemia is drawn with Czechoslovakia.",
            "Independent athletes of 2000-2016 are drawn with Asia and Oceania.",
            "Stops at 2016 because many athletes have a new identity number after that. Art competitions are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
