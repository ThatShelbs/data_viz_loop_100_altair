"""Circle packing: nations where one athlete holds half or more of every Olympic medal."""

import json
import re
import unicodedata
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
MIN_MEDALS = 4
NEUTRAL = ["MIX", "IOA", "AIN", "ROC", "EOR", "ROT"]
R = 21  # radius of one medal disc in px
GAP = 1.09  # spacing between neighbouring discs, in disc radii
CELL_W, ROW_H, COLS = 285, 335, 4
W, H = CELL_W * COLS, ROW_H * 2 - 35
# Short forms for display; the key is a fragment of the name as recorded.
SHORT = {
    "Coventry": "Kirsty Coventry",
    "Fredericks": "Frankie Fredericks",
    "Poll": "Claudia Poll",
    "Tuwai": "Jerry Tuwai",
    "Kirani": "Kirani James",
    "Feng": "Feng Tianwei",
    "LaBeach": "Lloyd LaBeach",
}
SPORT = {
    "Athletics": "Track and field",
    "Rugby Sevens": "Rugby sevens",
    "Table Tennis": "Table tennis",
}


def tokens(name: str) -> set[str]:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return set(re.findall(r"[a-z]+", plain))


def load():
    o = pd.read_parquet(DATA / "olympics.parquet").drop_duplicates()
    art = o[(o.sport == "Art Competitions") & o.medal.notna()]
    art = art.drop_duplicates(["games", "noc", "event", "medal", "id"]).groupby("noc").size()
    o = o[o.sport != "Art Competitions"]
    table = pd.read_parquet(DATA / "medal_table.parquet")
    total = table.groupby("noc").total.sum().astype(int)
    total = total.sub(art, fill_value=0).loc[total.index].astype(int)
    # Where the athlete rows show more medals than the official table, use the larger total.
    listed = o[o.medal.notna()].drop_duplicates(["games", "noc", "event", "medal", "team"])
    listed = listed.groupby("noc").size().reindex(total.index).fillna(0).astype(int)
    total = total.where(total >= listed, listed)
    names = pd.read_csv(DATA / "reference" / "noc.csv", dtype=str).set_index("noc").name
    return o, table, total, names, art


def recover(o, table):
    """Team medals of 2018-2026 with no medal row: assign when only one event can explain them."""
    won = o[o.medal.notna()]
    have = won.drop_duplicates(["games", "noc", "event", "medal", "team"])
    have = have.groupby(["games", "noc"]).size()
    want = table[table.year >= 2018].groupby(["games", "noc"]).total.sum()
    missing = (want - have.reindex(want.index).fillna(0)).loc[lambda s: s == 1]
    listed = won.drop_duplicates(["games", "event", "medal"]).groupby(["games", "event"]).size()
    late = o[o.year >= 2018]
    home = late[late.noc.notna()].drop_duplicates("id").set_index("id").noc
    blank = late[late.noc.isna()].copy()
    blank["noc"] = blank.id.map(home)
    found = []
    for (games, noc), _ in missing.items():
        rows = blank[(blank.games == games) & (blank.noc == noc)]
        rows = rows[rows.event.map(lambda e: listed.get((games, e), 0) < 3).astype(bool)]
        if rows.event.nunique() == 1:
            found.append(rows.assign(medal="Recovered"))
    return pd.concat(found)


def leaders(o, table, total, minimum=MIN_MEDALS):
    """Medals per athlete and nation, with athletes split over two ids at 2016/2018 rejoined."""
    small = total[(total >= minimum) & ~total.index.isin(NEUTRAL)]
    won = pd.concat([o[o.medal.notna()], recover(o, table)])
    won = won[won.noc.isin(small.index)].drop_duplicates(["id", "games", "event", "medal"])
    won = won.assign(born=won.year - won.age)
    who = won.groupby(["noc", "id"]).agg(
        name=("name", "first"),
        sport=("sport", "first"),
        sex=("sex", "first"),
        born=("born", "median"),
    )
    who = who.reset_index()
    pairs = who[who.id < 135572].merge(who[who.id >= 135572], on=["noc", "sport", "sex"])
    pairs = pairs[(pairs.born_x - pairs.born_y).abs() <= 1]
    pairs = pairs[[tokens(b) <= tokens(a) for a, b in zip(pairs.name_x, pairs.name_y)]]
    won["person"] = won.id.replace(dict(zip(pairs.id_y, pairs.id_x)))
    top = won.groupby(["noc", "person"]).agg(
        name=("name", "last"), sport=("sport", "first"), won=("medal", "size"),
        first=("year", "min"), last=("year", "max"),
    )  # fmt: skip
    top = top.reset_index()
    top["total"] = top.noc.map(small)
    top["share"] = top.won / top.total
    return small, top, won


def pack(own: int, others: int):
    """Disc centres in units of the disc radius: leader's ring first, then the rest around it."""
    s = 2 * GAP
    if own == 7:
        inner = [(0, 0)] + [
            (s * np.cos(a), s * np.sin(a)) for a in np.arange(6) * np.pi / 3 + np.pi / 6
        ]
    else:
        rad = s / (2 * np.sin(np.pi / own))
        turn = np.pi / 2 if own == 3 else (np.pi / 4 if own == 4 else 0)
        inner = [
            (rad * np.cos(a), rad * np.sin(a)) for a in np.arange(own) * 2 * np.pi / own + turn
        ]
    ring = max(np.hypot(*p) for p in inner) + 1.28
    placed = [(0.0, 0.0, ring)]
    for k in range(others):
        d = ring + 1.16
        step = 2 * np.arcsin(GAP / d)
        a = -np.pi / 4 + step * (k - (others - 1) / 2)
        placed.append((d * np.cos(a), d * np.sin(a), 1.0))
    circles = np.array(placed)

    def reach(c):
        return (np.hypot(circles[:, 0] - c[0], circles[:, 1] - c[1]) + circles[:, 2]).max()

    best = minimize(
        reach, [0.1, -0.1], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}
    )
    cx, cy = best.x
    discs = [(x - cx, y - cy, True) for x, y in inner]
    discs += [(x - cx, y - cy, False) for x, y, _ in placed[1:]]
    return discs, (-cx, -cy, ring), best.fun + 0.3


def main() -> None:
    ss.enable()
    o, table, total, names, art = load()
    small, top, won = leaders(o, table, total)
    # Nations below the cut-off that would also pass the half-or-more test.
    _, every, _ = leaders(o, table, total, minimum=1)
    below = every[(every.total < MIN_MEDALS) & (every.share >= 0.5)].drop_duplicates("noc").total
    half = top[top.share >= 0.5].sort_values(
        ["share", "total", "noc"], ascending=[False, False, True]
    )
    last_medal = table.groupby("noc").year.max()
    rows = []
    for noc, g in half.groupby("noc", sort=False):
        g = g[g.won == g.won.max()]
        r = g.iloc[0]
        theirs = won[(won.noc == noc) & won.person.isin(g.person)]
        together = len(theirs.drop_duplicates(["games", "event", "medal"]))
        people = [
            next((v for k, v in SHORT.items() if k in n), n) for n in g.sort_values("name").name
        ]
        rows.append(
            {
                "noc": noc, "nation": names[noc], "who": people, "sport": SPORT.get(r.sport, r.sport),
                "won": int(r.won), "together": together, "total": int(r.total), "first": int(g["first"].min()),
                "last": int(g["last"].max()), "nation_last_medal": int(last_medal[noc]),
            }
        )  # fmt: skip
    us = top[top.noc == "USA"].sort_values("won").iloc[-1]
    lux = top[top.noc == "LUX"].sort_values("won").iloc[-1]
    lux_table = int(table[table.noc == "LUX"].total.sum()) - int(art.get("LUX", 0))
    relays = recover(o, table).query("noc == 'BOT'").games.nunique()
    facts = {
        "nations_with_4_or_more_medals": len(small),
        "nations_half_or_more": len(rows),
        "other_nations_half_or_more": len(rows) - 1,
        "smaller_nations_half_or_more": len(below),
        "smaller_nations_half_or_more_with_2_or_3": int((below >= 2).sum()),
        "nations_more_than_half": sum(r["won"] * 2 > r["total"] for r in rows),
        "no_medal_since_star": [r["nation"] for r in rows if r["nation_last_medal"] == r["last"] < 2020],
        "by_nation": rows,
        "luxembourg_girardelli_medals": int(lux.won),
        "luxembourg_medals_official_table_without_art": lux_table,
        "luxembourg_medals_used": int(lux.total),
        "botswana_relay_medals_recovered": int(relays),
        "us_top_name": us["name"], "us_top_medals": int(us.won), "us_medals": int(us.total),
        "us_top_share_pct": round(100 * us.share, 1),
    }  # fmt: skip
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    discs, rings, texts = [], [], []
    for i, r in enumerate(rows):
        cx = CELL_W * (i % COLS) + CELL_W / 2
        top_y = ROW_H * (i // COLS)
        cy = top_y + 108
        d, (sx, sy, sr), outer = pack(r["won"], r["total"] - r["won"])
        rings.append({"x": cx, "y": cy, "size": (2 * R * outer) ** 2, "level": "nation"})
        rings.append(
            {"x": cx + R * sx, "y": cy - R * sy, "size": (2 * R * sr) ** 2, "level": "athlete"}
        )
        discs += [{"x": cx + R * x, "y": cy - R * y, "star": star} for x, y, star in d]
        years = f"{r['first']}" if r["first"] == r["last"] else f"{r['first']}-{r['last']}"
        lines = [
            (f"{r['nation']}: {r['won']} of {r['total']}{' each' * (len(r['who']) > 1)}", "head"),
            (" and ".join(r["who"]), "name"),
            (f"{r['sport']}, {years}", "body"),
        ]
        if r["nation"] in facts["no_medal_since_star"]:
            lines.append((f"No medal since {r['last']}", "since"))
        if len(r["who"]) > 1:
            lines.append(
                (f"Ring shows one athlete; together, {r['together']} of {r['total']}", "since")
            )
        for k, (t, kind) in enumerate(lines):
            texts.append({"x": cx, "y": top_y + 236 + [0, 23, 43, 63][k], "t": t, "kind": kind})
    texts = pd.DataFrame(texts)
    x = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)
    size = alt.Size("size:Q", scale=None, legend=None)
    rings = alt.Chart(pd.DataFrame(rings))
    style = {
        "head": {"fontSize": 18, "fontWeight": "bold", "color": ss.INK},
        "name": {"fontSize": 14, "fontWeight": "bold", "color": ss.BLUE},
        "body": {"fontSize": 13, "color": ss.SLATE},
        "since": {"fontSize": 13, "color": ss.INK},
    }
    layers = [
        rings.transform_filter("datum.level == 'nation'")
        .mark_circle(color=ss.MIST, opacity=1)
        .encode(x, y, size),
        rings.transform_filter("datum.level == 'athlete'")
        .mark_circle(color=ss.WHITE, opacity=1, stroke=ss.BLUE, strokeWidth=1.5)
        .encode(x, y, size),
        alt.Chart(pd.DataFrame(discs))
        .mark_circle(opacity=1, size=(2 * R) ** 2)
        .encode(x, y, color=alt.condition("datum.star", alt.value(ss.BLUE), alt.value(ss.SLATE))),
    ]
    layers += [
        alt.Chart(texts[texts.kind == k]).mark_text(**s).encode(x, y, text="t:N")
        for k, s in style.items()
    ]
    chart = alt.layer(*layers).properties(width=W, height=H)
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    chart = ss.finish(
        chart,
        title=[
            f"One swimmer won {rows[0]['won']} of {rows[0]['nation']}'s {rows[0]['total']} Olympic medals;",
            f"{words[len(rows) - 1]} other nations with {MIN_MEDALS}+ owe one athlete half or more",
        ],
        subtitle=[
            f"Every Summer and Winter medal, 1896-2026, for the {len(rows)} of {len(small)} nations with at least "
            f"{MIN_MEDALS} medals where one athlete won or shared in half or more.",
            "Each disc is one medal, each grey circle one nation. Blue discs, ringed: that athlete's medals. Dark discs: the nation's other medals.",
            f"At the other extreme, Michael Phelps's {us.won} medals, the most of anyone, are {facts['us_top_share_pct']}% of the {us.total:,} won by the United States.",
        ],
        note=NOTE,
    )
    ss.save(chart, HERE)


NOTE = [
    "A team medal counts once for the nation and once for each member. All of Fiji's medals are in rugby sevens; Tuwai was in the men's team for three of the four.",
    "In Botswana, Ndori and Tebogo each have 2 of 4, one of them the same relay medal. The data does not say who won the country's two relay medals; they",
    "were matched to its only relay team at each Games. Art Competitions and neutral teams are left out. Totals follow the official medal table or the athlete records,",
    "whichever is larger. That leaves out Luxembourg: Marc Girardelli has 2 of 4 in the official table, but 2 of 5 if the 1900 marathon is counted.",
]

if __name__ == "__main__":
    main()
