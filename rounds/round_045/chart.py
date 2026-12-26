"""How nations win: a ternary plot of measured, head-to-head and judged Summer medals."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
FIRST, LAST, MIN_MEDALS = 1948, 2016, 50
SIDE, LEFT, TOP = 1080, 110, 56
HEIGHT = SIDE * np.sqrt(3) / 2
W, H = SIDE + 2 * LEFT, 1096
BASE = TOP + HEIGHT
OPPONENT = (
    "Badminton,Baseball,Basketball,Beach Volleyball,Boxing,Fencing,Football,Handball,Hockey,Judo,"
    "Rugby Sevens,Softball,Table Tennis,Taekwondo,Tennis,Volleyball,Water Polo,Wrestling"
).split(",")
JUDGED = "Gymnastics,Rhythmic Gymnastics,Trampolining,Diving,Synchronized Swimming".split(",")
WAYS = ["measured", "opponent", "judged"]
# Names in the crowded lower left, set by hand: lines of text, x, y of the first line, align.
FIXED = {
    "GBR": (["Great Britain"], 292, 930, "right"),
    "DEN": (["Denmark"], 323, 972, "center"),
    "NED": (["Netherlands"], 416, 954, "right"),
    "FRG": (["West", "Germany"], 441, 955, "left"),
    "GER": (["Germany"], 430, 862, "left"),
    "GRE": (["Greece"], 437, 884, "center"),
    "FIN": (["Finland"], 487, 872, "left"),
    "EUN": (["Unified Team"], 567, 828, "left"),
    "UKR": (["Ukraine"], 523, 836, "right"),
}
# Leader lines run from the edge of the circle to this point beside the name.
LEADERS = {"FRG": (438, 952), "GER": (427, 864), "FIN": (484, 875), "EUN": (565, 824)}


def at_xy(opponent, judged):
    """Pixel position for shares between 0 and 1; the third share is what is left."""
    return LEFT + SIDE * (opponent + judged / 2), BASE - HEIGHT * judged


def load():
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(FIRST, LAST) & o.medal.notna()]
    o = o[o.sport != "Art Competitions"].drop_duplicates(["year", "event", "noc", "medal"])
    judged = o.sport.isin(JUDGED) | o.event.str.contains("Dressage")
    o = o.assign(way=np.where(o.sport.isin(OPPONENT), "opponent", "measured"))
    o.loc[judged, "way"] = "judged"
    return o


def label(x, y, t, px=12, weight="normal", color=ss.INK, align="left", angle=0):
    return dict(x=x, y=y, t=t, px=px, weight=weight, color=color, align=align, angle=angle)


def place(d, cross, boxes):
    """Greedy labels: biggest nation first, first spot clear of circles and earlier labels."""
    circles, out = np.vstack([d[["x", "y", "r"]].to_numpy(), [*cross, 9]]), []
    for q in d.sort_values("n", ascending=False).itertuples():
        if q.noc in FIXED or q.noc in ("JAM", "ETH", "CUB", "USA"):
            continue
        w, gap = 6.5 * len(q.name) + 2, q.r + 4
        spots = [
            (gap, 0, "left"),
            (-gap, 0, "right"),
            (0, -gap - 6, "center"),
            (0, gap + 6, "center"),
        ]
        spots += [(gap * 0.75, s * gap * 0.8, "left") for s in (-1, 1)]
        spots += [(-gap * 0.75, s * gap * 0.8, "right") for s in (-1, 1)]
        spots += [
            (sx * 4, sy * (gap + 13), a) for sy in (-1, 1) for sx, a in ((1, "left"), (-1, "right"))
        ]
        for dx, dy, align in spots:
            x, y = q.x + dx, q.y + dy
            x0 = x - {"left": 0, "right": w, "center": w / 2}[align]
            box = (x0, y - 7, x0 + w, y + 7)
            if box[3] > BASE - 2 and (q.judged > 0 or box[1] < BASE + 2):
                continue
            nx = np.clip(circles[:, 0], box[0], box[2])
            ny = np.clip(circles[:, 1], box[1], box[3])
            hit = np.hypot(circles[:, 0] - nx, circles[:, 1] - ny) < circles[:, 2]
            clash = any(
                box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in boxes
            )
            if not hit.any() and not clash:
                boxes.append(box)
                out.append(label(x, y, q.name, 12, "normal", ss.INK, align))
                break
    return out


def main():
    ss.enable()
    o = load()
    geo = pd.read_csv(DATA / "reference" / "noc.csv").set_index("noc")
    table = o.groupby(["noc", "way"]).size().unstack(fill_value=0)[WAYS]
    world = table.sum()
    d = table.assign(n=table.sum(axis=1)).query("n >= @MIN_MEDALS").join(geo.name).reset_index()
    for way in WAYS:
        d[way + "_pct"] = 100 * d[way] / d.n
    d["p"] = [
        chi2_contingency([table.loc[k], world - table.loc[k]], correction=False).pvalue
        for k in d.noc
    ]
    d["x"], d["y"] = at_xy(d.opponent / d.n, d.judged / d.n)
    d["r"] = 0.72 * np.sqrt(d.n)
    d["size"] = np.pi * d.r**2
    d["hero"] = d.noc.isin(["JAM", "CUB"])
    d = d.sort_values("n", ascending=False)
    k = d.set_index("noc")
    official = pd.read_parquet(DATA / "medal_table.parquet")
    official = official[(official.season == "Summer") & official.year.between(FIRST, LAST)]
    gold = o[(o.medal == "Gold") & (o.noc == "CUB")].way.value_counts(normalize=True)
    jud = d.sort_values("judged_pct", ascending=False)
    facts = {
        "years": [FIRST, LAST],
        "min_medals": MIN_MEDALS,
        "medals": int(world.sum()),
        "official_table_medals_incl_1948_art": int(official.total.sum()),
        "world_pct": (100 * world / world.sum()).round(1).to_dict(),
        "world_pct_whole": (100 * world / world.sum()).round().astype(int).to_dict(),
        "nations_shown": len(d),
        "nations_differing_p01": int((d.p < 0.01).sum()),
        "jamaica": k.loc["JAM", ["n", *WAYS]].astype(int).to_dict(),
        "cuba": k.loc["CUB", ["n", *WAYS]].astype(int).to_dict(),
        "cuba_opponent_pct": round(k.loc["CUB", "opponent_pct"], 1),
        "cuba_gold_opponent_pct": round(100 * gold["opponent"], 1),
        "cuba_boxing": int(((o.noc == "CUB") & (o.sport == "Boxing")).sum()),
        "jamaica_athletics": int(((o.noc == "JAM") & (o.sport == "Athletics")).sum()),
        "top_judged_pct": jud.set_index("name").judged_pct.head(6).round(1).to_dict(),
        "nations": d.set_index("name")[["n", "measured_pct", "opponent_pct", "judged_pct"]]
        .round(1)
        .to_dict("index"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    sx, sy = alt.Scale(domain=[0, W], nice=False), alt.Scale(domain=[H, 0], nice=False)

    def at(df):
        return alt.Chart(df).encode(
            x=alt.X("x:Q", scale=sx, axis=None), y=alt.Y("y:Q", scale=sy, axis=None)
        )

    grid, texts = [], []
    for p in (0, 0.2, 0.4, 0.6, 0.8):
        ends = [
            ((p, 0), (p, 1 - p)),  # constant opponent share
            ((0, p), (1 - p, p)),  # constant judged share
            ((1 - p, 0), (0, 1 - p)),  # constant measured share
        ]
        for a, b in ends:
            (x, y), (x2, y2) = at_xy(*a), at_xy(*b)
            grid.append(dict(x=x, y=y, x2=x2, y2=y2, edge=p == 0))
        if p:
            pct = f"{100 * p:.0f}%"
            x, y = at_xy(p, 0)
            texts.append(label(x, y + 40, pct, 12, "normal", ss.SLATE, "center"))
            x, y = at_xy(1 - p, p)
            texts.append(label(x + 9, y, pct, 12, "normal", ss.SLATE))
            x, y = at_xy(0, 1 - p)
            texts.append(label(x - 9, y, pct, 12, "normal", ss.SLATE, "right"))
    grid = pd.DataFrame(grid)
    apex, bl, br = at_xy(0, 1), at_xy(0, 0), at_xy(1, 0)
    jam, cub, wm = k.loc["JAM"], k.loc["CUB"], world / world.sum()
    wx, wy = at_xy(wm.opponent, wm.judged)
    top = list(facts["top_judged_pct"].items())[:3]
    usa = k.loc["USA"]
    texts += [
        label(apex[0], apex[1] - 34, "From the judges", 17, "bold", ss.INK, "center"),
        label(
            apex[0], apex[1] - 14, "gymnastics, diving, dressage", 13, "normal", ss.SLATE, "center"
        ),
        label(0, BASE + 72, "Against the clock or tape", 17, "bold"),
        label(0, BASE + 92, "races, jumps, throws, lifts, targets", 13, "normal", ss.SLATE),
        label(W, BASE + 72, "Against an opponent", 17, "bold", ss.INK, "right"),
        label(W, BASE + 92, "fights, matches, team games", 13, "normal", ss.SLATE, "right"),
        label(
            (bl[0] + br[0]) / 2,
            BASE + 62,
            "Share won against an opponent \u2192",
            12,
            "normal",
            ss.SLATE,
            "center",
        ),
        label(
            LEFT + SIDE * 0.25 - 52,
            BASE - HEIGHT / 2 - 14,
            "\u2190 Share won against the clock or tape",
            12,
            "normal",
            ss.SLATE,
            "center",
            -60,
        ),
        label(
            LEFT + SIDE * 0.75 + 52,
            BASE - HEIGHT / 2 - 14,
            "\u2190 Share won from the judges",
            12,
            "normal",
            ss.SLATE,
            "center",
            60,
        ),
        label(jam.x - 14, BASE - 44, "Jamaica", 17, "bold", ss.BLUE, "right"),
        label(jam.x - 14, BASE - 24, f"{jam.measured} of {jam.n}", 13, 600, ss.BLUE, "right"),
        label(cub.x, BASE + 25, "Cuba", 17, "bold", ss.BLUE, "center"),
        label(cub.x, BASE + 45, f"{cub.opponent} of {cub.n}", 13, 600, ss.BLUE, "center"),
        label(
            apex[0],
            BASE - HEIGHT * 0.52,
            "Nobody lives by the judges",
            17,
            "bold",
            ss.INK,
            "center",
        ),
        label(
            apex[0],
            BASE - HEIGHT * 0.52 + 22,
            f"{top[0][0]}, {top[1][0]} and {top[2][0]}",
            13,
            "normal",
            ss.SLATE,
            "center",
        ),
        label(
            apex[0],
            BASE - HEIGHT * 0.52 + 40,
            f"lean on them most, at {top[2][1]:.0f}-{top[0][1]:.0f}%",
            13,
            "normal",
            ss.SLATE,
            "center",
        ),
    ]
    texts += [
        label(usa.x, usa.y - 7, "United", 12, 600, ss.INK, "center"),
        label(usa.x, usa.y + 7, "States", 12, 600, ss.INK, "center"),
    ]
    taken = [(cub.x - 38, BASE + 12, cub.x + 38, BASE + 54)]
    taken += [
        (at_xy(p, 0)[0] - 15, BASE + 32, at_xy(p, 0)[0] + 15, BASE + 48)
        for p in (0.2, 0.4, 0.6, 0.8)
    ]
    for lines, x, y, align in FIXED.values():
        for i, t in enumerate(lines):
            texts.append(label(x, y + 13 * i, t, align=align))
            w = 6.5 * len(t) + 2
            x0 = x - {"left": 0, "right": w, "center": w / 2}[align]
            taken.append((x0, y + 13 * i - 7, x0 + w, y + 13 * i + 7))
    leaders = []
    for noc, (x2, y2) in LEADERS.items():
        q = k.loc[noc]
        reach = q.r / np.hypot(x2 - q.x, y2 - q.y)
        leaders.append(dict(x=q.x + reach * (x2 - q.x), y=q.y + reach * (y2 - q.y), x2=x2, y2=y2))
    auto = place(d, (wx, wy), taken)
    named = {t["t"] for t in auto} | {"Jamaica", "Ethiopia", "Cuba", "United States"}
    unnamed = d[~d.name.isin(named) & ~d.noc.isin(FIXED)].name.tolist()
    assert not unnamed, f"circles without a name: {unnamed}"
    texts += auto
    plate = pd.DataFrame(
        [
            dict(
                x=apex[0] - 116,
                x2=apex[0] + 116,
                y=BASE - HEIGHT * 0.52 - 14,
                y2=BASE - HEIGHT * 0.52 + 52,
            )
        ]
    )
    layers = [
        at(grid[~grid.edge]).mark_rule(color=ss.MIST, strokeWidth=1).encode(x2="x2", y2="y2"),
        at(plate).mark_rect(color=ss.WHITE).encode(x2="x2", y2="y2"),
        at(grid[grid.edge]).mark_rule(color=ss.SLATE, strokeWidth=1.2).encode(x2="x2", y2="y2"),
        at(pd.DataFrame([dict(x=jam.x, y=BASE, x2=cub.x)]))
        .mark_rule(color=ss.BLUE, strokeWidth=4)
        .encode(x2="x2"),
        at(d[~d.hero])
        .mark_circle(color=ss.SLATE, opacity=0.45, stroke=ss.WHITE, strokeWidth=1)
        .encode(size=alt.Size("size:Q", scale=None, legend=None)),
        at(d[d.hero])
        .mark_circle(color=ss.BLUE, opacity=1, stroke=ss.WHITE, strokeWidth=1)
        .encode(size=alt.Size("size:Q", scale=None, legend=None)),
        at(pd.DataFrame(leaders)).mark_rule(color=ss.SLATE, strokeWidth=1).encode(x2="x2", y2="y2"),
        at(pd.DataFrame([dict(x=wx, y=wy)])).mark_point(
            shape="cross", filled=True, color=ss.INK, size=150, opacity=1
        ),
    ]
    for (px, weight, color, align, angle), g in pd.DataFrame(texts).groupby(
        ["px", "weight", "color", "align", "angle"]
    ):
        layers.append(
            at(g)
            .mark_text(
                fontSize=px,
                fontWeight=weight,
                color=color,
                align=align,
                angle=angle % 360,
                baseline="middle",
            )
            .encode(text="t:N")
        )
    fw = facts["world_pct_whole"]
    chart = ss.finish(
        alt.layer(*layers).properties(width=W, height=H),
        title=[
            "Jamaica won every Summer Olympic medal against the clock or tape;",
            f"next door, Cuba won {facts['cuba_opponent_pct']:.0f}% of its medals by beating an opponent",
        ],
        subtitle=[
            f"How {len(d)} nations won their Summer medals, {FIRST}-{LAST}. The nearer a circle is to a corner, the more medals came that way.",
            f"Circle area shows medals won. Black cross: all nations together ({fw['measured']}% clock or tape, {fw['opponent']}% opponent, {fw['judged']}% judges).",
        ],
        note=[
            f"Nations with at least {MIN_MEDALS} medals, as they competed. {facts['nations_differing_p01']} of the {len(d)} differ from the rest of the world by more than chance (chi-square, p < 0.01).",
            "One medal per event, so a team medal counts once. Clock or tape also covers sailing, shooting, archery, golf, modern pentathlon, jumping and eventing.",
            "Boxing, judo, wrestling and taekwondo can give two bronzes, which adds to the opponent share. "
            f"Counting golds only, Cuba's is {facts['cuba_gold_opponent_pct']:.0f}%.",
            "Ethiopia lies under Jamaica, also at 100%.",
            "Stops at 2016 because some later team medals are missing from the athlete records. Art Competitions are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
