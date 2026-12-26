"""Graveyard pictogram: one headstone per event the Summer Olympics had dropped by 2016."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H = 1450, 850
PITCH, ROW, TOP = 38, 51, 74  # stone spacing, row spacing, first ground line
HALF = 20  # half the height of a small stone
SMALL = "M-0.8,1 L-0.8,-0.2 A0.8,0.8 0 0 1 0.8,-0.2 L0.8,1 Z"
LARGE = "M-1.18,1 L-1.18,-0.35 A1.18,0.65 0 0 1 1.18,-0.35 L1.18,1 Z"
PLOTS = {"once": dict(x=0, cols=17), "more": dict(x=694, cols=11)}
SIDE = 1158
NAMED = {
    "Cycling Men's 12-Hours Race": ["12-hour", "cycling race"],
    "Swimming Men's 100 metres Freestyle For Sailors": ["100 m freestyle", "for sailors"],
    "Swimming Men's 200 metres Obstacle Course": ["200 m swimming", "obstacle course"],
    "Equestrianism Men's Long Jump": ["Long jump", "on horseback"],
    "Swimming Men's Plunge For Distance": ["Plunge", "for distance"],
    "Athletics Men's Javelin Throw, Both Hands": ["Javelin throw,", "both hands"],
    "Shooting Men's Dueling Pistol, 30 metres": ["Duelling pistol,", "30 metres"],
}


def lifespans():
    o = pd.read_parquet("data/olympics.parquet")
    fours = o[(o.event == "Rowing Coxless Fours, Women") & (o.year > 2016)].year.min()
    o = o[(o.season == "Summer") & (o.year <= 2016) & (o.sport != "Art Competitions")].copy()
    # "Mixed X" and "Men's X" are one event unless both were held at the same Games
    o["key"] = o.event.str.replace(" Mixed ", " Men's ", regex=False)
    both = o[o.year != 1906].groupby(["key", "year"]).event.nunique()
    clash = both[both > 1].index.get_level_values("key").unique()
    o["key"] = o.key.where(~o.key.isin(clash), o.event)
    in_1906 = set(o[o.year == 1906].key)
    g = (
        o[o.year != 1906]
        .groupby("key")
        .year.agg(first="min", last="max", n="nunique", n_early=lambda y: y[y <= 1920].nunique())
    )
    return g.reset_index(), in_1906, int(fours)


def compute():
    g, in_1906, fours = lifespans()
    gone = g[g["last"] < 2016].sort_values(["last", "key"])
    once, more = gone[gone.n == 1], gone[gone.n > 1]
    started = g[g["first"] < 2016]
    early, late = started[started["first"] <= 1920], started[started["first"] > 1920]
    # Stagings from the second onward that could have been the last, leaving out Rio itself,
    # split by the year of the staging
    later = int((g.n - 1).sum() - ((g["last"] == 2016) & (g.n > 1)).sum())
    later_early = int(g.n_early.sum() - len(early))
    later_late = later - later_early
    first_gone_early = int(early.key.isin(once.key).sum())
    first_gone_late = int(late.key.isin(once.key).sum())
    later_gone_early = int((more["last"] <= 1920).sum())
    later_gone_late = len(more) - later_gone_early
    named = g.set_index("key").loc[list(NAMED)]
    assert (named.n == 1).all()
    facts = dict(
        events_ever=len(g),
        dropped=len(gone),
        dropped_held_once=len(once),
        dropped_held_once_pct=round(100 * len(once) / len(gone)),
        dropped_held_more=len(more),
        events_started_before_2016=len(started),
        first_stagings_1896_1920=len(early),
        first_stagings_1896_1920_never_back=first_gone_early,
        first_stagings_1896_1920_never_back_pct=round(100 * first_gone_early / len(early)),
        later_stagings_1896_1920=later_early,
        later_stagings_1896_1920_never_back=later_gone_early,
        later_stagings_1896_1920_never_back_pct=round(100 * later_gone_early / later_early, 1),
        first_stagings_1924_2012=len(late),
        first_stagings_1924_2012_never_back=first_gone_late,
        first_stagings_1924_2012_never_back_pct=round(100 * first_gone_late / len(late), 1),
        first_stagings_1924_2012_back_pct=round(100 * (1 - first_gone_late / len(late))),
        later_stagings_1924_2012=later_late,
        later_stagings_1924_2012_never_back=later_gone_late,
        later_stagings_1924_2012_never_back_pct=round(100 * later_gone_late / later_late, 1),
        held_once_but_also_in_1906=int(once.key.isin(in_1906).sum()),
        held_once_in_yards_or_miles=int(
            once.key.str.contains(r"\b(?:yard|mile)s?\b", case=False).sum()
        ),
        womens_coxless_fours=dict(
            held=int(g.set_index("key")["last"]["Rowing Women's Coxless Fours"]), returned=fours
        ),
        named={k: int(v) for k, v in named["last"].items()},
        longest_lived_dropped=more.sort_values(["n", "key"])
        .tail(3)[["key", "n"]]
        .to_dict("records"),
    )
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    stones, ground = [], []
    for name, d in (("once", once), ("more", more)):
        p = PLOTS[name]
        for i, year in enumerate(d["last"]):
            r, c = divmod(i, p["cols"])
            stones.append(
                dict(plot=name, x=p["x"] + (c + 0.5) * PITCH, y=TOP + r * ROW + 22, year=str(year))
            )
        for r in range(-(-len(d) // p["cols"])):
            n = min(p["cols"], len(d) - r * p["cols"])
            y = TOP + r * ROW + 22 + HALF
            ground.append(dict(x=p["x"], x2=p["x"] + n * PITCH, y=y, y2=y + 4))
    return facts, pd.DataFrame(stones), ground


def main():
    ss.enable()
    f, stones, ground = compute()
    X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
    Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)
    layers = []

    def text(x, y, s, size=13, color=ss.SLATE, weight="normal", align="left"):
        layers.append(
            alt.Chart(pd.DataFrame([dict(x=x, y=y, s=s)]))
            .mark_text(align=align, baseline="top", fontSize=size, color=color, fontWeight=weight)
            .encode(X, Y, text="s:N")
        )

    def shape(d, path, half, color, opacity=1.0):
        layers.append(
            alt.Chart(d)
            .mark_point(
                shape=path,
                size=4 * half**2,
                filled=True,
                color=color,
                opacity=opacity,
                strokeWidth=0,
            )
            .encode(X, Y)
        )

    big = [
        dict(x=(i + 0.5) * W / len(NAMED), y=750, name=NAMED[k], year=str(f["named"][k]))
        for i, k in enumerate(NAMED)
    ]
    ground.append(dict(x=0, x2=W, y=828, y2=833))
    layers.append(
        alt.Chart(pd.DataFrame(ground)).mark_rect(color=ss.MINT).encode(X, Y, x2="x2:Q", y2="y2:Q")
    )
    for name, color, opacity, ink in (
        ("once", ss.INK, 1, ss.WHITE),
        ("more", ss.SLATE, 0.28, ss.INK),
    ):
        d = stones[stones["plot"] == name]
        shape(d, SMALL, HALF, color, opacity)
        layers.append(
            alt.Chart(d)
            .mark_text(fontSize=11.5, fontWeight=600, color=ink, dy=2)
            .encode(X, Y, text="year:N")
        )
    x2 = PLOTS["more"]["x"]
    text(0, 0, f"Held once: {f['dropped_held_once']} events", 22, ss.INK, "bold")
    text(0, 34, "Year carved on the stone: the only Games that staged it")
    text(x2, 0, f"Held more than once: {f['dropped_held_more']} events", 22, ss.INK, "bold")
    text(x2, 34, "Year carved on the stone: the last Games that staged it")

    def rate(kind, era):
        k = f"{kind}_stagings_{era}"
        return f[f"{k}_never_back_pct"], f"{f[f'{k}_never_back']} of {f[k]:,}"

    first_early, later_early = rate("first", "1896_1920"), rate("later", "1896_1920")
    first_late, later_late = rate("first", "1924_2012"), rate("later", "1924_2012")
    text(SIDE, 0, "In 1896-1920, the first Games", 16, ss.INK, "bold")
    text(SIDE, 21, "was the test", 16, ss.INK, "bold")
    text(SIDE, 50, "Chance that an event never came back")
    text(SIDE, 78, f"{first_early[0]}%", 48, ss.BLUE, "bold")
    text(SIDE, 136, f"after its first Games ({first_early[1]})")
    text(SIDE, 172, f"{later_early[0]}%", 48, ss.INK, "bold")
    text(SIDE, 230, f"after each later Games ({later_early[1]})")
    text(SIDE, 300, "In 1924-2012, few failed it", 16, ss.INK, "bold")
    text(SIDE, 330, "The same chance, almost level:")
    text(SIDE, 358, f"{first_late[0]:.1f}% after a first Games ({first_late[1]})")
    text(SIDE, 380, f"{later_late[0]:.1f}% after each later one ({later_late[1]})")

    text(0, 628, "Seven of the events held once", 16, ss.INK, "bold")
    bd = pd.DataFrame(big)
    shape(bd[["x", "y"]], LARGE, 78, ss.INK)
    for s in big:
        text(s["x"], 700, s["year"], 26, ss.WHITE, "bold", "center")
        text(s["x"], 744, s["name"][0], 15, ss.WHITE, "normal", "center")
        text(s["x"], 765, s["name"][1], 15, ss.WHITE, "normal", "center")

    chart = ss.finish(
        alt.layer(*layers).properties(width=W, height=H),
        title=[
            f"Of the {f['dropped']} events the Summer Olympics had dropped by 2016,",
            f"{f['dropped_held_once']} were held only once",
        ],
        subtitle="Each headstone is one event held at some Summer Games from 1896 on, but no longer on the programme at Rio 2016.",
        note=[
            "Events as named in the data: a new distance or weight class counts as a new event, so some stones mark a change of format, not the end of a contest.",
            "Open (mixed) and men's versions of an event count as one unless both were held at the same Games. Art Competitions are left out.",
            f"The 1906 Games are not counted; {f['held_once_but_also_in_1906']} of the {f['dropped_held_once']} were also held there.",
            "Stops at 2016 because events are named differently in the data after that. Some have returned since: women's coxless fours, "
            f"held only in {f['womens_coxless_fours']['held']} by then, came back in {f['womens_coxless_fours']['returned']}.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
