"""Does the Olympic home advantage spill over to the host's neighbours? Two bullseyes of distance."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
GAMES = [1964, 1968, 1972, 1992, 1996, 2000, 2004, 2008, 2012]
EUROPE = [1972, 1992, 2004, 2012]  # Munich, Barcelona, Athens, London
EDGES = [0, 1500, 3000, 6000, 9000, 21000]
LABELS = [
    "Host nation",
    "Under 1,500 km",
    "1,500-3,000 km",
    "3,000-6,000 km",
    "6,000-9,000 km",
    "Over 9,000 km",
]
RADII = [0, 62, 104, 146, 188, 230, 272]
W, H, CY = 1240, 640, 350
CX = {"medals": 290, "team": 950}
FULL = 60  # percent change drawn at full colour


def km(lat, lon, lat0, lon0):
    a, b, a0, b0 = map(np.radians, (lat, lon, lat0, lon0))
    c = np.sin(a) * np.sin(a0) + np.cos(a) * np.cos(a0) * np.cos(b - b0)
    return 6371 * np.arccos(np.clip(c, -1, 1))


def load(games, last):
    """One row per nation and target Games: its shares then, and its mean four years either side."""
    o = pd.read_parquet(DATA / "olympics.parquet", columns=["id", "noc", "year", "season"])
    m = pd.read_parquet(DATA / "medal_table.parquet")
    e = pd.read_parquet(DATA / "editions.parquet")
    n = pd.read_csv(DATA / "reference" / "noc.csv", dtype={"iso_numeric": str}).set_index("noc")
    o = o[(o.season == "Summer") & o.year.between(1960, last)]
    m = m[(m.season == "Summer") & m.year.between(1960, last)]
    e = e[(e.season == "Summer") & e.year.between(1960, last)].set_index("year")
    size = o.groupby(["noc", "year"]).id.nunique().unstack().fillna(0)
    won = m.pivot_table(index="noc", columns="year", values="total", aggfunc="sum")
    won = won.reindex(index=size.index, columns=size.columns).fillna(0)
    size = 100 * size / size.sum()
    won = 100 * won / m.groupby("year").total.sum()
    out = []
    for y in games:
        near = [y - 4, y + 4]
        ok = size.index[(size[[*near, y]] > 0).all(axis=1)]
        h = e.loc[y]
        d = pd.DataFrame({"noc": ok, "year": y})
        d["medals"] = won.loc[ok, y].values
        d["medals_base"] = won.loc[ok, near].mean(axis=1).values
        d["team"] = size.loc[ok, y].values
        d["team_base"] = size.loc[ok, near].mean(axis=1).values
        d["km"] = km(n.lat.reindex(ok).values, n.lon.reindex(ok).values, h.lat, h.lon)
        d["ring"] = pd.cut(d.km, EDGES, labels=False) + 1
        d.loc[d.noc == h.host_noc, "ring"] = 0
        hosted_next = d.noc.isin(e.loc[near, "host_noc"]) & (d.ring > 0)
        out.append(d[~hosted_next])
    return pd.concat(out, ignore_index=True)


def change(g, what):
    """Percent change of the pooled share, with a 95% interval from resampling nations."""
    k = g.groupby("noc")[[what, f"{what}_base"]].sum().to_numpy()
    pick = np.random.default_rng(38).integers(0, len(k), (4000, len(k)))
    z = k[pick].sum(axis=1)
    lo, hi = np.percentile(100 * (z[:, 0] / z[:, 1] - 1), [2.5, 97.5])
    s = k.sum(axis=0)
    return dict(change=round(100 * (s[0] / s[1] - 1), 2), low=round(lo, 2), high=round(hi, 2))


def signed(v):
    r = round(v)
    return f"+{r}%" if r > 0 else f"\u2212{-r}%" if r < 0 else "0%"


def main():
    ss.enable()
    q = load(GAMES, 2016)
    rows = [
        dict(what=w, ring=int(r), nations=int(g.noc.nunique()), entries=len(g), **change(g, w))
        for w in CX
        for r, g in q.groupby("ring")
    ]
    longer = load([*GAMES, 2016, 2020], 2024)
    get = {(r["what"], r["ring"]): r for r in rows}
    host, near = get["medals", 0], get["medals", 1]
    thost, tnear = get["team", 0], get["team", 1]
    hosts = q[q.ring == 0]
    # How much of the nearest ring each Games supplies: one entry is one nation at one Games
    by_games = q[q.ring == 1].groupby("year").size().reindex(GAMES, fill_value=0)
    near_all, near_europe = int(by_games.sum()), int(by_games[EUROPE].sum())
    none = [str(y) for y in GAMES if by_games[y] == 0]
    facts = {
        "games": GAMES,
        "rings": [{"label": LABELS[r["ring"]], **r} for r in rows],
        "host_medals_change_pct": host["change"],
        "host_medals_ci95": [host["low"], host["high"]],
        "near_medals_change_pct": near["change"],
        "near_medals_ci95": [near["low"], near["high"]],
        "host_team_change_pct": thost["change"],
        "near_team_change_pct": tnear["change"],
        "near_team_ci95": [tnear["low"], tnear["high"]],
        "near_entries_by_games": {str(y): int(v) for y, v in by_games.items()},
        "near_entries": near_all,
        "near_entries_european_games": near_europe,
        "near_games_with_no_entries": none,
        "far_team_change_pct": get["team", 5]["change"],
        "hosts_with_more_medals": int((hosts.medals > hosts.medals_base).sum()),
        "hosts": len(hosts),
        "medals_change_with_2016_2020": {
            LABELS[int(r)]: change(g, "medals")["change"] for r, g in longer.groupby("ring")
        },
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in facts.items() if k != "rings"}))
    print(pd.DataFrame(rows).to_string())

    sx = alt.Scale(domain=[0, W], nice=False)
    sy = alt.Scale(domain=[H, 0], nice=False)

    def pos(df):
        return alt.Chart(df).encode(
            x=alt.X("x:Q", scale=sx, axis=None), y=alt.Y("y:Q", scale=sy, axis=None)
        )

    def text(x, y, s, size=14, color=ss.INK, weight="normal"):
        return (
            pos(pd.DataFrame({"x": [x], "y": [y], "t": [s]}))
            .mark_text(
                fontSize=size, color=color, fontWeight=weight, align="center", baseline="middle"
            )
            .encode(text="t:N")
        )

    layers = []
    for r in rows:
        k, v = r["ring"], r["change"]
        disc = pos(pd.DataFrame({"x": [CX[r["what"]]], "y": [CY]}))
        ring = dict(innerRadius=RADII[k], outerRadius=RADII[k + 1], theta=0, theta2=2 * np.pi)
        layers.append(disc.mark_arc(color=ss.CLOUD, stroke=ss.SLATE, strokeWidth=0.8, **ring))
        layers.append(
            disc.mark_arc(
                color=ss.BLUE if v > 0 else ss.SLATE,
                opacity=min(abs(v) / FULL, 1),
                strokeWidth=0,
                **ring,
            )
        )
    # The key mark: a solid outline on top of the medals host disc
    key = pos(pd.DataFrame({"x": [CX["medals"]], "y": [CY]}))
    layers.append(
        key.mark_arc(
            fillOpacity=0,
            stroke=ss.INK,
            strokeWidth=3,
            outerRadius=RADII[1],
            theta=0,
            theta2=2 * np.pi,
        )
    )
    mid = (CX["medals"] + CX["team"]) / 2
    for r in rows:
        k, x = r["ring"], CX[r["what"]]
        if k == 0:
            c = ss.WHITE if r["change"] > 35 else ss.INK
            layers.append(text(x, CY - 9, signed(r["change"]), 28, c, "bold"))
            layers.append(text(x, CY + 18, "Host", 14, c, "bold"))
        else:
            y = CY - (RADII[k] + RADII[k + 1]) / 2
            layers.append(text(x, y, signed(r["change"]), 18, ss.INK, "bold"))
    # Shared distance labels between the two bullseyes, each tied to its ring on both sides
    for k in range(1, 6):
        y = CY - (RADII[k] + RADII[k + 1]) / 2
        ends = pd.DataFrame(
            {"x": [CX["medals"] + 28, mid + 62], "x2": [mid - 62, CX["team"] - 28], "y": [y, y]}
        )
        layers.append(
            pos(ends).mark_rule(color=ss.SLATE, strokeWidth=0.8, strokeDash=[2, 3]).encode(x2="x2")
        )
        layers.append(text(mid, y, LABELS[k], 14, ss.INK, "bold" if k == 1 else "normal"))
    layers += [
        text(mid, CY - 285, "Distance from host city", 12, ss.SLATE),
        text(CX["medals"], 20, "Medals won", 20, ss.INK, "bold"),
        text(CX["medals"], 46, "No clear boost beyond the host", 15, ss.BLUE, "bold"),
        text(CX["team"], 20, "Team size", 20, ss.INK, "bold"),
        text(CX["team"], 46, "Up out to 6,000 km, down beyond 9,000 km", 15, ss.BLUE, "bold"),
    ]
    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"Olympic hosts win {host['change']:.0f}% more medals than usual,",
            "but the nations next door get no clear boost",
        ],
        subtitle=[
            "Change in each group's share of all medals and of all athletes, compared with its "
            "average at the Games four years before and after.",
            "Nine Summer Games, 1964-2012. Each ring pools the nations at that distance from the "
            "host city. Blue is a rise, grey a fall; stronger colour, bigger change.",
        ],
        note=[
            f"Under 1,500 km, the 95% range is {signed(near['low'])} to {signed(near['high'])} for "
            f"medals, so chance could explain it, and {signed(tnear['low'])} to "
            f"{signed(tnear['high'])} for team size.",
            f"That ring is mostly a European test: {near_europe} of its {near_all} entries (one nation "
            f"at one Games) come from Munich 1972, Barcelona 1992, Athens 2004 and London 2012; "
            f"{' and '.join(none)} have none.",
            "Rings are evenly spaced, not to scale. Distance runs from the host city to a central "
            "point in each country. Medals count once per event.",
            "Only nations present under one code at all three Games; those hosting the Games before or after are "
            "left out. 1976-1988 are not measured because of the 1980 and 1984 boycotts.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
