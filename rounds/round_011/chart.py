"""Medals of the former Soviet states and of Germany, before and after split and merger."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
BEFORE, AFTER = 1988, 2016
RUSSIA = ["AIN", "RUS", "ROC"]
OTHERS = "UKR BLR KAZ UZB AZE GEO ARM MDA LTU EST LAT KGZ TJK TKM".split()
SOVIET = ["URS", "EUN", *RUSSIA, *OTHERS]
GERMAN = ["FRG", "GER", "GDR"]
BOYCOTTS = [1980, 1984]
YEARS = list(range(1968, 2025, 4))
GONE, MAIN, REST, NEUTRAL = "gone", "main", "rest", "neutral"
FILL = {GONE: ss.INK, MAIN: ss.BLUE, REST: ss.SKY}
OUTLINE = dict(color=ss.WHITE, stroke=ss.SLATE, strokeWidth=1.5, opacity=1)
WIDTH, HEIGHT, TOP = 620, 500, 200
GRID = [0, 50, 100, 150]
STEP = WIDTH / (len(YEARS) - 0.14 + 2 * 0.1)


def kind(noc: str) -> str:
    if noc == "AIN":
        return NEUTRAL
    return GONE if noc in ("URS", "EUN", "GDR") else REST if noc in OTHERS else MAIN


def stack(medals: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    """One tile per country and Games, stacked in the order of `codes`."""
    d = medals[medals.noc.isin(codes)].copy()
    d["order"] = d.noc.map(codes.index)
    d = d.sort_values(["year", "order"])
    d["top"] = d.groupby("year").total.cumsum()
    d["base"] = d.top - d.total
    d["kind"] = d.noc.map(kind)
    d["strength"] = d.year.isin([BEFORE, AFTER]).map({True: 1.0, False: 0.3})
    return d


def panel(d: pd.DataFrame, title: str, subtitle: str, key: list, notes: list, first: bool):
    x = alt.X(
        "year:O",
        scale=alt.Scale(domain=YEARS, paddingInner=0.14, paddingOuter=0.1),
        axis=alt.Axis(title=None, labelAngle=0, labelFontSize=13, labelColor=ss.SLATE),
    )
    scale = alt.Scale(domain=[0, TOP], nice=False)
    axis = alt.Axis(
        values=GRID,
        title="Medals won" if first else None,
        labelFontSize=13,
        titleFontSize=13,
    )
    y = alt.Y("top:Q", scale=scale, axis=axis)
    layers = [
        # White underlay: keeps the gridlines from showing through the faded columns.
        alt.Chart(d)
        .mark_bar(color=ss.WHITE)
        .encode(x=x, y=alt.Y("base:Q", scale=scale, axis=axis), y2="top"),
        alt.Chart(d[d.kind != NEUTRAL])
        .mark_bar(stroke=ss.WHITE, strokeWidth=1.2)
        .encode(
            x=x,
            y=alt.Y("base:Q", scale=scale, axis=axis),
            y2="top",
            color=alt.Color("kind:N", scale=ss.fixed(FILL), legend=None),
            opacity=alt.Opacity("strength:Q", scale=None),
        ),
    ]
    neutral = d[d.kind == NEUTRAL]
    if len(neutral):
        layers.append(
            alt.Chart(neutral)
            .mark_bar(**OUTLINE)
            .encode(x=x, y=alt.Y("base:Q", scale=scale, axis=axis), y2="top")
        )
    sums = d.groupby("year", as_index=False).total.sum().rename(columns={"total": "top"})
    is_key = sums.year.isin([BEFORE, AFTER])
    for part, size, weight, color, digits in (
        (sums[is_key], 24, "bold", ss.INK, 17),
        (sums[~is_key], 13, "normal", ss.SLATE, 10),
    ):
        look = dict(dy=-6, baseline="bottom", fontSize=size, fontWeight=weight)
        number = alt.Chart(part).encode(x=x, y=y, text="top:Q")
        # Where a gridline runs through the digits, clear it with one gap; leave the others whole.
        above = {g: (g - part.top) * HEIGHT / TOP for g in GRID}
        cuts = [part[(px > 4) & (px < 6 + digits + 2)].assign(top=g) for g, px in above.items()]
        layers.append(
            alt.Chart(pd.concat(cuts))
            .mark_tick(orient="horizontal", color=ss.WHITE, size=STEP + 6, thickness=4, opacity=1)
            .encode(x=x, y=y)
        )
        layers.append(number.mark_text(color=color, **look))
    layers.append(
        alt.Chart(pd.DataFrame({"top": [3], "text": ["boycotts"]}))
        .mark_text(baseline="bottom", fontSize=12, color=ss.SLATE)
        .encode(x=alt.value(4.03 * STEP), y=y, text="text")
    )
    for color, text, at, down in key:
        swatch = OUTLINE if color is None else dict(color=color, opacity=1)
        spot = alt.Chart(pd.DataFrame({"text": [text]}))
        layers.append(
            spot.mark_square(size=170, **swatch).encode(x=alt.value(at + 8), y=alt.value(down))
        )
        layers.append(
            spot.mark_text(align="left", baseline="middle", fontSize=14, color=ss.INK).encode(
                x=alt.value(at + 22), y=alt.value(down), text="text"
            )
        )
    for left, down, lines, color, weight in notes:
        layers.append(
            alt.Chart(pd.DataFrame({"a": [0]}))
            .mark_text(
                text=lines,
                align="left",
                baseline="top",
                fontSize=14,
                lineHeight=19,
                color=color,
                fontWeight=weight,
            )
            .encode(x=alt.value(left), y=alt.value(down))
        )
    head = alt.TitleParams(
        text=title, subtitle=subtitle, fontSize=19, subtitleFontSize=14, offset=16, frame="group"
    )
    return alt.layer(*layers).properties(width=WIDTH, height=HEIGHT, title=head)


def main() -> None:
    ss.enable()
    table = pd.read_parquet("data/medal_table.parquet")
    table = table[(table.season == "Summer") & table.year.isin(YEARS)]
    pool = table.groupby("year").total.sum()
    medals = table[~table.year.isin(BOYCOTTS)]
    sov, ger = stack(medals, SOVIET), stack(medals, GERMAN)

    entries = pd.read_parquet("data/olympics.parquet", columns=["year", "season", "noc", "event"])
    entries = entries[(entries.season == "Summer") & entries.year.isin([BEFORE, AFTER])]
    entries = entries.dropna(subset=["noc"]).drop_duplicates()

    facts = {"all_medals": {str(k): int(v) for k, v in pool.items()}}
    for name, d, codes in (("soviet", sov, SOVIET), ("german", ger, GERMAN)):
        total = d.groupby("year").total.sum()
        tries = entries[entries.noc.isin(codes)].groupby("year").size()
        rate = 100 * total[[BEFORE, AFTER]] / tries
        facts[name] = {
            "medals": {str(k): int(v) for k, v in total.items()},
            "share_pct": {str(k): round(100 * v / pool[k], 1) for k, v in total.items()},
            "event_entries": {str(k): int(v) for k, v in tries.items()},
            "medals_per_100_entries": {str(k): round(v, 1) for k, v in rate.items()},
            "medals_per_100_entries_change_pct": round(100 * (rate[AFTER] / rate[BEFORE] - 1), 1),
            "medal_change_pct": round(100 * (total[AFTER] / total[BEFORE] - 1), 1),
            "entry_change_pct": round(100 * (tries[AFTER] / tries[BEFORE] - 1), 1),
            "entry_ratio": round(tries[AFTER] / tries[BEFORE], 2),
            "by_noc_before": d[d.year == BEFORE].set_index("noc").total.astype(int).to_dict(),
            "by_noc_after": d[d.year == AFTER].set_index("noc").total.astype(int).to_dict(),
        }
    s, g = facts["soviet"], facts["german"]
    others = {k: v for k, v in s["by_noc_after"].items() if k != "RUS"}
    facts["other_states_with_medals_after"] = len(others)
    facts["other_states_medals_after"] = sum(others.values())
    facts["neutral_medals_2024"] = int(sov[sov.kind == NEUTRAL].total.sum())
    facts["successor_states"] = len(OTHERS) + 1
    b, a = str(BEFORE), str(AFTER)
    loss = round(-g["medal_change_pct"])

    def account(f: dict) -> list[str]:
        """The same sentence for both groups: entries, then medals per 100 entries."""
        entry, rate, per = (
            f["entry_change_pct"],
            f["medals_per_100_entries_change_pct"],
            "medals_per_100_entries",
        )
        verb = {True: "rose", False: "fell"}
        return [
            f"Country entries in events {verb[entry > 0]} {abs(entry):.0f}%, from {f['event_entries'][b]} in",
            f"{b} to {f['event_entries'][a]} in {a}. Medals per 100 entries",
            f"{verb[rate > 0]} {abs(rate):.0f}%, from {f[per][b]} to {f[per][a]}.",
        ]

    left = panel(
        sov,
        "One country became 15",
        "Soviet Union, then its 15 successor states added together",
        [
            (ss.INK, "Soviet Union (1992: Unified Team)", 0, 8),
            (ss.BLUE, "Russia", 262, 8),
            (ss.SKY, "The other 14 states, one tile each", 344, 8),
            (None, "Neutral athletes, 2024 only", 344, 31),
        ],
        [
            (0, 46, ["More chances, fewer medals from each"], ss.INK, "bold"),
            (
                0,
                66,
                account(s),
                ss.SLATE,
                "normal",
            ),
        ],
        True,
    )
    right = panel(
        ger,
        "Two countries became one",
        "East and West Germany added together, then united Germany",
        [(ss.INK, "East Germany", 0, 8), (ss.BLUE, "West Germany, then united Germany", 124, 8)],
        [
            (290, 46, ["Fewer chances, fewer medals from each"], ss.INK, "bold"),
            (
                290,
                66,
                account(g),
                ss.SLATE,
                "normal",
            ),
        ],
        False,
    )
    chart = ss.finish(
        alt.hconcat(left, right, spacing=46),
        title=(
            "The Soviet Union broke up and kept its medal haul; "
            f"Germany united and lost {loss}% of its"
        ),
        subtitle=(
            f"Medals won at each Summer Games, 1968-2024. Strong colour compares {b}, "
            f"the last Games before both changes, with {a}."
        ),
        note=[
            f"There were more medals to win in {a} ({pool[AFTER]}) than in {b} ({pool[BEFORE]}). "
            f"As a share of all medals, the Soviet group went from {s['share_pct'][b]}% to "
            f"{s['share_pct'][a]}%, Germany from {g['share_pct'][b]}% to {g['share_pct'][a]}%.",
            "1980 and 1984 are left out: West Germany missed the first, the Soviet Union and "
            "East Germany the second. In 1992 the Baltic states already competed separately.",
            "Russia competed as ROC in 2020. Russia and Belarus had no teams in 2024; the outlined tile "
            f"at the foot of that column is the {facts['neutral_medals_2024']} medals won by their "
            "Individual Neutral Athletes. "
            "An entry is one country in one event, whatever the number of athletes.",
        ],
    )
    ss.save(chart, HERE)
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
