"""Are Olympic medallists taller than their rivals, event by event, and is it only nationality?"""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
FIRST, LAST = 1960, 2016
MIN_N = 20  # medallists, and other entrants, needed per event
CUT = 1.96  # gap divided by its standard error; about 1 in 20 by chance
W, H = 590, 540
X_DOM, Y_DOM = [-6, 10], [0, 10]
RAW, ADJ = "raw", "adj"

LABELS = {  # event: (short name, {panel: (dx, dy, align)})
    "Swimming Men's 50 metres Freestyle": (
        "Men's 50 m freestyle",
        {RAW: (8, 16, "right"), ADJ: (0, -30, "center")},
    ),
    "Swimming Men's 100 metres Freestyle": (
        "Men's 100 m freestyle",
        {RAW: (0, -30, "center"), ADJ: (-10, -13, "right")},
    ),
    "Swimming Men's 1,500 metres Freestyle": (
        "Men's 1,500 m freestyle",
        {RAW: (10, -8, "left"), ADJ: (10, -8, "left")},
    ),
    "Gymnastics Women's Balance Beam": (
        "Balance beam",
        {RAW: (-10, -8, "right"), ADJ: (-10, -10, "right")},
    ),
    "Weightlifting Men's Flyweight": (
        "Flyweight lifting",
        {RAW: (-10, -8, "right"), ADJ: (-24, 18, "center")},
    ),
}


def load():
    """Summer entries 1960-2016 with a known height, plus the set of individual events."""
    d = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    d = d[(d.season == "Summer") & d.year.between(FIRST, LAST)]
    d = d.assign(won=d.medal.notna())
    # Individual events give 3 or 4 medals (two bronzes in combat sports); pairs give 6 or more.
    per_games = d[d.won].groupby(["event", "games"]).size().groupby("event").mean()
    individual = per_games[per_games < 5].index
    coverage = d[d.event.isin(individual)].height.notna().mean()
    return d[d.height.notna()].copy(), individual, coverage


def add_national_height(d):
    """How tall an athlete's compatriots stood against rivals in their own events, in cm."""
    field = d.groupby(["games", "event", "sex"]).height
    d["versus_field"] = d.height - field.transform("mean")
    team = d.groupby(["noc", "sex"]).versus_field
    own = d.groupby(["noc", "sex", "id"]).versus_field
    others = team.transform("size") - own.transform("size")
    d["national"] = (team.transform("sum") - own.transform("sum")) / others.where(others > 0)
    return d[d.national.notna()].copy()


def event_gaps(d, value):
    """Medallists minus everyone else, compared within each Games, event and sex."""
    x = d.assign(value=value)
    x["value"] -= x.groupby(["games", "event", "sex"]).value.transform("mean")
    rows = []
    for event, g in x.groupby("event"):
        a, b = g.value[g.won], g.value[~g.won]
        if min(len(a), len(b)) >= MIN_N:
            se = np.sqrt(a.var() / len(a) + b.var() / len(b))
            rows.append((event, len(a), len(b), a.mean() - b.mean(), se))
    r = pd.DataFrame(rows, columns=["event", "medallists", "others", "gap", "se"])
    r["evidence"] = (r.gap / r.se).abs()
    r["side"] = np.where(r.evidence <= CUT, "unclear", np.where(r.gap > 0, "taller", "shorter"))
    return r


def summary(r):
    n = r.side.value_counts()
    return {
        "events": len(r),
        "taller": int(n["taller"]),
        "shorter": int(n["shorter"]),
        "unclear": int(n["unclear"]),
        "mean_gap_cm": round(float(r.gap.mean()), 2),
    }


def text(x, y, s, **kw):
    kw = {"align": "left", "baseline": "middle", "color": ss.SLATE, "fontSize": 13} | kw
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y]}))
        .mark_text(text=s, **kw)
        .encode(x=alt.X("x:Q"), y=alt.Y("y:Q"))
    )


def panel(r, key, heading, sub):
    s = summary(r)
    x = alt.X(
        "gap:Q",
        scale=alt.Scale(domain=X_DOM, nice=False),
        axis=alt.Axis(
            values=list(range(-6, 11, 2)),
            labelExpr="datum.value > 0 ? '+' + datum.value + ' cm' : "
            "datum.value < 0 ? '−' + -datum.value + ' cm' : 'Same height'",
            title="Medallists shorter  ←   average height gap   →  Medallists taller",
            grid=False,
            labelFlush=False,
        ),
    )
    y = alt.Y(
        "evidence:Q",
        scale=alt.Scale(domain=Y_DOM, nice=False),
        axis=alt.Axis(
            values=[0, 2, 4, 6, 8, 10],
            title="Strength of evidence (gap ÷ its standard error)" if key == RAW else None,
        ),
    )
    lost = r.was_taller & (r.side != "taller")
    r = r.assign(look=np.where(lost, "lost", r.side))
    layers = [
        alt.Chart(pd.DataFrame({"gap": [0]}))
        .mark_rule(color=ss.SLATE, strokeWidth=1)
        .encode(x="gap:Q"),
        alt.Chart(pd.DataFrame({"evidence": [CUT]}))
        .mark_rule(color=ss.INK, strokeWidth=1.2, strokeDash=[5, 4])
        .encode(y="evidence:Q"),
    ]
    styles = {
        "unclear": {"color": ss.SLATE, "opacity": 0.3, "size": 62},
        "lost": {"filled": False, "stroke": ss.BLUE, "strokeWidth": 1.8, "size": 62},
        "shorter": {"color": ss.INK, "opacity": 0.9, "size": 85},
        "taller": {"color": ss.BLUE, "opacity": 0.8, "size": 85},
    }
    for look, style in styles.items():
        q = r[r["look"] == look]
        if len(q):
            layers.append(alt.Chart(q).mark_point(**style).encode(x=x, y=y))
    for event, (name, places) in LABELS.items():
        p = r[r.event == event].iloc[0]
        dx, dy, align = places[key]
        name = [name, f"{p.gap:+.1f} cm".replace("-", "−")]
        layers.append(
            text(p.gap, p.evidence, name, dx=dx, dy=dy, align=align, color=ss.INK, lineHeight=16)
        )
    big = {"fontSize": 34, "fontWeight": "bold"}
    small = {"fontSize": 14, "lineHeight": 18}
    layers += [
        text(0.35, 9.55, str(s["taller"]), color=ss.BLUE, **big),
        text(0.35, 8.85, "events: medallists", color=ss.BLUE, **small),
        text(0.35, 8.5, "clearly taller", color=ss.BLUE, **small),
        text(-5.9, 9.55, str(s["shorter"]), color=ss.INK, **big),
        text(-5.9, 8.85, "events: medallists", color=ss.INK, **small),
        text(-5.9, 8.5, "clearly shorter", color=ss.INK, **small),
        text(9.95, 1.62, "Below the line: no clear gap", align="right", fontSize=12),
        text(9.95, 1.2, f"{s['unclear']} events", align="right", fontSize=12),
    ]
    title = alt.TitleParams(
        heading,
        subtitle=sub,
        fontSize=17,
        subtitleFontSize=13,
        subtitleLineHeight=18,
        offset=14,
        anchor="start",
        frame="group",
    )
    return alt.layer(*layers).properties(width=W, height=H, title=title)


def main():
    ss.enable()
    d, individual, coverage = load()
    d = add_national_height(d)
    x = d[d.event.isin(individual)]
    raw = event_gaps(x, x.height)
    adj = event_gaps(x, x.height - x.national)
    was = raw.set_index("event").side.eq("taller")
    raw["was_taller"], adj["was_taller"] = was.to_numpy(), adj.event.map(was).to_numpy()
    s0, s1 = summary(raw), summary(adj)

    # Check: one averaged row per athlete and event, so repeat Olympians count once.
    def once(value):
        y = x.assign(value=value)
        y["value"] -= y.groupby(["games", "event", "sex"]).value.transform("mean")
        y = y.groupby(["event", "sex", "id"], as_index=False).agg(
            height=("value", "mean"), won=("won", "max")
        )
        return summary(event_gaps(y.assign(games="all"), y.height))

    tops = {n: e for e, (n, _) in LABELS.items()}
    gap = {k: r.set_index("event").gap.round(1) for k, r in ((RAW, raw), (ADJ, adj))}
    used = x[x.event.isin(raw.event)]
    gained = adj.event[~adj.was_taller & (adj.side == "taller")].tolist()
    assert gained == ["Badminton Women's Singles"]  # named in the right panel's subtitle
    was_shorter = raw.side.eq("shorter").to_numpy()
    now_shorter = adj.side.eq("shorter").to_numpy()
    sport = x.drop_duplicates("event").set_index("event").sport
    national = d.groupby(["noc", "sex"]).versus_field.mean().round(1)
    facts = {
        "raw": s0,
        "adjusted": s1,
        "lost_clear_taller": int((adj.was_taller & (adj.side != "taller")).sum()),
        "gained_clear_taller": len(gained),
        "gained_clear_taller_events": gained,
        "shorter_events_by_sport_raw": {
            k: int(v) for k, v in raw.event[was_shorter].map(sport).value_counts().items()
        },
        "gained_clear_shorter": int((now_shorter & ~was_shorter).sum()),
        "lost_clear_shorter": int((was_shorter & ~now_shorter).sum()),
        "average_gap_removed_pct": round(100 * (1 - adj.gap.mean() / raw.gap.mean())),
        "labelled_gap_raw_cm": {n: float(gap[RAW][e]) for n, e in tops.items()},
        "labelled_gap_adjusted_cm": {n: float(gap[ADJ][e]) for n, e in tops.items()},
        "entries": len(used),
        "medallist_entries": int(used.won.sum()),
        "height_coverage_pct": round(100 * coverage, 1),
        "expected_by_chance_each_side": round(0.025 * len(raw), 1),
        "national_height_vs_field_men_cm": {n: float(national[n, "M"]) for n in ("NED", "JPN")},
        "one_row_per_athlete_raw": once(x.height),
        "one_row_per_athlete_adjusted": once(x.height - x.national),
        "cutoff": CUT,
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    left = panel(
        raw,
        RAW,
        "Compared with everyone else in the event",
        [
            f"Average gap across all {s0['events']} events: +{s0['mean_gap_cm']:.2f} cm",
            "Blue: medallists clearly taller. Black: clearly shorter. Grey: no clear gap",
        ],
    )
    right = panel(
        adj,
        ADJ,
        "The same athletes, after allowing for nationality",
        [
            f"Average gap: +{s1['mean_gap_cm']:.2f} cm. "
            f"Rings: {facts['lost_clear_taller']} events no longer clearly taller",
            f"{facts['gained_clear_taller']} event becomes clearly taller: "
            f"women's badminton singles ({s0['taller']} − {facts['lost_clear_taller']} + "
            f"{facts['gained_clear_taller']} = {s1['taller']})",
        ],
    )
    chart = ss.finish(
        alt.hconcat(left, right, spacing=70),
        title=[
            f"Medallists were clearly taller than their rivals in {s0['taller']} of "
            f"{s0['events']} Olympic events.",
            f"Allow for nationality, and it is {s1['taller']}",
        ],
        subtitle=[
            "Each dot is one individual event at the Summer Games, 1960-2016. Further right: "
            "medallists taller than the other entrants.",
            "Higher up: a gap less likely to be luck. Dots above the dashed line are clear gaps.",
        ],
        note=[
            "Nationality: each athlete's height is reduced by how far compatriots of the same sex "
            "stood above or below rivals in their own events "
            f"(Dutch men {facts['national_height_vs_field_men_cm']['NED']:+.1f} cm, Japanese men "
            f"{facts['national_height_vs_field_men_cm']['JPN']:+.1f} cm).".replace("-", "−"),
            "Heights are compared within the same Games, event and sex. Clear means a gap of more "
            "than 1.96 standard errors; luck alone would put about "
            f"{facts['expected_by_chance_each_side']:.0f} events on each side.",
            f"Events with at least {MIN_N} medallists and {MIN_N} others of known height. Height "
            f"is known for {facts['height_coverage_pct']:.0f}% of entries in individual events. "
            "Stops at 2016 because height is sparse after that.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
