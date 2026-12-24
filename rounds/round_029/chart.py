"""Which swimming strokes share medallists? A four-node network, 1968-2024."""

import json
from itertools import combinations
from math import pi
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STROKES = ["Freestyle", "Backstroke", "Breaststroke", "Butterfly"]
# Medallists who got a second id in 2018-2026 (same sex, birth year and stroke): new id -> first id
SAME = {
    140289: 17687,  # Cate Campbell
    140375: 67746,  # Katie Ledecky
    140491: 76218,  # Kylie Masse
    140353: 88651,  # Penny Oleksiak
    140146: 92529,  # Adam Peaty
    140107: 103877,  # Yevgeny Rylov
    140494: 108198,  # Emily Seebohm
    140286: 111543,  # Sarah Sjöström
    146938: 140524,  # Tatjana Schoenmaker (-Smith)
}
W, H = 1140, 640
XY = {
    "Freestyle": (175, 330),
    "Butterfly": (500, 110),
    "Backstroke": (500, 550),
    "Breaststroke": (930, 330),
}
PX = 2.5  # link thickness in pixels per shared medallist
R = 88  # radius of the freestyle circle


def swims():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.sport == "Swimming") & ~o.event.str.contains("Relay|Open Water|Marathon")].copy()
    o["stroke"] = o.event.str.extract(f"({'|'.join(STROKES)})")[0]
    o["id"] = o.id.replace(SAME)
    return o.dropna(subset="stroke")


def full_programme(o):
    """Games with 100 m and 200 m events for both sexes in all four strokes."""
    d = o.assign(m=o.event.str.extract(r"\b(100|200) metres")[0]).dropna(subset="m")
    n = d.groupby("year").apply(lambda g: len(g[["stroke", "sex", "m"]].drop_duplicates()))
    return sorted(int(y) for y in n[n == 16].index)


def main():
    ss.enable()
    everything = swims()
    o = everything[everything.year >= 1968]
    sets = o[o.medal.notna()].groupby("id").stroke.agg(lambda v: frozenset(v))
    before = everything[(everything.year < 1968) & everything.medal.notna()]
    before = before.groupby("id").stroke.agg(lambda v: frozenset(v))
    nodes = {s: int(sets.map(lambda v, s=s: s in v).sum()) for s in STROKES}
    pairs = {p: int(sets.map(lambda v, p=p: set(p) <= v).sum()) for p in combinations(STROKES, 2)}
    # Entrants: did a swimmer in this stroke also enter another stroke at the same Games?
    entered = o.groupby(["id", "year"]).stroke.agg(lambda v: frozenset(v))
    tried = {
        s: round(100 * entered[entered.map(lambda v, s=s: s in v)].map(len).gt(1).mean())
        for s in STROKES
    }
    is_br = sets.map(lambda v: "Breaststroke" in v)
    crossers = o[o.id.isin(sets[sets.map(len) > 1].index) & o.medal.notna()]
    full = full_programme(everything)
    assert min(full) == 1968 and len(full) == 15 and len(SAME) == 9
    f = {
        "medallists_by_stroke": nodes,
        "shared_medallists": {" + ".join(p): n for p, n in pairs.items()},
        "breaststroke_medallists": nodes["Breaststroke"],
        "breaststroke_with_another_stroke": int((is_br & (sets.map(len) > 1)).sum()),
        "other_medallists": int((~is_br).sum()),
        "other_medallists_two_or_more_strokes": int((~is_br & (sets.map(len) > 1)).sum()),
        "merged_athlete_numbers": len(SAME),
        "three_strokes": int((sets.map(len) > 2).sum()),
        "entered_another_stroke_same_games_pct": tried,
        "breaststroke_with_another_stroke_before_1968": int(
            before.map(lambda v: "Breaststroke" in v and len(v) > 1).sum()
        ),
        "crossers": crossers.groupby("id")
        .agg(name=("name", "first"), strokes=("stroke", lambda v: " + ".join(sorted(set(v)))))
        .to_dict("records"),
        "marchand": o[o.name.eq("Léon Marchand") & o.medal.notna()][
            ["year", "event", "medal"]
        ].to_dict("records"),
    }
    (HERE / "facts.json").write_text(
        json.dumps(f, indent=2, ensure_ascii=False, default=int), encoding="utf-8"
    )
    print({k: v for k, v in f.items() if k != "crossers"})

    ex = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, W], nice=False))
    ey = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[H, 0], nice=False))
    size = pi * R**2 / nodes["Freestyle"]

    link = []
    for (a, b), n in pairs.items():
        link.append((*XY[a], *XY[b], n, "Breaststroke" in (a, b)))
    link = pd.DataFrame(link, columns=["x", "y", "x2", "y2", "n", "key"])

    def rules(rows, **mark):
        return alt.Chart(rows).mark_rule(**mark).encode(x=ex, y=ey, x2="x2", y2="y2")

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    layers = [rules(link[link.n == 0], color=ss.SLATE, strokeWidth=1.5, strokeDash=[3, 6])]
    for row in link[link.n > 0].sort_values("n").itertuples():
        one = link.loc[[row.Index]]
        layers.append(rules(one, color=ss.WHITE, strokeWidth=PX * row.n + 8))
        layers.append(
            rules(
                one,
                color=ss.BLUE if row.key else ss.SKY,
                strokeWidth=PX * row.n,
            )
        )
    dots = pd.DataFrame(
        [(*XY[s], nodes[s] * size, s == "Breaststroke") for s in STROKES],
        columns=["x", "y", "s", "key"],
    )
    for key, color in ((False, ss.INK), (True, ss.BLUE)):
        layers.append(
            alt.Chart(dots[dots.key == key])
            .mark_point(
                shape="circle", filled=True, color=color, opacity=1, stroke=ss.WHITE, strokeWidth=4
            )
            .encode(x=ex, y=ey, size=alt.Size("s:Q", scale=None))
        )
    p = {frozenset(k): v for k, v in pairs.items()}

    def n(a, b):
        return p[frozenset((a, b))]

    white = {"align": "center", "color": ss.WHITE}
    num = {"fontSize": 20, "fontWeight": "bold"}
    body = {"fontSize": 14, "color": ss.SLATE, "lineHeight": 19, "baseline": "top"}
    layers += [
        text([(x, y - 9, s) for s, (x, y) in XY.items()], **white, fontSize=14, fontWeight="bold"),
        text([(x, y + 13, f"{nodes[s]}") for s, (x, y) in XY.items()], **white, fontSize=17),
        text([(105, 100, f"{n('Freestyle', 'Butterfly')} swimmers")], **num),
        text(
            [(105, 116, "won medals in both,\nMark Spitz and Michael\nPhelps among them")], **body
        ),
        text([(150, 486, f"{n('Freestyle', 'Backstroke')} swimmers")], **num),
        text([(150, 502, "Natalie Coughlin and\nJohn Naber among them")], **body),
        text([(518, 238, f"{n('Butterfly', 'Backstroke')} swimmers")], **num),
        text(
            [(650, 118, f"{n('Breaststroke', 'Butterfly')} swimmer: Léon Marchand")],
            **num,
            color=ss.BLUE,
        ),
        text([(650, 134, "Gold in the 200 m of each stroke, Paris 2024")], **body),
        text([(690, 312, "No one")], fontSize=16, fontWeight="bold", align="center"),
        text([(745, 468, "No one")], fontSize=16, fontWeight="bold"),
        text([(850, 478, "Few even try")], fontSize=16, fontWeight="bold"),
        text(
            [
                (
                    850,
                    494,
                    f"{tried['Breaststroke']}% of breaststroke swimmers\n"
                    "entered another stroke at the\n"
                    f"same Games. In butterfly, {tried['Butterfly']}% did;\n"
                    f"in backstroke, {tried['Backstroke']}%.",
                )
            ],
            **body,
        ),
    ]
    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"Of {nodes['Breaststroke']} Olympic breaststroke medallists since 1968,",
            "only Léon Marchand has won a medal in another stroke",
        ],
        subtitle=[
            "Swimmers with an individual medal in each stroke, Summer Games 1968-2024. "
            "Circle area shows the number of medallists.",
            "Link thickness shows how many of them won medals in both strokes, at any Games. "
            "Dotted: none.",
        ],
        note=[
            "Relays, open water and individual medley (all four strokes in one race) are not "
            "counted. One swimmer, Kristin Otto, won medals in three strokes and is in three links.",
            "1968 was the first Games with 100 m and 200 m races for men and women in all four "
            f"strokes. Before that, {f['breaststroke_with_another_stroke_before_1968']} swimmers "
            "won medals in breaststroke and another stroke.",
            "Nine medallists listed under two athlete numbers in the data were merged.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
