"""Olympians who competed in both Summer and Winter Games: which sports they joined, and which came first."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
START, END = 1948, 2016
SUMMER = ["Athletics", "Cycling", "Hockey", "Other summer"]  # left to right along the spine
WINTER = ["Other winter", "Ice Hockey", "Cross Country Skiing", "Speed Skating", "Bobsleigh"]
LABEL = {
    "Athletics": "Track and field",
    "Cycling": "Cycling",
    "Hockey": "Field hockey",
    "Ice Hockey": "Ice hockey",
    "Cross Country Skiing": "Cross-country\nskiing",
    "Speed Skating": "Speed\nskating",
    "Bobsleigh": "Bobsleigh",
}
STEP, MIN_BLOCK, GAP, MID_GAP = 6, 96, 12, 44  # px
BAND, SQUASH = 29, 0.54  # half-height of the spine; arc height / arc half-width
SPRINT = r"(?:100|200|400) metres(?: Hurdles)?$|110 metres Hurdles|4 x [14]00 metres Relay"


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year.between(START, END) & (o.sport != "Art Competitions")]
    seasons = o.groupby("id").season.nunique()
    dual = o[o.id.isin(seasons[seasons == 2].index)]
    first = dual.groupby(["id", "season", "sport"]).year.min().reset_index()
    pairs = first[first.season == "Summer"].merge(
        first[first.season == "Winter"], on="id", suffixes=("_s", "_w")
    )
    # Until 1992 both Games shared a year and the Winter Games came first, so a tie is Winter first.
    start = dual.groupby(["id", "season"]).year.min().unstack()
    pairs["up"] = pairs.id.map(start.Summer < start.Winter)
    pairs["summer_sport_first"] = pairs.year_s < pairs.year_w
    return o, dual, pairs


def check_calendar():
    e = pd.read_parquet(ROOT / "data" / "editions.parquet")
    e = e[e.year.between(START, 1992)].dropna(subset=["opening_ceremony"])
    e["date"] = pd.to_datetime(e.opening_ceremony.astype(str), errors="coerce", format="mixed")
    t = e.pivot_table(index="year", columns="season", values="date", aggfunc="min").dropna()
    assert len(t) >= 11 and (t.Winter < t.Summer).all(), t


def layout(p):
    """Block positions on the spine, then one slot per line at each end, ordered so arcs nest."""
    width = {}
    for col, names in (("s", SUMMER), ("w", WINTER)):
        n = p.groupby([col, "up"]).size().groupby(level=0).max()
        width |= {k: max(MIN_BLOCK, n[k] * STEP + 8) for k in names}
    x, left = 0, {}
    for k in SUMMER + WINTER:
        x += MID_GAP - GAP if k == WINTER[0] else 0
        left[k] = x
        x += width[k] + GAP
    total = x - GAP
    p = p.sort_values(["up", "s", "w", "year_s", "id"]).reset_index(drop=True)
    p["i"] = p.groupby(["up", "s", "w"]).cumcount()
    for col, other, order, sign in (("s", "w", WINTER, 1), ("w", "s", SUMMER, -1)):
        q = p.assign(far=-p[other].map(order.index), j=sign * p.i).sort_values(["far", "j"])
        rank = q.groupby(["up", col]).cumcount()
        size = q.groupby(["up", col])["id"].transform("size")
        p["x" + col] = q[col].map(left) + q[col].map(width) / 2 + (rank - (size - 1) / 2) * STEP
    return p, left, width, total


def main():
    ss.enable()
    check_calendar()
    o, dual, p = load()
    p["s"] = p.sport_s.where(p.sport_s.isin(SUMMER), "Other summer")
    p["w"] = p.sport_w.where(p.sport_w.isin(WINTER), "Other winter")
    p, left, width, total = layout(p)

    tb = p[(p.s == "Athletics") & (p.w == "Bobsleigh")]
    cs = p[(p.s == "Cycling") & (p.w == "Speed Skating")]
    tb_events = dual[dual.id.isin(tb.id) & (dual.sport == "Athletics")]
    sprint = tb_events[tb_events.event.str.contains(SPRINT)].id.nunique()
    yr = dual.groupby(["id", "season"]).year.min().unstack()
    both = dual[dual.medal.notna()].groupby(["id", "name"]).season.nunique()
    others = {
        k: sorted(p.loc[p[k] == v, "sport_" + k].unique())
        for k, v in (("s", "Other summer"), ("w", "Other winter"))
    }
    # The side of the spine follows an athlete's first Games; the named pairs follow the sports.
    # For the two highlighted pairs the two readings must agree.
    assert (tb.up == tb.summer_sport_first).all() and (cs.up == cs.summer_sport_first).all()
    facts = {
        "dual_athletes": int(dual.id.nunique()),
        "all_athletes": int(o.id.nunique()),
        "one_in": int(round(o.id.nunique() / dual.id.nunique(), -1)),
        "lines": len(p),
        "athletes_with_two_lines": int((p.groupby("id").size() == 2).sum()),
        "summer_first": int((yr.Summer < yr.Winter).sum()),
        "winter_first": int((yr.Summer >= yr.Winter).sum()),
        "same_year": int((yr.Summer == yr.Winter).sum()),
        "track_bobsleigh": int(tb.id.nunique()),
        "track_first": int(tb.up.sum()),
        "bobsleigh_first": int((~tb.up).sum()),
        "track_bobsleigh_sprinters": int(sprint),
        "cycling_skating": int(cs.id.nunique()),
        "skating_first": int((~cs.up).sum()),
        "cycling_first": int(cs.up.sum()),
        "all_bobsledders": int(o[o.sport == "Bobsleigh"].id.nunique()),
        "all_cyclists": int(o[o.sport == "Cycling"].id.nunique()),
        "medal_both": [n for _, n in both[both == 2].index],
        "other_summer": others["s"],
        "other_winter": others["w"],
        "line_counts": {f"{a} / {b}": int(n) for (a, b), n in p.groupby(["s", "w"]).size().items()},
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    p["kind"] = np.select(
        [p.index.isin(tb.index), ~p.up & p.index.isin(cs.index)], ["track", "ice"], "other"
    )
    theta = np.linspace(np.pi, 0, 40)
    arcs = []
    for r in p.itertuples():
        half, sign = (r.xw - r.xs) / 2, 1 if r.up else -1
        x = (r.xs + r.xw) / 2 + half * np.cos(theta)
        y = sign * (BAND + half * SQUASH * np.sin(theta))
        arcs.append(pd.DataFrame({"x": x, "y": y, "line": r.Index, "k": range(40), "kind": r.kind}))
    arcs = pd.concat(arcs)
    top = float(np.ceil(arcs.y.max())) + 6
    bottom = float(np.floor(arcs.y.min())) - 6
    ice = arcs[arcs.kind == "ice"]  # its note sits just under the lowest point of the band
    ice_x, ice_y = float((ice.x.min() + ice.x.max()) / 2), float(ice.y.min())

    sx = alt.Scale(domain=[0, total], nice=False)
    sy = alt.Scale(domain=[bottom, top], nice=False)

    def ex(f):
        return alt.X(f, type="quantitative", scale=sx, axis=None)

    def ey(f):
        return alt.Y(f, type="quantitative", scale=sy, axis=None)

    def lines(kind, **mark):
        return (
            alt.Chart(arcs[arcs.kind == kind])
            .mark_line(interpolate="natural", **mark)
            .encode(x=ex("x"), y=ey("y"), detail="line:N", order="k:Q")
        )

    def text(x, y, t, **mark):
        mark = {"align": "left", "baseline": "top", "lineBreak": "\n", **mark}
        d = pd.DataFrame({"x": [x], "y": [y], "t": [t]})
        return alt.Chart(d).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    LABEL["Other summer"] = f"{len(others['s'])} other\nsports"
    LABEL["Other winter"] = f"{len(others['w'])} other\nsports"
    blocks = pd.DataFrame(
        [
            {
                "x": left[k],
                "x2": left[k] + width[k],
                "y": -BAND + 2,
                "y2": BAND - 2,
                "season": "Summer" if k in SUMMER else "Winter",
            }
            for k in SUMMER + WINTER
        ]
    )
    names = [
        text(
            left[k] + width[k] / 2,
            8.5 if "\n" in LABEL[k] else 0,
            LABEL[k],
            align="center",
            baseline="middle",
            fontSize=17 if k in ("Athletics", "Bobsleigh") else 13,
            fontWeight="bold",
            lineHeight=17,
            color=ss.WHITE if k in SUMMER else ss.INK,
        )
        for k in SUMMER + WINTER
    ]
    head = {"fontSize": 17, "fontWeight": "bold"}
    body = {"fontSize": 14, "color": ss.SLATE, "lineHeight": 19}
    f = facts
    who = f["medal_both"]
    chart = alt.layer(
        lines("ice", color=ss.SKY, strokeWidth=2),
        lines("track", color=ss.BLUE, strokeWidth=2.4),
        # Grey lines go last so each one can be followed across the light blue band.
        lines("other", color=ss.SLATE, strokeWidth=1.6, opacity=0.6),
        alt.Chart(blocks)
        .mark_rect(cornerRadius=4)
        .encode(
            x=ex("x"),
            x2="x2",
            y=ey("y"),
            y2="y2",
            color=alt.Color("season:N", scale=ss.fixed(ss.SEASON), legend=None),
        ),
        *names,
        text(0, top, "Summer Games first \u2192", **head),
        text(0, top - 24, f"{f['summer_first']} athletes: arcs above the sports", **body),
        text(0, bottom + 44, "Winter Games first \u2190", **head),
        text(0, bottom + 20, f"{f['winter_first']} athletes: arcs below the sports", **body),
        text(total, top, "From the track to the sled", align="right", **{**head, "color": ss.BLUE}),
        text(
            total,
            top - 24,
            f"{f['track_first']} of the {f['track_bobsleigh']} did\ntrack and field first.\n"
            f"{sprint} of the {f['track_bobsleigh']} had run sprints,\nhurdles or sprint relays",
            align="right",
            **body,
        ),
        text(
            total,
            bottom + 63,
            "From the sled to the track",
            align="right",
            **{**head, "color": ss.BLUE},
        ),
        text(
            total,
            bottom + 39,
            f"{f['bobsleigh_first']} of the {f['track_bobsleigh']} did\nbobsleigh first",
            align="right",
            **body,
        ),
        text(ice_x, ice_y - 7, "From the ice to the bike", align="center", **head),
        text(
            ice_x,
            ice_y - 29,
            f"Light blue: {f['skating_first']} of {f['cycling_skating']} skater-cyclists skated first",
            align="center",
            **body,
        ),
    ).properties(width=total, height=top - bottom)
    pretty = {"Modern Pentathlon": "modern pentathlon"}

    def listing(names):
        names = [pretty.get(n, n.lower()) for n in names]
        return ", ".join(names[:-1]) + " and " + names[-1]

    chart = ss.finish(
        chart,
        title=[
            f"Of the {f['dual_athletes']} Olympians who did both Summer and Winter Games in {START}-{END},",
            f"{f['track_bobsleigh']} paired track and field with bobsleigh",
        ],
        subtitle=[
            f"Athletes who competed at both a Summer and a Winter Olympics, {START}-{END}: about one in "
            f"{f['one_in']:,} Olympians. Each line is one athlete,",
            "joining their Summer sport (left) to their Winter sport (right).",
        ],
        note=[
            f"Three won medals at both: {who[0]}, {who[1]} and {who[2]}.",
            f"{f['athletes_with_two_lines']} athletes did three sports and have two lines. {f['same_year']} did both Games "
            "for the first time in the same year; they count as Winter first, because the Winter Games came earlier in the year.",
            f"Other summer sports: {listing(others['s'])}.",
            f"Other winter sports: {listing(others['w'])}.",
            f"Stops at {END} because many athletes have a new ID in the data from 2018. Art Competitions are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
