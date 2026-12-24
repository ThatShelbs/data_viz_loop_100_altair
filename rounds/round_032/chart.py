"""When a champion leaves, does the title leave the country? One bubble per sport."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MERGE = {"URS": "RUS", "EUN": "RUS", "ROC": "RUS", "FRG": "GER", "GDR": "GER"}
MIN_N = 20
TOP = 62
NAMES = {"Athletics": "Track and field", "Cross Country Skiing": "Cross-country skiing"}
NAMES |= {"Short Track Speed Skating": "Short-track skating", "Speed Skating": "Speed skating"}
NAMES |= {"Alpine Skiing": "Alpine skiing"}
# Label side per sport: l, r, t (above), b (below), tr and br (right, nudged up or down)
SIDE = {"Athletics": "l", "Fencing": "t", "Canoeing": "t", "Alpine Skiing": "b"}
SIDE |= {"Biathlon": "l", "Wrestling": "b", "Cross Country Skiing": "t"}
SIDE |= {"Short Track Speed Skating": "br", "Shooting": "tr", "Speed Skating": "t"}


def handovers():
    """One row per individual title followed by the same event at the next Games."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.sport != "Art Competitions") & (o.year >= 1948)]
    entered = set(zip(o.id, o.event, o.year))
    gold = o[o.medal == "Gold"].drop_duplicates(["id", "year", "season", "event"])
    keys = ["season", "sport", "event", "year"]
    g = gold.groupby(keys).agg(k=("id", "nunique"), id=("id", "first"), noc=("noc", "first"))
    g = g[g.k == 1].reset_index()
    following = {}
    for season, d in o.groupby("season"):
        years = sorted(int(y) for y in d.year.unique())
        following |= {(season, a): b for a, b in zip(years, years[1:])}
    g["next"] = [following.get((s, y), -1) for s, y in zip(g.season, g.year)]
    after = g[["season", "event", "year", "id", "noc"]].rename(columns={"year": "next"})
    t = g.merge(after, on=["season", "event", "next"], suffixes=("", "2"))
    t["back"] = [(i, e, n) in entered for i, e, n in zip(t.id, t.event, t.next)]
    t["same"] = t.id == t.id2
    t["nation"] = t.noc.replace(MERGE) == t.noc2.replace(MERGE)
    t["nation_unmerged"] = t.noc == t.noc2
    teams = set(zip(o.season, o.year, o.noc.replace(MERGE)))
    t["present"] = [k in teams for k in zip(t.season, t.next, t.noc.replace(MERGE))]
    squads = set(zip(o.event, o.year, o.noc.replace(MERGE)))
    t["in_event"] = [k in squads for k in zip(t.event, t.next, t.noc.replace(MERGE))]
    return t


def main():
    ss.enable()
    linked = handovers()
    # With the whole country absent (mostly boycotts) no compatriot could have won
    absent = linked[~linked.back & ~linked.present]
    t = linked.drop(absent.index)
    back, left = t[t.back], t[~t.back]
    s = pd.DataFrame(
        {
            "back_n": back.groupby("sport").size(),
            "kept": back.groupby("sport").same.sum(),
            "left_n": left.groupby("sport").size(),
            "passed": left.groupby("sport").nation.sum(),
        }
    ).fillna(0)
    s = s.astype(int)
    s["x"], s["y"] = 100 * s.kept / s.back_n, 100 * s.passed / s.left_n
    # Compatriot rate if champions had left each sport as often as they returned to it
    w = s[(s.left_n > 0) & (s.back_n > 0)]
    p1, p2 = back.same.mean(), left.nation.mean()
    half = 1.96 * np.sqrt(p1 * (1 - p1) / len(back) + p2 * (1 - p2) / len(left))
    shown = s[(s.back_n >= MIN_N) & (s.left_n >= MIN_N)].reset_index()
    shown["n"] = shown.back_n + shown.left_n
    x0, y0 = 100 * p1, 100 * p2
    facts = {
        "titles_linked": len(linked),
        "left_n_with_absent": len(left) + len(absent),
        "absent_n": len(absent),
        "absent_by_games": absent.groupby("next").size().to_dict(),
        "absent_by_sport": absent.groupby("sport").size().to_dict(),
        "left_pct_with_absent": round(100 * left.nation.sum() / (len(left) + len(absent)), 1),
        "back_country_absent": int((~back.present).sum()),
        "left_compatriot_in_event_n": int(left.in_event.sum()),
        "left_pct_compatriot_in_event": round(100 * left[left.in_event].nation.mean(), 1),
        "titles": len(t),
        "left_n": len(left),
        "left_passed": int(left.nation.sum()),
        "left_pct": round(y0, 1),
        "back_n": len(back),
        "back_kept": int(back.same.sum()),
        "back_pct": round(x0, 1),
        "gap_points": round(x0 - y0, 1),
        "gap_ci95": [round(x0 - y0 - 100 * half, 1), round(x0 - y0 + 100 * half, 1)],
        "back_compatriot_pct": round(100 * (back.nation & ~back.same).mean(), 1),
        "left_pct_same_sport_mix": round(float(np.average(w.y, weights=w.back_n)), 1),
        "left_pct_no_merging": round(100 * left.nation_unmerged.mean(), 1),
        "sports_all": int(t.sport.nunique()),
        "sports_shown": len(shown),
        "pct_of_titles_shown": round(100 * shown.n.sum() / len(t)),
        "min_n": MIN_N,
        "sports": shown.round(1).to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    scale = alt.Scale(domain=[0, TOP], nice=False)

    def enc(cls, field, title=None):
        grid = cls is alt.Y
        ax = alt.Axis(
            values=list(range(0, 61, 10)),
            labelExpr="datum.value + '%'",
            title=title,
            titleFontSize=14,
            grid=grid,
        )
        return cls(field, type="quantitative", scale=scale, axis=ax)

    xt = "Champion came back: how often they won again"
    yt = "Champion did not come back: how often a compatriot won"

    def layer(rows):
        return alt.Chart(rows).encode(x=enc(alt.X, "x", xt), y=enc(alt.Y, "y", yt))

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return layer(df).mark_text(**mark).encode(text="t:N")

    line = pd.DataFrame({"x": [0, TOP], "y": [0, TOP]})
    parity = layer(line).mark_line(color=ss.SLATE, strokeWidth=1.5)
    cross = pd.DataFrame({"x": [0, x0, x0], "y": [y0, y0, 0]})
    cross_line = layer(cross).mark_line(color=ss.INK, strokeWidth=1.5, strokeDash=[5, 4])
    center = layer(pd.DataFrame({"x": [x0], "y": [y0]})).mark_point(
        shape="diamond", color=ss.INK, size=230, opacity=1, stroke=ss.WHITE, strokeWidth=1.5
    )
    size = alt.Size("n:Q", scale=alt.Scale(domain=[0, 645], range=[0, 1500]), legend=None)
    key = {"Boxing": ss.BLUE, "Cross Country Skiing": ss.PINE}
    shown["color"] = shown.sport.map(key).fillna(ss.SLATE)
    shown["strength"] = np.where(shown.sport.isin(list(key)), 1.0, 0.4)
    dots = (
        layer(shown)
        .mark_circle(stroke=ss.WHITE, strokeWidth=1)
        .encode(size=size, color=alt.Color("color:N", scale=None))
        .encode(opacity=alt.Opacity("strength:Q", scale=None))
    )
    labels = []
    for r in shown.itertuples():
        rad = np.sqrt(r.n / 645 * 1500 / np.pi) + 5
        side = SIDE.get(r.sport, "r")
        dx, dy = {
            "r": (rad, 0),
            "l": (-rad, 0),
            "t": (0, -rad - 5),
            "b": (0, rad + 5),
            "br": (rad, 11),
            "tr": (rad, -6),
        }[side]
        align = {"r": "left", "br": "left", "tr": "left", "l": "right"}.get(side, "center")
        big = r.sport in key
        labels.append(
            text(
                [(r.x, r.y, NAMES.get(r.sport, r.sport))],
                dx=dx,
                dy=dy,
                align=align,
                fontSize=16 if big else 13,
                fontWeight="bold" if big else "normal",
                color=key.get(r.sport, ss.SLATE),
            )
        )
    b = shown.set_index("sport").loc["Boxing"]
    c = shown.set_index("sport").loc["Cross Country Skiing"]
    body = {"fontSize": 13, "color": ss.SLATE, "baseline": "top"}
    head = {"fontSize": 17, "fontWeight": "bold", "baseline": "top"}
    chart = alt.layer(
        parity,
        dots,
        cross_line,
        center,
        *labels,
        text([(1.5, 59, "The country is the better bet")], **head, color=ss.PINE),
        text(
            [
                (
                    1.5,
                    57.3,
                    f"Cross-country skiing: a returning champion won again\n{c.kept} times in "
                    f"{c.back_n}. When the champion did not\nenter, a compatriot won "
                    f"{c.passed} times in {c.left_n}.",
                )
            ],
            **body,
        ),
        text([(42, 18.9, "The champion is the better bet")], **head, color=ss.BLUE),
        text(
            [
                (
                    42,
                    17.2,
                    f"Boxing: a returning champion won again\n{b.kept} times in {b.back_n}. When "
                    f"the champion did\nnot enter, a compatriot won {b.passed} in {b.left_n}.",
                )
            ],
            **body,
        ),
        text([(24, 1.8, f"All sports: {x0:.0f}%")], fontSize=14, fontWeight="bold"),
        text([(0.8, y0 + 1.6, f"All sports: {y0:.0f}%")], fontSize=14, fontWeight="bold"),
        text([(55.8, 57.6, "Equally often")], fontSize=13, color=ss.SLATE, align="right"),
    ).properties(width=960, height=960)
    chart = ss.finish(
        chart,
        title=[
            "When an Olympic champion leaves, a compatriot wins the next title",
            f"about as often ({y0:.0f}%) as returning champions do ({x0:.0f}%)",
        ],
        subtitle=[
            f"{len(t):,} individual titles, Summer and Winter Games from 1948, each followed to "
            "the same event at the next Games.",
            "One circle per sport; larger circles are sports with more titles. Above the diagonal, "
            "the country did better without its champion than the champion did.",
        ],
        note=[
            f"Shows the {len(shown)} sports with at least {MIN_N} titles in each group; the "
            f"overall figures use all {facts['sports_all']} sports. Small sports are uncertain by "
            "10 points or more.",
            "Came back means entered the same event at the next Games. Soviet and Russian teams "
            "count as one country, as do East, West and united Germany.",
            f"Left out: {len(absent)} titles where the champion did not come back and the whole "
            "country was absent from the next Games, mostly because of boycotts.",
            "In sports with weight classes, a champion who changed class counts as not coming back.",
            "Handovers from 2014 to 2018 and from 2016 to 2020 are missing because event names "
            "change in the data. Shared golds and team events are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
