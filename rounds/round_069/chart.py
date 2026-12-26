"""Icicle chart of Rio 2016: sports, different contests, gold medal events."""

import json
import re
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
STEP, TOP = 4.1, 84  # height of one event; top of the columns
W, H = 1250, 1342
WEIGHT_SPORTS = ["Boxing", "Judo", "Taekwondo", "Weightlifting", "Wrestling"]
NAMES = {
    "Athletics": "Track and field",
    "Football": "Soccer",
    "Hockey": "Field hockey",
    "Equestrianism": "Equestrian",
    "Modern Pentathlon": "Modern pentathlon",
    "Rugby Sevens": "Rugby sevens",
    "Synchronized Swimming": "Synchronized swimming",
    "Table Tennis": "Table tennis",
    "Water Polo": "Water polo",
}


def split_event(sport: str, event: str) -> tuple[str, str]:
    """Return (sex category, contest): the event name without sex or weight class."""
    x = event.removeprefix(sport).strip()
    found = re.search(r"\b(Men|Women|Mixed)\b", x)
    sex = found.group(1) if found else "Mixed"
    x = re.sub(r"\b(Men's|Women's|Mixed)\s*", "", x)
    if sport in WEIGHT_SPORTS:
        x = re.sub(r"^([A-Za-z-]*weight|Open Class),?\s*", "", x)
    if sport == "Rowing":
        x = x.replace("Lightweight ", "")
    x = x.replace("Person Heavyweight", "Person")  # dinghies
    x = re.sub(r"^(80|100|110) metres Hurdles", "Sprint hurdles", x)
    x = x.replace("Team Pursuit, 4,000 metres", "Team Pursuit")
    return sex, x.strip()


def totals(g: pd.DataFrame) -> dict:
    contests = g.groupby(["sport", "contest"]).ngroups
    by_sex = g.groupby(["sport", "contest", "sex"]).ngroups
    return {
        "events": len(g),
        "contests": contests,
        "extra_sex": by_sex - contests,
        "extra_weight": len(g) - by_sex,
    }


def growth(e: pd.DataFrame) -> dict:
    """Split the 1964-2016 rise in events: contests new or dropped, and contests held in both."""
    n = e.groupby(["sport", "contest", "year"]).size().unstack(fill_value=0)
    new, dropped = n[n[1964] == 0], n[n[2016] == 0]
    both = n[(n[1964] > 0) & (n[2016] > 0)]
    added = int(n[2016].sum() - n[1964].sum())
    net_new = int(new[2016].sum() - dropped[1964].sum())
    return {
        "contests_not_held_1964": len(new),
        "events_in_contests_not_held_1964": int(new[2016].sum()),
        "contests_dropped": len(dropped),
        "events_in_contests_dropped": int(dropped[1964].sum()),
        "contests_in_both": len(both),
        "events_in_both_1964": int(both[1964].sum()),
        "events_in_both_2016": int(both[2016].sum()),
        "added_by_new_net_of_dropped": net_new,
        "added_by_contests_in_both": added - net_new,
        "contests_in_both_pct_of_growth": round(100 * (added - net_new) / added, 1),
        "new_contests_pct_of_growth": round(100 * net_new / added, 1),
    }


def spread(y: np.ndarray, gap: float) -> np.ndarray:
    """Move labels as little as possible so that neighbours are at least gap apart."""
    blocks = []
    for v in y:
        blocks.append([v, 1])  # centre, number of labels
        while len(blocks) > 1:
            (c0, n0), (c1, n1) = blocks[-2:]
            if c1 - c0 >= gap * (n0 + n1) / 2:
                break
            # merge: the mean of the labels' own targets, corrected for their offsets
            t0, t1 = c0 + gap * n1 / 2, c1 - gap * n0 / 2
            blocks[-2:] = [[(t0 * n0 + t1 * n1) / (n0 + n1), n0 + n1]]
    return np.array([c + gap * (i - (n - 1) / 2) for c, n in blocks for i in range(n)])


def main() -> None:
    ss.enable()
    o = pd.read_parquet("data/olympics.parquet", columns=["year", "season", "sport", "event"])
    e = o[(o.season == "Summer") & o.year.isin([1964, 2016])].drop_duplicates().copy()
    e[["sex", "contest"]] = [split_event(s, v) for s, v in zip(e.sport, e.event)]
    then, now = totals(e[e.year == 1964]), totals(e[e.year == 2016])
    grew = growth(e)

    # Order: events per contest (most divided first), then events, then name
    g = e[e.year == 2016].copy()
    s = g.groupby("sport").agg(events=("event", "size"), contests=("contest", "nunique"))
    s = s.reset_index()
    s["ratio"] = s.events / s.contests
    s = s.sort_values(["ratio", "events", "sport"], ascending=[False, False, True])
    g["s_rank"] = g.sport.map({v: i for i, v in enumerate(s.sport)})
    g["c_size"] = g.groupby(["sport", "contest"]).event.transform("size")
    g["sex_rank"] = g.sex.map({"Men": 0, "Women": 1, "Mixed": 2})
    g = g.sort_values(
        ["s_rank", "c_size", "contest", "sex_rank", "event"],
        ascending=[True, False, True, True, True],
    ).reset_index(drop=True)
    g["y"], g["y2"] = TOP + g.index * STEP, TOP + (g.index + 1) * STEP

    c = g.groupby(["sport", "contest"], sort=False).agg(
        y=("y", "min"), y2=("y2", "max"), n=("event", "size"), sexes=("sex", "nunique")
    )
    c = c.reset_index()
    c["kind"] = np.where(c.n > c.sexes, "weight", np.where(c.n > 1, "sex", "one"))
    r = g.groupby("sport", sort=False).agg(y=("y", "min"), y2=("y2", "max")).reset_index()

    sx = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
    sy = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)

    def column(df, x, x2, color, line):
        return (
            alt.Chart(df.assign(x=x, x2=x2))
            .mark_rect(stroke=ss.WHITE, strokeWidth=line)
            .encode(x=sx, x2="x2:Q", y=sy, y2="y2:Q", color=color)
        )

    def text(rows, size, color=ss.INK, weight="normal", align="left"):
        d = pd.DataFrame(rows, columns=["x", "y", "t"])
        m = dict(align=align, baseline="middle", fontSize=size, color=color, fontWeight=weight)
        return alt.Chart(d).mark_text(**m).encode(x=sx, y=sy, text="t:N")

    c["fill"] = c.kind.map({"weight": ss.INK, "sex": ss.SLATE, "one": ss.MIST})
    g["fill"] = g.sex.map({"Men": ss.BLUE, "Women": ss.PINE, "Mixed": ss.MINT})
    fill = alt.Color("fill:N", scale=None)
    columns = [
        column(r, 170, 290, alt.value(ss.SKY), 1.4),
        column(c, 292, 520, fill, 1),
        column(g, 522, 720, fill, 0.7),
    ]

    # Sport names, spread so that they never touch, with short leaders
    r["mid"] = (r.y + r.y2) / 2
    r["ly"] = spread(r.mid.to_numpy(), 16)
    lead = pd.concat(
        [
            pd.DataFrame({"sport": r.sport, "x": 144, "y": r.ly, "k": 0}),
            pd.DataFrame({"sport": r.sport, "x": 167, "y": r.mid, "k": 1}),
        ]
    )
    leaders = (
        alt.Chart(lead)
        .mark_line(color=ss.SLATE, strokeWidth=0.8, opacity=0.6)
        .encode(x=sx, y=sy, detail="sport:N", order="k:Q")
    )
    names = r.assign(name=r.sport.replace(NAMES), bold=r.sport.isin(WEIGHT_SPORTS))
    labels = [
        text(
            [(139, q.ly, q.name_) for q in d.rename(columns={"name": "name_"}).itertuples()],
            13,
            ss.INK if bold else ss.SLATE,
            "bold" if bold else "normal",
            "right",
        )
        for bold, d in names.groupby("bold")
    ]
    big = c[c.kind == "weight"].copy()
    big["name"] = np.where(
        big.contest == "", big.sport, big.contest.replace("Double Sculls", "Double sculls")
    )
    big = big[big.n >= 4]
    inside = text(
        [(302, (q.y + q.y2) / 2, f"{q.name}: {q.n} events") for q in big.itertuples()],
        13,
        ss.WHITE,
        "bold",
    )

    five = s[s.sport.isin(WEIGHT_SPORTS)]
    n_five, c_five = int(five.events.sum()), int(five.contests.sum())
    up_g = 100 * (now["events"] / then["events"] - 1)
    up_c = 100 * (now["contests"] / then["contests"] - 1)
    end = TOP + n_five * STEP
    L, C1, C2 = 790, 1150, 1225
    bracket = pd.DataFrame(
        {"k": range(4), "x": [730, 742, 742, 730], "y": [TOP + 1, TOP + 1, end - 1, end - 1]}
    )
    K = 480  # top of the key
    keys = pd.DataFrame(
        [
            (L + 7, K + 60, ss.INK),
            (L + 7, K + 86, ss.SLATE),
            (L + 7, K + 112, ss.MIST),
            (L + 7, K + 178, ss.BLUE),
            (L + 7, K + 204, ss.PINE),
            (L + 7, K + 230, ss.MINT),
        ],
        columns=["x", "y", "c"],
    )
    rows = [
        ("Gold medal events", "events"),
        ("Different contests", "contests"),
        ("Extra events: more than one sex category", "extra_sex"),
        ("Extra events: weight classes", "extra_weight"),
    ]
    T = 900  # top of the table
    ys = [T + 72, T + 106, T + 140, T + 174]
    lines = pd.DataFrame({"x": L, "x2": C2, "y": [T + 55, T + 89, T + 123, T + 157]})
    side = [
        text([(170, 34, str(len(s)))], 34, weight="bold"),
        text([(292, 34, str(now["contests"]))], 34, weight="bold"),
        text([(522, 34, str(now["events"]))], 34, weight="bold"),
        text(
            [(170, 64, "sports"), (292, 64, "different contests"), (522, 64, "gold medal events")],
            14,
            ss.SLATE,
        ),
        alt.Chart(bracket).mark_line(color=ss.INK, strokeWidth=1.5).encode(x=sx, y=sy, order="k:Q"),
        text([(L, 170, f"{c_five} contests, {n_five} events")], 26, weight="bold"),
        text(
            [
                (L, 206, "Boxing, judo, taekwondo and weightlifting are one"),
                (L, 228, "contest each, and wrestling is two. Weight classes and"),
                (L, 250, "separate men's and women's divisions turn those six"),
                (
                    L,
                    272,
                    f"contests into {100 * n_five / now['events']:.0f}% of all the events in Rio.",
                ),
            ],
            15,
            ss.SLATE,
        ),
        text([(L, K, "How to read the columns")], 17, weight="bold"),
        text([(L, K + 32, "Each contest, by how it is divided")], 14, weight="bold"),
        text([(L, K + 150, "Each gold medal event")], 14, weight="bold"),
        alt.Chart(keys)
        .mark_square(size=190, opacity=1)
        .encode(x=sx, y=sy, color=alt.Color("c:N", scale=None)),
        text(
            [
                (L + 26, K + 60, "Into weight classes"),
                (L + 26, K + 86, "By sex category only"),
                (L + 26, K + 112, "Not divided: one event"),
                (L + 26, K + 178, "Men's event"),
                (L + 26, K + 204, "Women's event"),
                (L + 26, K + 230, "Mixed or open event"),
            ],
            14,
            ss.SLATE,
        ),
        text(
            [(L, T, f"Since 1964: events up {up_g:.0f}%, contests up {up_c:.0f}%")],
            17,
            weight="bold",
        ),
        alt.Chart(lines).mark_rule(color=ss.MIST).encode(x=sx, x2="x2:Q", y=sy),
        text([(C1, T + 38, "1964"), (C2, T + 38, "2016")], 14, ss.SLATE, align="right"),
        text([(L, y, t) for y, (t, _) in zip(ys, rows)], 14, ss.SLATE),
        text([(C1, y, str(then[k])) for y, (_, k) in zip(ys, rows)], 15, ss.SLATE, align="right"),
        text(
            [(C2, y, str(now[k])) for y, (_, k) in zip(ys, rows)], 15, weight="bold", align="right"
        ),
    ]

    new_pct = grew["new_contests_pct_of_growth"]
    both_pct = grew["contests_in_both_pct_of_growth"]
    side.append(
        text(
            [
                (
                    L,
                    T + 216,
                    f"Contests not held in 1964 supply {new_pct:.0f}% of the added events,",
                ),
                (
                    L,
                    T + 238,
                    f"after subtracting the {grew['contests_dropped']} contests dropped since. The",
                ),
                (L, T + 260, f"other {both_pct:.0f}% comes from more sex categories and weight"),
                (L, T + 282, "classes in contests held in both years."),
            ],
            15,
            ss.SLATE,
        )
    )

    chart = alt.layer(*columns, leaders, *labels, inside, *side).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=f"Rio 2016 had {now['events']} gold medal events but only {now['contests']} different contests",
        subtitle=[
            "All events at the 2016 Summer Olympics. A contest is an event with its sex category and weight class set aside: the men's and",
            "women's 100 metres are one contest, and so are all 14 judo events. Block height is the number of events; most divided sports on top.",
        ],
        note=[
            "Different distances, strokes, apparatus, boats, and team or individual versions count as different contests. Contests are matched on event names in the data.",
            "Also treated as one contest: the sprint hurdles (80, 100 and 110 m), the two team pursuits, lightweight and open rowing, and heavyweight and other dinghies with the same crew.",
            "Decathlon and heptathlon stay separate. Judo's open class in 1964 counts as a weight class.",
        ],
    )
    ss.save(chart, HERE)

    added = now["events"] - then["events"]
    facts = {
        "rio_2016": now,
        "tokyo_1964": then,
        "sports_2016": len(s),
        "events_growth_pct": round(up_g, 1),
        "contests_growth_pct": round(up_c, 1),
        "events_added": added,
        "contests_added": now["contests"] - then["contests"],
        "extra_sex_added": now["extra_sex"] - then["extra_sex"],
        "extra_weight_added": now["extra_weight"] - then["extra_weight"],
        "new_contests_pct_of_growth": new_pct,
        "growth_1964_2016": {k: v for k, v in grew.items() if k != "new_contests_pct_of_growth"},
        "five_weight_sports": {
            "events": n_five,
            "contests": c_five,
            "events_pct": round(100 * n_five / now["events"], 1),
        },
        "contest_events_labelled": {q.name: int(q.n) for q in big.itertuples()},
        "contests_not_divided": int((c.kind == "one").sum()),
        "by_sport_events_contests": {
            q.sport: [int(q.events), int(q.contests)] for q in s.itertuples()
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
