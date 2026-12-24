"""Nations that won Olympic medals before sending a woman: a treemap by period of the first woman."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
SAME_NATION = {
    "URS": "RUS",
    "EUN": "RUS",
    "ROC": "RUS",
    "AIN": "RUS",
    "UAR": "EGY",
    "ANZ": "AUS",
    "LBN": "LIB",
}
RENAME = {"RUS": "Russia/USSR", "TTO": "Trinidad & Tobago", "UAE": "UAE"}
NOT_SPORT = ["Art Competitions", "Alpinism", "Aeronautics"]
KEY = ["EGY", "PAK"]
ERAS = [
    (1906, 1912, ss.SLATE, 0.22, ss.INK),
    (1920, 1936, ss.SLATE, 0.22, ss.INK),
    (1952, 1976, ss.BLUE, 0.30, ss.INK),
    (1980, 2012, ss.BLUE, 1.00, ss.WHITE),
]
WIDTH, HEIGHT, GAP = 1290, 860, 14  # tiles share WIDTH x HEIGHT; gaps between strips are extra
STRETCH = [0.6 + 0.05 * k for k in range(60)]  # tile width-to-height targets tried per strip


def with_order(d):
    """Number the Games in time order, with Winter before Summer in a shared year."""
    return d.assign(games=d.year * 2 + (d.season != "Winter").astype(int))


def load():
    o = pd.read_parquet(DATA / "olympics.parquet")
    art = o[(o.sport == "Art Competitions") & o.medal.notna()]
    art = art.drop_duplicates(["year", "noc", "event", "medal", "team"])
    art = art.groupby(["noc", "year"]).size().rename("art").reset_index()
    o = o[~o.sport.isin(NOT_SPORT) & o.noc.notna()]
    o = with_order(o.assign(nation=o.noc.replace(SAME_NATION)))

    m = pd.read_parquet(DATA / "medal_table.parquet")
    m = m[(m.year >= 1900) & (m.year != 1906) & ~m.noc.isin(["MIX", "WIF"])]
    m = m.merge(art.assign(season="Summer"), on=["noc", "year", "season"], how="left")
    m["medals"] = m.total - m.art.fillna(0)
    m = m[m.medals > 0].assign(nation=lambda d: d.noc.replace(SAME_NATION))
    return o, with_order(m).groupby(["nation", "year", "games"], as_index=False).medals.sum()


def squarify(sizes, x, y, w, h, wide):
    """Squarified treemap, largest first. Coordinates are pre-shrunk in x to favour wide tiles."""
    out, sizes = [], list(sizes)
    x, w = x / wide, w / wide
    scale = w * h / sum(sizes)
    areas = [v * scale for v in sizes]

    def worst(row, side):
        s = sum(row)
        return max(max(side * side * a / s**2, s**2 / (side * side * a)) for a in row)

    while areas:
        side, k = min(w, h), 1
        while k < len(areas) and worst(areas[: k + 1], side) <= worst(areas[:k], side):
            k += 1
        row, areas = areas[:k], areas[k:]
        thick, at = sum(row) / side, 0.0
        for a in row:
            d = a / thick
            box = (x, y + at, thick, d) if w >= h else (x + at, y, d, thick)
            out.append((box[0] * wide, box[1], box[2] * wide, box[3]))
            at += d
        if w >= h:
            x, w = x + thick, w - thick
        else:
            y, h = y + thick, h - thick
    return out


def best_layout(g, x, w):
    """Try several tile shapes and keep the one whose tightest label has the most room."""

    def room(boxes):
        return min(
            min(bw / (len(name) * 7.2 + 10), bh / 38)
            for name, (_, _, bw, bh) in zip(g["name"], boxes)
        )

    return max((squarify(g.medals, x, 0, w, HEIGHT, k) for k in STRETCH), key=room)


def main():
    ss.enable()
    o, medals = load()
    span = pd.DataFrame(
        {
            "debut": o.groupby("nation").year.min(),
            "woman": o[o.sex == "F"].groupby("nation").year.min(),
            "woman_games": o[o.sex == "F"].groupby("nation").games.min(),
        }
    )
    before = medals.merge(span, left_on="nation", right_index=True)
    before = before[before.games < before.woman_games]
    t = span.join(before.groupby("nation").agg(medals=("medals", "sum"), first=("year", "min")))
    t = t[t.medals.notna()].astype(int).reset_index()
    names = pd.read_csv(DATA / "reference" / "noc.csv").set_index("noc").name
    t["name"] = t.nation.map(RENAME).fillna(t.nation.map(names))
    t["wait"] = t.woman - t["first"]
    t = t.sort_values(["woman", "first", "name"]).reset_index(drop=True)
    sent = o.merge(t[["nation", "woman_games"]])
    sent = sent[sent.games < sent.woman_games].groupby("nation")
    men, all_male_games = sent.id.nunique(), sent.games.nunique()
    late = t[t.woman > 1945]

    by = t.set_index("nation")
    n, winners = len(t), medals.nunique().nation
    facts = {
        "nations": n,
        "medal_nations": int(winners),
        "share_of_medal_nations_pct": round(100 * n / winners, 1),
        "first_games_with_women": int(o[o.sex == "F"].year.min()),
        "medals_before": int(t.medals.sum()),
        "median_wait_after_first_medal": float(t.wait.median()),
        "nations_first_woman_after_1945": len(late),
        "of_those_first_competed_after_1945": int((late.debut > 1945).sum()),
        "of_those_competed_by_1945": int((late.debut <= 1945).sum()),
        "nations_first_woman_1980_or_later": int((t.woman >= 1980).sum()),
        "nations_first_woman_by_1936": int((t.woman <= 1936).sum()),
        "medals_by_nations_first_woman_after_1945": int(late.medals.sum()),
        "last_first_woman_year": int(t.woman.max()),
        "last_nations": t[t.woman == t.woman.max()].name.tolist(),
        **{
            f"{k}_{c}": int(by.loc[k, c])
            for k in KEY
            for c in ["medals", "debut", "first", "woman", "wait"]
        },
        **{f"{k}_men_before": int(men[k]) for k in KEY},
        **{f"{k}_all_male_games": int(all_male_games[k]) for k in KEY},
        "table": t.drop(columns="woman_games").to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print({k: v for k, v in facts.items() if k != "table"})
    print(t.to_string())

    f = facts
    tiles, heads, x = [], [], 0.0
    for lo, hi, color, alpha, ink in ERAS:
        g = t[t.woman.between(lo, hi)].assign(size=lambda d: d["name"].str.len())
        g = g.sort_values(["medals", "size", "name"], ascending=[False, True, True])

        w = WIDTH * g.medals.sum() / t.medals.sum()
        for r, (bx, by_, bw, bh) in zip(g.itertuples(), best_layout(g, x, w)):
            tiles.append(
                dict(
                    name=r.name,
                    medals=r.medals,
                    woman=r.woman,
                    x=bx,
                    y=by_,
                    x2=bx + bw,
                    y2=by_ + bh,
                    w=bw,
                    h=bh,
                    color=color,
                    alpha=alpha,
                    ink=ink,
                )
            )
        heads.append(dict(x=x, w=w, years=f"{lo}-{hi}", n=len(g), medals=int(g.medals.sum())))
        x += w + GAP
    tiles, heads = pd.DataFrame(tiles), pd.DataFrame(heads)
    assert len(tiles) == n
    print(tiles[["name", "medals", "w", "h"]].round(0).to_string())
    total = x - GAP
    top, bottom = -88, HEIGHT + 78
    sx = alt.Scale(domain=[0, total], nice=False)
    sy = alt.Scale(domain=[bottom, top], nice=False, zero=False)

    def ex(field):
        return alt.X(f"{field}:Q", scale=sx, axis=None)

    def ey(field):
        return alt.Y(f"{field}:Q", scale=sy, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        return (
            alt.Chart(df)
            .mark_text(**{"align": "left", **mark})
            .encode(ex("x"), ey("y"), text="t:N")
        )

    layers = [
        alt.Chart(g)
        .mark_rect(color=c, opacity=a, stroke=ss.WHITE, strokeWidth=2, strokeOpacity=1)
        .encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
        for (c, a), g in tiles.groupby(["color", "alpha"])
    ]
    for ink, g in tiles.groupby("ink"):
        for big, h in g.groupby(g.medals >= 5):
            size, pad = (17, 9) if big else (12, 5)
            rows = list(h.itertuples())
            for tight in (False, True):
                fit = [r for r in rows if (big and r.w < len(r.name) * 9 + pad) == tight]
                if fit:
                    layers.append(
                        text(
                            [(r.x + pad, r.y + pad + size * 0.6, r.name) for r in fit],
                            color=ink,
                            fontSize=13 if tight else (16 if big else 12),
                            fontWeight="bold",
                        )
                    )
            layers.append(
                text(
                    [
                        (
                            r.x + pad,
                            r.y + pad + size * 1.85,
                            f"{r.medals} medal{'s' * (r.medals > 1)}, {r.woman}"
                            if r.w > 98
                            else f"{r.medals}, {r.woman}",
                        )
                        for r in rows
                    ],
                    color=ink,
                    fontSize=13 if big else 12,
                )
            )
    for i, r in enumerate(heads.itertuples()):
        c = ss.BLUE if i >= 2 else ss.INK
        layers += [
            text([(r.x, -76, "First woman sent in")], fontSize=13, color=ss.SLATE),
            text([(r.x, -52, r.years)], fontSize=20, fontWeight="bold", color=c),
            text([(r.x, -30, f"{r.n} nations")], fontSize=14, color=ss.INK),
            text([(r.x, -12, f"{r.medals} medals")], fontSize=14, color=ss.SLATE),
        ]
    layers += [
        text(
            [
                (
                    heads.x[3] + heads.w[3],
                    HEIGHT + 24,
                    f"Egypt sent {f['EGY_men_before']} men to "
                    f"{f['EGY_all_male_games']} Games, counting 1906, before its first woman competed, in {f['EGY_woman']}",
                )
            ],
            align="right",
            fontSize=15,
            fontWeight="bold",
        ),
        text(
            [
                (
                    heads.x[3] + heads.w[3],
                    HEIGHT + 48,
                    f"Pakistan sent {f['PAK_men_before']} men to "
                    f"{f['PAK_all_male_games']} Games before its first, in {f['PAK_woman']}. "
                    f"{' and '.join(f['last_nations'])} were last, in {f['last_first_woman_year']}.",
                )
            ],
            align="right",
            fontSize=14,
            color=ss.SLATE,
        ),
    ]
    chart = alt.layer(*layers).properties(width=total, height=bottom - top)
    chart = ss.finish(
        chart,
        title=f"{n} nations won Olympic medals before ever sending a woman; "
        f"{f['nations_first_woman_after_1945']} sent their first after 1945",
        subtitle=[
            "Tile area shows the medals a nation won, Summer and Winter, before the first Games with a "
            "woman on its team. Tiles give medals, then the year of that first Games.",
            f"Strips group nations by that year. Of the {f['nations_first_woman_after_1945']} after 1945, "
            f"{f['of_those_first_competed_after_1945']} had not competed at any Games before then. "
            "Medals count from 1900, the first Games open to women, one per event.",
        ],
        note=[
            f"The {n} are {f['share_of_medal_nations_pct']:.0f}% of the {winners} nations with a medal since 1900. "
            "Art Competitions, alpinism and aeronautics are left out, as are medals of mixed-nation teams and the 1906 Games.",
            "Joined as one nation: Russia, the Soviet Union and their later teams; Egypt and the United Arab "
            "Republic (with Syria, 1960); Australia and Australasia.",
            "The West Indies Federation, which sent only men to its one Games (1960) and won two medals, is not counted. "
            "Some early teams were one or two athletes.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
