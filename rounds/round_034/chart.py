"""Round 034: Gantt timeline of the longest national winning streaks in Olympic events."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
MIN_WINS = 6
BAND = (1956, 1976)
LABELS = {
    "Athletics Men's Hammer Throw": "Hammer, men",
    "Athletics Men's High Jump": "High jump, men",
    "Diving Men's Platform": "Platform diving, men",
    "Ski Jumping Men's Normal Hill, Individual": "Ski jumping, normal hill, men",
    "Athletics Men's 4 x 100 metres Relay": "4 x 100 m relay, men",
    "Diving Women's Platform": "Platform diving, women",
    "Diving Women's Springboard": "Springboard diving, women",
    "Hockey Men's Hockey": "Field hockey, men",
    "Rowing Men's Coxed Eights": "Rowing eights, men",
    "Athletics Men's Decathlon": "Decathlon, men",
    "Athletics Men's Long Jump": "Long jump, men",
    "Fencing Men's Sabre, Team": "Fencing, team sabre, men",
    "Fencing Men's epee, Individual": "Fencing, epee, men",
    "Athletics Men's 400 metres Hurdles": "400 m hurdles, men",
    "Fencing Men's Sabre, Individual": "Fencing, sabre, men",
    "Athletics Men's Pole Vault": "Pole vault, men",
    "Athletics Men's Shot Put": "Shot put, men",
    "Basketball Men's Basketball": "Basketball, men",
    "Diving Men's Springboard": "Springboard diving, men",
    "Athletics Men's 110 metres Hurdles": "110 m hurdles, men",
    "Gymnastics Women's Floor Exercise": "Gymnastics, floor, women",
    "Gymnastics Women's Team All-Around": "Gymnastics, team, women",
    "Biathlon Men's 4 x 7.5 kilometres Relay": "Biathlon relay, men",
    "Swimming Men's 4 x 100 metres Freestyle Relay": "4 x 100 m freestyle relay, men",
    "Archery Women's Individual": "Archery, women",
    "Figure Skating Mixed Pairs": "Pairs figure skating",
    "Athletics Men's 400 metres": "400 m, men",
    "Archery Women's Team": "Archery, team, women",
    "Athletics Men's 3,000 metres Steeplechase": "3,000 m steeplechase, men",
    "Athletics Women's 4 x 400 metres Relay": "4 x 400 m relay, women",
    "Basketball Women's Basketball": "Basketball, women",
    "Swimming Men's 100 metres Backstroke": "100 m backstroke, men",
    "Swimming Men's 200 metres Backstroke": "200 m backstroke, men",
    "Swimming Men's 4 x 100 metres Medley Relay": "4 x 100 m medley relay, men",
    "Table Tennis Women's Singles": "Table tennis, singles, women",
}
NAMES = {"URS": "Soviet Union", "USA": "United States", "GDR": "East Germany"}


def streaks() -> tuple[pd.DataFrame, pd.Series]:
    """Every run of consecutive golds by one nation in one event, over the Games that held it.

    Also returns the winning nations per event and year; a gold shared between nations lists more than one.
    """
    o = pd.read_parquet("data/olympics.parquet")
    o = o[(o.medal == "Gold") & (o.year != 1906) & (o.year <= 2016)]
    o = o[o.sport != "Art Competitions"].copy()
    o["noc"] = o.noc.replace({"EUN": "URS", "RUS": "URS"})
    winners = o.groupby(["event", "year"]).noc.agg(lambda s: sorted(set(s)))
    rows = []
    for event, by_year in winners.groupby(level=0):
        runs = {}
        for (_, year), nations in by_year.items():
            for noc, wins in runs.items():
                if noc not in nations:
                    rows.append((event, noc, wins, year, nations[0]))
            runs = {noc: [*runs.get(noc, []), year] for noc in nations}
        rows += [(event, noc, wins, None, None) for noc, wins in runs.items()]
    df = pd.DataFrame(rows, columns=["event", "noc", "wins", "fell", "by"])
    df["n"] = df.wins.str.len()
    return df, winners


def main() -> None:
    ss.enable()
    runs, winners = streaks()
    d = runs[runs.n >= MIN_WINS].copy()
    d["start"], d["end"] = d.wins.str[0], d.wins.str[-1]
    d["usa"] = d.noc == "USA"
    d["order"] = d.fell.fillna(9999)
    d = d.sort_values(["order", "usa", "start", "event"], ascending=[True, False, True, True])
    d = d.reset_index(drop=True)
    nations = pd.read_csv("data/reference/noc.csv").set_index("noc").name.to_dict() | NAMES
    d["nation"], d["winner"] = d.noc.map(nations), d.by.map(nations)
    d.loc[(d.noc == "URS") & (d.end > 1992), "nation"] = "Soviet Union, Russia"
    d["row"] = [
        LABELS[e] if usa else f"{LABELS[e]} ({nation})"
        for e, usa, nation in zip(d.event, d.usa, d.nation)
    ]
    d["stop"] = d.fell.fillna(2017).astype(int)  # 2017: right edge of an unbroken bar
    d["label"] = [
        f"{w}, {s}" if pd.notna(f) else "still unbroken in 2016"
        for w, s, f in zip(d.winner, d.stop, d.fell)
    ]
    d.loc[(d.fell == 1984) & (d.noc == "URS"), "label"] += " (Soviet boycott)"
    d["rome"] = (d.fell == 1960) & (d.by == "GER")

    shared = [
        {"row": r.row, "year": y, "with": [nations[n] for n in winners[r.event, y] if n != r.noc]}
        for r in d.itertuples()
        for y in r.wins
        if len(winners[r.event, y]) > 1
    ]
    us_rows = set(d.row[d.usa])
    outright = {}  # longest run left in each affected row if golds shared with another nation did not count
    for r in d[d.row.isin([s["row"] for s in shared])].itertuples():
        marks = "".join("x" if len(winners[r.event, y]) == 1 else " " for y in r.wins)
        outright[r.row] = max(map(len, marks.split()))

    broken = d[d.fell.notna()]
    window = broken[broken.fell.between(*BAND)]
    europe = pd.read_csv("data/reference/noc.csv").set_index("noc").continent
    longer = runs[(runs.n >= 7) & runs.fell.notna()]
    shorter = runs[(runs.n >= 5) & runs.fell.notna()]
    usa = d[d.usa]
    f = {
        "min_wins": MIN_WINS,
        "streaks": len(d),
        "streaks_ended": len(broken),
        "ended_1956_1976": len(window),
        "us_streaks": len(usa),
        "us_ended": int(usa.fell.notna().sum()),
        "us_ended_1956_1976": int(window.usa.sum()),
        "us_ended_before_1956": int((usa.fell < 1956).sum()),
        "us_ended_after_1976": int((usa.fell > 1976).sum()),
        "us_unbroken_2016": int(usa.fell.isna().sum()),
        "unbroken_2016": int(d.fell.isna().sum()),
        "rome_1960_us_lost_to_germany": int((d.rome & d.usa).sum()),
        "rome_events": d[d.rome].row.tolist(),
        "ended_1956_1976_by_european_nation": int((window.by.map(europe) == "Europe").sum()),
        "us_ended_1956_1976_by_european_nation": int(
            (window[window.usa].by.map(europe) == "Europe").sum()
        ),
        "longest": {"event": d.row[d.n.idxmax()], "wins": int(d.n.max())},
        "check_7_plus": [len(longer), int(longer.fell.between(*BAND).sum())],
        "check_5_plus": [len(shorter), int(shorter.fell.between(*BAND).sum())],
        "golds_shared_between_nations": shared,
        "longest_run_without_golds_shared_between_nations": outright,
        "us_golds_shared_with_another_nation": sum(s["row"] in us_rows for s in shared),
        "rows": d[["row", "nation", "n", "start", "end", "label"]].to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, default=int), encoding="utf-8")

    order = d.row.tolist()
    y = alt.Y(
        "row:N",
        sort=order,
        axis=alt.Axis(title=None, labelColor=ss.INK, labelFontSize=12.5, labelLimit=330),
    )
    scale = alt.Scale(domain=[1887, 2037], nice=False, zero=False)
    years = [1896, 1912, 1928, 1936, 1948, 1956, 1976, 1984, 2000, 2016]
    x = alt.X(
        "start:Q",
        scale=scale,
        axis=alt.Axis(values=years, format="d", title=None, orient="top", grid=False),
    )
    tone = alt.condition("datum.usa", alt.value(ss.BLUE), alt.value(ss.SLATE))
    fade = alt.condition("datum.usa", alt.value(1), alt.value(0.5))
    d["left"], d["right"] = d.start - 1, d.end + 1  # so the first and last dots sit inside the bar
    cols = ["row", "usa", "left", "right", "start", "end", "stop", "n", "label", "rome", "nation"]
    base = alt.Chart(d[cols]).encode(y=y)
    band = (
        alt.Chart(pd.DataFrame({"start": [BAND[0]], "stop": [BAND[1]]}))
        .mark_rect(color=ss.MIST, opacity=0.6)
        .encode(x=x, x2="stop")
    )
    bars = base.mark_bar(height=13, cornerRadius=2).encode(
        x=alt.X("left:Q", scale=scale), x2="right", color=tone, opacity=fade
    )
    tail = base.mark_rule(strokeWidth=2).encode(
        x=alt.X("right:Q", scale=scale), x2="stop", color=tone, opacity=fade
    )
    wins = d[["row", "wins"]].explode("wins").astype({"wins": int})
    dots = (
        alt.Chart(wins)
        .mark_circle(color=ss.WHITE, size=16)
        .encode(y=y, x=alt.X("wins:Q", scale=scale))
    )
    counts = base.mark_text(align="right", dx=-7, fontSize=12, fontWeight="bold").encode(
        x=alt.X("left:Q", scale=scale), text="n:Q", color=tone
    )
    ends = [
        base.transform_filter("datum.rome" if rome else "!datum.rome")
        .mark_text(align="left", dx=7, fontSize=12, fontWeight="bold" if rome else "normal")
        .encode(x=alt.X("stop:Q", scale=scale), text="label:N", color=alt.value(c))
        for rome, c in [(True, ss.INK), (False, ss.SLATE)]
    ]

    def say(year, row, lines, **style):
        style = {"align": "left", "baseline": "top", "lineHeight": 18, "fontSize": 13} | style
        return (
            alt.Chart(pd.DataFrame({"start": [year], "row": [order[row]]}))
            .mark_text(text=lines, **style)
            .encode(x=x, y=y)
        )

    rome_row = d.index[d.rome][0]
    notes = [
        say(1992, rome_row - 1, ["Rome 1960"], fontSize=17, fontWeight="bold", color=ss.INK),
        say(
            1992,
            rome_row,
            [
                "Germany, entered as one team,",
                f"ended {['', '', '', 'three', 'four'][f['rome_1960_us_lost_to_germany']]} American streaks",
                "at a single Games",
            ],
            color=ss.SLATE,
            dy=2,
        ),
        say(1889, 24, ["1956 to 1976"], fontSize=17, fontWeight="bold", color=ss.INK),
        say(
            1889,
            25,
            [
                f"{len(window)} of the {len(broken)} long streaks that ended",
                f"did so in the shaded years. {f['us_ended_1956_1976']} were",
                "American, and a European nation",
                f"ended {f['us_ended_1956_1976_by_european_nation']} of those {f['us_ended_1956_1976']}.",
            ],
            color=ss.SLATE,
            dy=2,
        ),
    ]
    chart = alt.layer(band, tail, bars, dots, counts, *ends, *notes).properties(
        width=960, height=len(d) * 23
    )
    chart = ss.finish(
        chart,
        title=[
            f"In 20 years, {f['us_ended_1956_1976']} long American winning streaks ended;",
            "Germany broke four of them at Rome 1960",
        ],
        subtitle=[
            f"Every run of {MIN_WINS} or more straight Olympic golds by one nation in one event, 1896-2016. "
            "Blue: United States. Grey: other nations, named in brackets.",
            "White dots are golds, and the number counts them. "
            "Beside each bar: who won when the streak ended, and the year. Sorted by that year.",
        ],
        note=[
            "Soviet Union, 1992 Unified Team and Russia are counted as one nation. Germany in 1960 was a joint East and West team.",
            "A gold shared with another nation counts as a win and keeps a streak alive: "
            "women's floor 1956, 1968 and 1980, and pairs skating 2002. No American streak has one.",
            "Only Games that held the event count, so cancelled Games do not break a streak. "
            "1906 is excluded.",
            "Stops at 2016 because event names change in the data from 2018. An event renamed before then starts a new streak.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
