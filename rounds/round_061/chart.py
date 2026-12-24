"""Relay gold and individual gold: how far do the two groups of Olympic champions overlap?"""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.optimize import brentq

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
WIDTH, HEIGHT = 1120, 872
PX_PER_CHAMPION = 335  # one area scale for all four diagrams


START = 1984  # first Games at which heats-only relay swimmers received medals


def champions(start=START):
    """Gold-medal rows in swimming and in track and field, from the start year to 2016."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.sport.isin(["Swimming", "Athletics"]) & (o.medal == "Gold")]
    o = o[o.year.between(start, 2016)].drop_duplicates(["id", "games", "event"])
    return o.assign(relay=o.event.str.contains("Relay"), us=o.noc == "USA")


def summary(d):
    """Champions split into relay only, both and individual only; event wins by country."""
    a = d.groupby("id").agg(relay=("relay", "any"), only=("relay", "all"), us=("us", "any"))
    assert (d.groupby("id").us.nunique() == 1).all()  # nobody won gold both for and against the US
    out = {}
    for us, name in [(True, "us"), (False, "others")]:
        g = a[a.us == us]
        only, relay = int(g.only.sum()), int(g.relay.sum())
        out[name] = {
            "champions": len(g),
            "relay_only": only,
            "both": relay - only,
            "individual_only": len(g) - relay,
            "relay_only_pct": round(100 * only / len(g)),
        }
    e = d.groupby(["relay", "year", "event"]).agg(us=("us", "any"), n=("id", "nunique"))
    for key, flag in [("relays", True), ("individual_events", False)]:
        x = e.loc[flag]
        out[key] = {
            "held": len(x),
            "us_won": int(x.us.sum()),
            "us_won_pct": round(100 * x.us.mean()),
            "champions_per_event": round(x.n.mean(), 1),
        }
    return out


def euler(s):
    """Radii and centre distance so that both circles and their overlap have the right area."""
    k = PX_PER_CHAMPION / np.pi
    r1 = np.sqrt((s["relay_only"] + s["both"]) * k)
    r2 = np.sqrt((s["individual_only"] + s["both"]) * k)

    def lens(d):
        a = np.arccos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1))
        b = np.arccos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
        area = r1 * r1 * (a - np.sin(2 * a) / 2) + r2 * r2 * (b - np.sin(2 * b) / 2)
        return area, a, b

    target = s["both"] * PX_PER_CHAMPION
    d = brentq(lambda v: lens(v)[0] - target, abs(r1 - r2) + 1e-6, r1 + r2 - 1e-6)
    return r1, r2, d, *lens(d)[1:]


def main():
    ss.enable()
    o = champions()
    swim, track = summary(o[o.sport == "Swimming"]), summary(o[o.sport == "Athletics"])
    aus = o[(o.sport == "Swimming") & (o.noc == "AUS")].groupby("id").relay.all()
    longer = {}  # the same shares for earlier start years
    for start in (1964, 1896):
        for sport, g in champions(start).groupby("sport"):
            key = "swimming" if sport == "Swimming" else "track_and_field"
            t = summary(g)
            longer[f"{key}_{start}_2016"] = {
                "us_relay_only_pct": t["us"]["relay_only_pct"],
                "others_relay_only_pct": t["others"]["relay_only_pct"],
                "champions_per_relay": t["relays"]["champions_per_event"],
            }
    # athletes shown as relay only who had won an individual gold before the window opened
    everyone = champions(1896)
    solo = everyone[(everyone.year < START) & ~everyone.relay].groupby("sport").id.agg(set)
    only = o.groupby(["sport", "id"]).relay.all()
    missed = sum(i in solo[sport] for sport, i in only[only].index)
    facts = {
        "swimming": swim,
        "track_and_field": track,
        "australia_swimming": {
            "champions": len(aus),
            "relay_only": int(aus.sum()),
            "relay_only_pct": round(100 * aus.mean()),
        },
        "window": [START, 2016],
        "longer_windows": longer,
        "relay_only_with_earlier_individual_gold": missed,
        "us_swimming_by_sex_pct": {
            sex: summary(g)["us"]["relay_only_pct"]
            for sex, g in o[o.sport == "Swimming"].groupby("sex")
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    sy = alt.Scale(domain=[HEIGHT, 0], nice=False)
    ex = alt.X("x:Q", scale=sx, axis=None)
    ey = alt.Y("y:Q", scale=sy, axis=None)

    def text(rows, **mark):
        mark = {"align": "left", "baseline": "middle", **mark}
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    def disc(x, y, r, color, opacity=1.0):
        df = pd.DataFrame({"x": [x], "y": [y]})
        mark = alt.Chart(df).mark_circle(size=4 * r * r, color=color, opacity=opacity)
        return mark.encode(x=ex, y=ey)

    def rule(x, y, x2, y2, **mark):
        df = pd.DataFrame({"x": [x], "y": [y], "x2": [x2], "y2": [y2]})
        return alt.Chart(df).mark_rule(**mark).encode(x=ex, y=ey, x2="x2", y2="y2")

    layers = [rule(0, 418, WIDTH, 418, color=ss.MIST, strokeWidth=1.5)]
    panels = [
        (0, 0, 238, "United States: swimming", swim["us"], True),
        (640, 0, 238, "Every other country: swimming", swim["others"], False),
        (0, 450, 688, "United States: track and field", track["us"], False),
        (640, 450, 688, "Every other country: track and field", track["others"], False),
    ]
    for left, top, cy, name, s, key in panels:
        r1, r2, d, a, b = euler(s)
        c1 = left + r1
        c2 = c1 + d
        t1, t2 = np.linspace(-a, a, 80), np.linspace(np.pi - b, np.pi + b, 80)
        lens = pd.DataFrame(
            {
                "x": np.r_[c1 + r1 * np.cos(t1), c2 + r2 * np.cos(t2)],
                "y": np.r_[cy + r1 * np.sin(t1), cy + r2 * np.sin(t2)],
                "i": range(160),
            }
        )
        layers += [
            text([(left, top + 10, name)], fontSize=17, fontWeight="bold"),
            text(
                [(left, top + 46, f"{s['relay_only_pct']}%")],
                fontSize=34 if key else 28,
                fontWeight="bold",
                color=ss.BLUE,
            ),
            text(
                [
                    (
                        left + (84 if key else 70),
                        top + 48,
                        f"relay gold only: {s['relay_only']} of {s['champions']} champions",
                    )
                ],
                fontSize=15,
                color=ss.SLATE,
            ),
            disc(c1, cy, r1, ss.BLUE),
            disc(c2, cy, r2, ss.WHITE),
            disc(c2, cy, r2, ss.SLATE, 0.25),
            alt.Chart(lens)
            .mark_line(filled=True, color=ss.INK, strokeWidth=0)
            .encode(x=ex, y=ey, order="i:Q"),
        ]
        spots = [
            ((c1 - r1 + c2 - r2) / 2, s["relay_only"], ss.WHITE, 34 if key else 24),
            ((c2 - r2 + c1 + r1) / 2, s["both"], ss.WHITE, 17),
            ((c1 + r1 + c2 + r2) / 2, s["individual_only"], ss.INK, 17 if key else 24),
        ]
        for x, n, color, size in spots:
            layers.append(
                text(
                    [(x, cy, str(n))], align="center", fontSize=size, fontWeight="bold", color=color
                )
            )
        if key:
            edge = c2 + r2
            mid = spots[1][0]
            layers += [
                text(
                    [(spots[0][0], cy + 28, "relay gold only")],
                    align="center",
                    fontSize=14,
                    color=ss.WHITE,
                ),
                rule(mid + 30, cy - 57, mid + 62, cy - 104, color=ss.SLATE),
                text([(mid + 68, cy - 108, "both relay and")], fontSize=14),
                text([(mid + 68, cy - 90, "individual gold")], fontSize=14),
                text([(edge + 10, cy - 9, "individual")], fontSize=14),
                text([(edge + 10, cy + 9, "gold only")], fontSize=14),
            ]
    rel, ind = swim["relays"], swim["individual_events"]
    why_x = 416
    layers += [
        text([(why_x, 178, "Why the US stands out")], fontSize=15, fontWeight="bold"),
        text(
            [
                (why_x, 178 + 20 * (i + 1), line)
                for i, line in enumerate(
                    [
                        f"It won {rel['us_won_pct']}% of swimming relays",
                        f"but {ind['us_won_pct']}% of individual races.",
                        f"Each relay made {rel['champions_per_event']} champions",
                        "on average, as swimmers",
                        "who raced only in the heats",
                        "also received gold.",
                    ]
                )
            ],
            fontSize=14,
            color=ss.SLATE,
        ),
    ]
    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=[
            f"{swim['us']['relay_only_pct']}% of US Olympic swimming champions won gold only in relays;",
            f"for the rest of the world it is {swim['others']['relay_only_pct']}%",
        ],
        subtitle=[
            f"Everyone who won Olympic gold in swimming or in track and field, {START}-2016, "
            "by the kind of event they won.",
            "Circle and overlap areas show the number of champions, on the same scale throughout.",
        ],
        note=[
            "Each champion counts once per sport, however many golds they won. "
            "Track and field includes jumps, throws, combined events and road races.",
            f"The count starts in {START}, when swimmers who raced only in the relay heats first "
            "received medals. The data credit such swimmers with gold in earlier years too.",
            "It ends in 2016 because many athletes have a new id in the data after that, so their "
            "later golds cannot be linked to their earlier ones.",
            "Two swimmers counted here as relay only, Caeleb Dressel (US) and Emma McKeon "
            "(Australia), went on to win individual gold in Tokyo.",
            f"Australia is the other relay power: {facts['australia_swimming']['relay_only']} of its "
            f"{facts['australia_swimming']['champions']} swimming champions "
            f"({facts['australia_swimming']['relay_only_pct']}%) won gold only in relays.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
