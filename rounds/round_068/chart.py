"""Paired sunbursts: what athletes from the smallest and largest Olympic teams compete in."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
W, H = 1280, 700
CY = 355
HOLE, MID, RIM = 92, 184, 262  # radii of the two rings
SPRINTS = {
    "Athletics Men's 100 metres": "Men's 100 m",
    "Athletics Women's 100 metres": "Women's 100 m",
    "Swimming Men's 50 metres Freestyle": "Men's 50 m freestyle",
    "Swimming Women's 50 metres Freestyle": "Women's 50 m freestyle",
}
FIRST, LAST = list(SPRINTS)[:2], list(SPRINTS)[2:]


def entries(start=2000, end=2016):
    """Summer entries with the size of each athlete's team at that Games."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(start, end) & ~o.noc.isin(["ROT", "IOA"])]
    o = o.drop_duplicates(["id", "games", "event"])
    size = o.groupby(["games", "noc"]).id.nunique().rename("team_size").reset_index()
    return o.merge(size, on=["games", "noc"])


def one_event_each(d):
    """One row per athlete per Games: a sprint if they entered one, else their most common event."""
    n = d.event.map(d.event.value_counts())
    d = d.assign(sprint=d.event.isin(list(SPRINTS)), n=n)
    d = d.sort_values(["sprint", "n", "event"], ascending=[False, False, True])
    return d.drop_duplicates(["id", "games"])


def facts_for(d):
    a = one_event_each(d)
    medal = d[d.medal.notna()].drop_duplicates(["id", "games"])
    teams = a.groupby(["games", "noc"]).sprint
    return {
        "teams": int(teams.ngroups),
        "athletes": len(a),
        "sprinters": int(a.sprint.sum()),
        "sprint_pct": round(100 * a.sprint.mean(), 1),
        "each_sprint_pct": {v: round(100 * (a.event == k).mean(), 1) for k, v in SPRINTS.items()},
        "events_entered": int(d.event.nunique()),
        "medallists": len(medal),
        "medallist_pct": round(100 * len(medal) / len(a), 1),
        "sprint_medallists": int(d[d.medal.notna() & d.event.isin(list(SPRINTS))].id.nunique()),
        "teams_with_a_sprinter": int(teams.any().sum()),
        "teams_only_sprinters": int(teams.all().sum()),
        "sport_pct": (100 * a.sport.value_counts(normalize=True)).round(1).head(12).to_dict(),
    }


def segments(d):
    """Angles for both rings. Sprints meet at 12 o'clock: track first, swimming last."""
    a = one_event_each(d)
    sports = a.sport.value_counts()
    middle = [s for s in sports.index if s not in ("Athletics", "Swimming")]
    order = ["Athletics", *middle, "Swimming"]
    inner, outer, at = [], [], 0.0
    step = 2 * np.pi / len(a)
    for sport in order:
        ev = a[a.sport == sport].event.value_counts()
        ev = ev.sort_index().sort_values(ascending=False, kind="stable")
        names = [e for e in FIRST if e in ev] + [e for e in ev.index if e not in SPRINTS]
        names += [e for e in LAST if e in ev]
        start = at
        for e in names:
            kind = "other"
            if e in SPRINTS:
                kind = "women" if "Women" in e else "men"
            outer.append({"event": e, "kind": kind, "a0": at, "a1": at + ev[e] * step})
            at += ev[e] * step
        main = sport in ("Athletics", "Swimming")
        share = (at - start) / (2 * np.pi)
        inner.append({"sport": sport, "main": main, "a0": start, "a1": at, "share": share})
    return pd.DataFrame(inner), pd.DataFrame(outer)


def arcs(df, cx, r0, r1, color, opacity, stroke):
    return (
        alt.Chart(df)
        .mark_arc(
            innerRadius=r0,
            outerRadius=r1,
            color=color,
            fillOpacity=opacity,
            stroke=ss.WHITE,
            strokeWidth=stroke,
        )
        .encode(
            theta=alt.Theta("a0:Q", scale=None, stack=None),
            theta2="a1",
            x=alt.value(cx),
            y=alt.value(CY),
        )
    )


def text(rows, size=13, color=ss.INK, weight="normal", align="center", angle=0):
    df = pd.DataFrame(rows, columns=["x", "y", "t"])
    return (
        alt.Chart(df)
        .mark_text(
            fontSize=size,
            color=color,
            fontWeight=weight,
            align=align,
            baseline="middle",
            angle=angle % 360,
        )
        .encode(
            x=alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None),
            y=alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None),
            text="t:N",
        )
    )


def at_angle(cx, angle, r):
    return cx + r * np.sin(angle), CY - r * np.cos(angle)


NAMES = {"Athletics": "Track and field", "Water Polo": "Water polo"}


def sunburst(d, cx, f, big, heading, detail):
    inner, outer = segments(d)
    out = [
        arcs(inner[inner.main], cx, HOLE, MID, ss.SLATE, 0.38, 1.2),
        arcs(inner[~inner.main], cx, HOLE, MID, ss.SLATE, 0.16, 1.2),
        arcs(outer[outer.kind == "other"], cx, MID + 2, RIM, ss.SLATE, 0.22, 0.5),
        arcs(outer[outer.kind == "men"], cx, MID + 2, RIM, ss.BLUE, 1, 1),
        arcs(outer[outer.kind == "women"], cx, MID + 2, RIM, ss.PINE, 1, 1),
        text([(cx, 14, heading)], 18, weight="bold"),
        text([(cx, 38, detail)], 13, ss.SLATE),
        text([(cx, CY - 12, big)], 42, ss.INK, "bold"),
        text([(cx, CY + 20, "ran or swam one"), (cx, CY + 37, "of four sprints")], 13, ss.SLATE),
    ]
    for s in inner.itertuples():
        if s.share < 0.03:
            continue
        mid = (s.a0 + s.a1) / 2
        x, y = at_angle(cx, mid, (HOLE + MID) / 2)
        name = NAMES.get(s.sport, s.sport)
        if s.share > 0.12:
            words = ["Track", "and field"] if s.sport == "Athletics" else [name]
            rows = [(x, y - 9 * len(words) + 18 * i, w) for i, w in enumerate(words)]
            rows.append((x, y - 9 * len(words) + 18 * len(words), f"{100 * s.share:.0f}%"))
            out.append(text(rows, 14, weight="bold"))
        else:
            name += f" {100 * s.share:.0f}%" if s.main else ""
            deg = np.degrees(mid) - 90
            out.append(text([(x, y, name)], 11.5, angle=deg + (180 if mid > np.pi else 0)))
    return out, outer


def main():
    ss.enable()
    e = entries()
    small, large = e[e.team_size <= 5], e[e.team_size > 100]
    f = {
        "small": facts_for(small),
        "large": facts_for(large),
        "small_teams_by_games_pct": {},
        "cutoffs_pct": {},
        "events_on_programme": {str(y): int(g.event.nunique()) for y, g in e.groupby("year")},
    }
    for k in (3, 5, 8, 10):
        f["cutoffs_pct"][f"up_to_{k}"] = facts_for(e[e.team_size <= k])["sprint_pct"]
    long = entries(1988, 2016)
    for y, g in long[long.team_size <= 5].groupby("year"):
        x = facts_for(g)
        f["small_teams_by_games_pct"][str(y)] = [x["sprint_pct"], x["athletes"]]
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")
    s, g = f["small"], f["large"]
    by_year = {y: f"{v[0]:.0f}%" for y, v in f["small_teams_by_games_pct"].items()}

    c1, c2 = 330, 950
    left, outer = sunburst(
        small,
        c1,
        s,
        f"{s['sprint_pct']:.0f}%",
        "Teams of 1 to 5 athletes",
        f"{s['athletes']:,} athletes in {s['teams']} teams",
    )
    right, _ = sunburst(
        large,
        c2,
        g,
        f"{g['sprint_pct']:.1f}%",
        "Teams of more than 100 athletes",
        f"{g['athletes']:,} athletes in {g['teams']} teams",
    )
    layers = left + right
    for o in outer[outer.kind != "other"].itertuples():
        mid = (o.a0 + o.a1) / 2
        x, y = at_angle(c1, mid, (MID + RIM) / 2 + 1)
        x -= 5 * np.sin(mid)  # keeps the wide first line clear of the curved rim
        name = SPRINTS[o.event]
        who, distance = name.replace(" freestyle", "").split(" ", 1)
        pct = f"{s['each_sprint_pct'][name]:.0f}%"
        rows = [(x, y - 17, who), (x, y, distance), (x, y + 17, pct)]
        layers.append(text(rows, 13, ss.WHITE, "bold"))
    below = CY + RIM + 34
    layers += [
        text(
            [(c1, below, f"{s['medallist_pct']}% won a medal, none of them in a sprint")],
            15,
            weight="bold",
        ),
        text(
            [
                (
                    c1,
                    below + 23,
                    f"{s['teams_with_a_sprinter']} of the {s['teams']} teams had at least one sprinter",
                )
            ],
            13,
            ss.SLATE,
        ),
        text([(c2, below, f"{g['medallist_pct']:.0f}% won a medal")], 15, weight="bold"),
        text(
            [
                (
                    c2,
                    below + 23,
                    f"They entered {g['events_entered']} different events; the smallest teams entered {s['events_entered']}",
                )
            ],
            13,
            ss.SLATE,
        ),
    ]
    layers.append(text([(c2, CY - RIM - 32, "The same four sprints")], 13, ss.BLUE, "bold"))
    tick = pd.DataFrame({"x": [c2], "y": [CY - RIM - 22], "y2": [CY - RIM - 4]})
    layers.append(
        alt.Chart(tick).mark_rule(color=ss.BLUE, strokeWidth=1.5).encode(x="x:Q", y="y:Q", y2="y2")
    )
    chart = alt.layer(*layers).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            "A third of athletes from the tiniest Olympic teams enter one of four sprints;",
            f"from the biggest, it is {g['sprint_pct']:.1f}%",
        ],
        subtitle=[
            "Athletes at the Summer Games, 2000-2016, by the sport (inner ring) and event (outer ring)"
            " they entered. Angle shows the share of athletes.",
            "The four sprints: 100 metres on the track and 50 metres freestyle in the pool,"
            " men's (blue) and women's (green).",
            f"Why 2000-2016: in the smallest teams the sprint share was {by_year['1992']} in 1992 and"
            f" {by_year['1996']} in 1996, then jumped to {by_year['2000']} in 2000. The count stops at 2016"
            " because many later rows have no country code.",
        ],
        note=[
            "Each athlete counts once per Games. Anyone in several events is placed in a sprint if they"
            " entered one, otherwise in their event with the most athletes from that group.",
            "A team is a national Olympic committee's athletes at one Games. Teams of 6 to 100 are not"
            " shown. Independent and refugee athletes are left out. Sports under 3% are not labelled.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
