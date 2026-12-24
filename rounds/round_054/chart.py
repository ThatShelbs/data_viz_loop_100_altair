"""Does keeping the team together help? Team-sport rosters sorted from rebuilt to intact."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
SPORTS = ["Basketball", "Handball", "Hockey", "Ice Hockey", "Volleyball", "Water Polo"]
GROUPS = ["Rebuilt", "Mixed", "Mostly kept"]
WIDTH, GAP = 1120, 22


def teams(sports=SPORTS):
    """One row per national team whose country also entered the event at the previous Games.

    Also counts the medal teams that had a next Games in their event, and those missing from it.
    """
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.sport.isin(sports) & o.year.between(1948, 2016)]
    o = o[~o.event.str.contains("Beach")].drop_duplicates(["id", "games", "event"])
    g = o.groupby(["sport", "event", "noc", "year"], as_index=False).agg(
        ids=("id", frozenset), medal=("medal", lambda s: s.notna().any())
    )
    held = {e: sorted(y.unique()) for e, y in g.groupby("event").year}
    before = {(r.event, r.noc, r.year): r for r in g.itertuples()}
    rows, had_next, missing = [], 0, 0
    for r in g.itertuples():
        i = held[r.event].index(r.year)
        if r.medal and i + 1 < len(held[r.event]):
            had_next += 1
            missing += (r.event, r.noc, held[r.event][i + 1]) not in before
        prev = before.get((r.event, r.noc, held[r.event][i - 1])) if i else None
        if prev is not None:
            kept = len(r.ids & prev.ids)
            rows.append(
                (r.sport, r.event, r.noc, r.year, kept, len(r.ids), prev.medal, bool(r.medal))
            )
    t = pd.DataFrame(rows, columns="sport event noc year kept size prev_medal medal".split())
    t["share"] = t.kept / t["size"]
    # Under a third, a third to a half, more than a half (integer arithmetic, so no rounding)
    t["group"] = np.where(3 * t.kept < t["size"], 0, np.where(2 * t.kept <= t["size"], 1, 2))
    return t, had_next, missing


def layout(t):
    """Side-by-side stripes, rebuilt to intact; equal shares are in seeded random order."""
    t = t.assign(tie=np.random.default_rng(54).random(len(t)))
    t = t.sort_values(["share", "tie"]).reset_index(drop=True)
    step = (WIDTH - 2 * GAP) / len(t)
    t["x"] = t.index * step + t.group * GAP
    t["x2"] = t.x + 0.8 * step
    return t


def rates(t):
    out = []
    for i, d in t.groupby("group"):
        out.append(
            {
                "group": GROUPS[i],
                "won": int(d.medal.sum()),
                "teams": len(d),
                "pct": round(100 * d.medal.mean()),
            }
        )
    return out


def gap(t):
    """Mostly kept minus rebuilt, in points, with a 95% interval clustered by country."""
    a, b = t[t.group == 2], t[t.group == 0]
    diff = a.medal.mean() - b.medal.mean()
    infl = pd.concat([(a.medal - a.medal.mean()) / len(a), -(b.medal - b.medal.mean()) / len(b)])
    se = np.sqrt((infl.groupby(t.noc.reindex(infl.index)).sum() ** 2).sum())
    return [round(100 * v) for v in (diff, diff - 1.96 * se, diff + 1.96 * se)]


def main():
    ss.enable()
    t, had_next, missing = teams()
    with_football = teams([*SPORTS, "Football"])[0]
    top, low = layout(t[t.prev_medal]), layout(t[~t.prev_medal])
    r_top, r_low = rates(top), rates(low)
    facts = {
        "teams": len(t),
        "medal_last_time": r_top,
        "no_medal_last_time": r_low,
        "medal_teams_with_a_next_games": had_next,
        "medal_teams_not_back_under_same_code": missing,
        "medal_teams_not_back_pct": round(100 * missing / had_next),
        "medal_teams_back": had_next - missing,
        "with_football_medal_last_time": rates(with_football[with_football.prev_medal]),
        "all_medal_last_time_pct": round(100 * top.medal.mean()),
        "all_no_medal_last_time_pct": round(100 * low.medal.mean()),
        "kept_minus_rebuilt_points_ci95": {
            "medal_last_time": gap(top),
            "no_medal_last_time": gap(low),
        },
        "median_share_kept_pct": {
            "medal_last_time": round(100 * top.share.median()),
            "no_medal_last_time": round(100 * low.share.median()),
        },
        "gap_without_us_mens_basketball": gap(
            top[~((top.noc == "USA") & (top.event == "Basketball Men's Basketball"))]
        ),
        "half_cutoff_medal_last_time": {
            "kept_half_or_more_pct": round(100 * top[top.share >= 0.5].medal.mean()),
            "kept_under_half_pct": round(100 * top[top.share < 0.5].medal.mean()),
        },
        "quarter_cutoff_medal_last_time": {
            "kept_a_quarter_or_less_pct": round(100 * top[top.share <= 0.25].medal.mean()),
            "kept_a_quarter_or_less_n": int((top.share <= 0.25).sum()),
        },
        "by_sport_medal_last_time": {s: rates(d) for s, d in top.groupby("sport")},
        "by_era_medal_last_time": {
            "to_1980": rates(top[top.year <= 1980]),
            "from_1984": rates(top[top.year >= 1984]),
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))
    height = 560
    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    sy = alt.Scale(domain=[height, 0], nice=False)

    def ex(f):
        return alt.X(f, type="quantitative", scale=sx, axis=None)

    def ey(f):
        return alt.Y(f, type="quantitative", scale=sy, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    def barcode(d, r, y, h, title, detail):
        d = d.assign(y=y, y2=y + h)[["x", "x2", "y", "y2", "medal"]]
        base = alt.Chart(d).encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
        spans = pd.DataFrame(
            [(d.x[i.min()], d.x2[i.max()], y + h + 10) for i in groups_of(r)],
            columns=["x", "x2", "y"],
        )
        mid = (spans.x + spans.x2) / 2
        return [
            text([(0, y - 28, title)], fontSize=17, fontWeight="bold"),
            text([(WIDTH, y - 28, detail)], fontSize=13, color=ss.SLATE, align="right"),
            base.transform_filter("!datum.medal").mark_rect(color=ss.SLATE, opacity=0.22),
            base.transform_filter("datum.medal").mark_rect(color=ss.BLUE),
            alt.Chart(spans)
            .mark_rule(color=ss.SLATE, strokeWidth=1.5)
            .encode(x=ex("x"), x2="x2", y=ey("y")),
            text(
                [(m, y + h + 34, f"{g['pct']}%") for m, g in zip(mid, r)],
                align="center",
                fontSize=26,
                fontWeight="bold",
                color=ss.BLUE,
            ),
            text(
                [
                    (m, y + h + 58, f"{g['won']} of {g['teams']} teams won a medal")
                    for m, g in zip(mid, r)
                ],
                align="center",
                fontSize=13,
                color=ss.SLATE,
            ),
        ], mid

    def groups_of(r):
        start = 0
        for g in r:
            yield np.arange(start, start + g["teams"])
            start += g["teams"]

    a, mid = barcode(
        top,
        r_top,
        106,
        140,
        "Teams that won a medal at the previous Games",
        f"{len(top)} teams, one stripe each",
    )
    b, _ = barcode(
        low,
        r_low,
        384,
        90,
        "Teams that did not",
        f"{len(low)} teams, one stripe each",
    )
    names = [
        ("Rebuilt", "under a third of players kept"),
        ("Mixed", "a third to a half kept"),
        ("Mostly kept", "more than half kept"),
    ]
    heads = [
        text(
            [(m, 10, n[0]) for m, n in zip(mid, names)],
            align="center",
            fontSize=16,
            fontWeight="bold",
        ),
        text(
            [(m, 31, n[1]) for m, n in zip(mid, names)],
            align="center",
            fontSize=13,
            color=ss.SLATE,
        ),
    ]
    chart = alt.layer(*heads, *a, *b).properties(width=WIDTH, height=height)
    g = facts["kept_minus_rebuilt_points_ci95"]["medal_last_time"]
    chart = ss.finish(
        chart,
        title=[
            "Keeping an Olympic medal team together brought no clear edge:",
            f"{r_top[2]['pct']}% won a medal again, against {r_top[0]['pct']}% of rebuilt teams",
        ],
        subtitle=[
            "Each stripe is one national team in basketball, handball, field hockey, ice hockey, "
            "volleyball or water polo, 1952-2016. Blue: it won a medal.",
            "Stripes run from the fewest players kept since the previous Games (left) to the most "
            "(right). If keeping a team together helped, blue would gather on the right.",
        ],
        note=[
            "Players kept: share of the roster that also played for the same country in the same "
            "event at the previous Games. Teams with equal shares are in random order.",
            f"Among previous medallists, mostly kept minus rebuilt is {g[0]} points "
            f"(95% interval {g[1]} to +{g[2]}), so the gap could be chance. Without US men's "
            f"basketball it is {facts['gap_without_us_mens_basketball'][0]} points. "
            "Teams chose their rosters, so this is not proof of cause.",
            "Teams absent from the previous Games, or then under a different country code, are "
            f"left out. {missing} of {had_next} medal teams did not return at the next Games under "
            "the same code and are not counted.",
            "Men's football has had an age limit since 1992, so football is left out. Stops at "
            "2016 because many later team entries have no country.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
