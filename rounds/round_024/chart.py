"""Rio 2016 medal table counted two ways: once per event, and once per athlete's medal."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MIN_MEDALS = 8
SQUAD_SPORTS = [
    "Basketball",
    "Football",
    "Handball",
    "Hockey",
    "Rugby Sevens",
    "Volleyball",
    "Water Polo",
]
W, ROW = 1230, 24
X_LAST, X_FIRST = 310, 1200  # x of the last and first rank


def ordinal(n):
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10 if n // 10 != 1 else 0, "th")


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    handed = o[(o.games == "2016 Summer") & o.medal.notna()]
    t = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    t = t[t.games == "2016 Summer"].set_index("noc")
    names = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype=str, keep_default_na=False)
    d = pd.DataFrame({"events": t.total, "handed": handed.groupby("noc").size()})
    # Serbia's place among every medal-winning nation, to check the shorter list does not flatter it.
    everyone = {c: int(d[c].rank(ascending=False, method="min")["SRB"]) for c in d}
    everyone["medal_winning_nations"] = len(d)
    d = d[d.events >= MIN_MEDALS].copy()
    d["name"] = names.set_index("noc")["name"].reindex(d.index)
    for col in ("events", "handed"):
        d[f"{col}_rank"] = d[col].rank(ascending=False, method="min").astype(int)
        d[f"{col}_tied"] = d[col].duplicated(keep=False)
    # Position in each column: by value; ties by the other count, then by name.
    for col, other in (("events", "handed"), ("handed", "events")):
        order = d.sort_values([col, other, "name"], ascending=[False, False, True]).index
        d.loc[order, f"{col}_row"] = range(1, len(d) + 1)
    d["move"] = d.events_rank - d.handed_rank
    return d, handed, t, everyone


def main():
    ss.enable()
    d, handed, t, everyone = load()
    squads = handed.sport.isin(SQUAD_SPORTS) & ~handed.event.str.contains("Beach")
    s, sq = handed[squads], handed[squads & (handed.noc == "SRB")]
    f = {
        "nations_shown": len(d),
        "serbia_rank_among_all_nations": everyone,
        "medals_by_event": int(t.total.sum()),
        "medals_handed": len(handed),
        "squad_medals": len(s.drop_duplicates(["event", "medal", "noc"])),
        "squad_medals_handed": len(s),
        "serbia_squads": len(sq.drop_duplicates(["event", "medal"])),
        "serbia_squad_medals_handed": len(sq),
        "serbia_squads_by_event": sq.groupby("event").size().to_dict(),
        "nations": d.set_index("name")[
            ["events", "handed", "events_rank", "handed_rank", "move"]
        ].to_dict("index"),
    }
    f["squad_share_by_event_pct"] = round(100 * f["squad_medals"] / f["medals_by_event"])
    f["squad_share_handed_pct"] = round(100 * f["squad_medals_handed"] / f["medals_handed"])
    f["one_athlete_only"] = sorted(d[d.events == d.handed].name)
    f["rank_correlation"] = round(d.events.corr(d.handed, method="spearman"), 2)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")

    d["kind"] = "same"
    d.loc[d.move > 0, "kind"] = "up"
    d.loc[d.move < 0, "kind"] = "down"
    d.loc["SRB", "kind"] = "key"
    style = {  # colour, line width, head size, line opacity
        "same": (ss.SLATE, 0, 0, 1),
        "down": (ss.SLATE, 3, 90, 0.6),
        "up": (ss.BLUE, 3, 90, 0.6),
        "key": (ss.BLUE, 9, 420, 1),
    }
    last = len(d)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[last + 0.8, -2.2], nice=False), axis=None)
    x = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)

    def at(rank):
        """Pixel position of a rank: 1st at the right, last at the left."""
        return X_LAST + (last - rank) * (X_FIRST - X_LAST) / (last - 1)

    def text(rows, **mark):
        opts = {"align": "left", "baseline": "middle", "fontSize": 13, "color": ss.SLATE} | mark
        data = pd.DataFrame(rows, columns=["x", "y", "t"])
        return alt.Chart(data).mark_text(**opts).encode(x=x, y=y, text="t:N")

    d["y"], d["x"], d["x2"] = d.events_row, at(d.events_rank), at(d.handed_rank)
    ticks = [1, 5, 10, 15, 20, 25, 30, 35]
    grid = pd.DataFrame({"x": [at(r) for r in ticks], "y": 0.3, "y2": last + 0.6})
    band = pd.DataFrame({"x": [0], "x2": [W], "y": [d.y["SRB"] - 0.5], "y2": [d.y["SRB"] + 0.5]})
    panels = pd.DataFrame(
        [
            (at(24.6) - 6, at(24.6) + 280, 2.4, 6.2),
            (at(10.2) - 6, W, d.y["CUB"] - 0.6, d.y["CUB"] + 3.2),
            (at(10.2) - 6, W, d.y["SRB"], d.y["SRB"] + 3.2),
            (0, W, d.y["SRB"] - 0.5, d.y["SRB"] + 0.5),
        ],
        columns=["x", "x2", "y", "y2"],
    )
    layers = [
        alt.Chart(grid).mark_rule(color=ss.MIST).encode(x=x, y=y, y2="y2"),
        # White panels keep the gridlines from running through the notes and the Serbia band.
        alt.Chart(panels).mark_rect(color=ss.WHITE).encode(x=x, x2="x2", y=y, y2="y2"),
        alt.Chart(band).mark_rect(color=ss.BLUE, opacity=0.1).encode(x=x, x2="x2", y=y, y2="y2"),
        text([(at(r), -0.3, ordinal(r)) for r in ticks], align="center"),
    ]
    for kind, (color, width, size, opacity) in style.items():
        g = d[d.kind == kind].copy()
        base = alt.Chart(g[["x", "x2", "y"]])
        if width:
            sign = 1 if kind in ("up", "key") else -1
            g["tip"] = g.x2 - sign * (7 if kind == "key" else 3)
            base = alt.Chart(g[["x", "x2", "y", "tip"]])
            layers.append(
                base.mark_rule(color=color, strokeWidth=width, opacity=opacity).encode(
                    x=x, x2="tip", y=y
                )
            )
            layers.append(
                base.mark_point(
                    shape="triangle-right" if sign > 0 else "triangle-left",
                    filled=True,
                    color=color,
                    size=size,
                    opacity=1,
                ).encode(
                    x=alt.X("tip:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None), y=y
                )
            )
        layers.append(
            base.mark_point(
                filled=True,
                fill=ss.WHITE,
                stroke=color,
                strokeWidth=2,
                size=130 if kind == "key" else 55,
                opacity=1,
            ).encode(x=x, y=y)
        )
        look = {"color": ss.BLUE if kind == "key" else ss.INK}
        look |= {"fontWeight": "bold", "fontSize": 15} if kind == "key" else {}
        layers += [
            text(list(zip([8] * len(g), g.y, g.name)), **look),
            text(list(zip([185] * len(g), g.y, g.events.astype(str))), **look | {"align": "right"}),
            text(list(zip([265] * len(g), g.y, g.handed.astype(str))), **look | {"align": "right"}),
        ]

    srb, cub, ken = d.loc["SRB"], d.loc["CUB"], d.loc["KEN"]
    head = {"fontSize": 17, "fontWeight": "bold", "color": ss.INK}
    body = {"fontSize": 14, "color": ss.SLATE, "lineBreak": "\n", "lineHeight": 20}
    bold = {"fontWeight": "bold", "color": ss.INK}

    def note(px, row, title, lines, **look):
        return [
            text([(px, row, title)], **head | look),
            text([(px, row + 1.05, "\n".join(lines))], **body),
        ]

    layers += [
        text([(8, -0.3, "Nation")], **bold),
        text([(185, -1.2, "Medals,")], **bold, align="right"),
        text([(185, -0.3, "by event")], **bold, align="right"),
        text([(265, -1.2, "Medals,")], **bold, align="right"),
        text([(265, -0.3, "handed out")], **bold, align="right"),
        text([(at(1), -1.4, "Higher in the medal table \u2192")], **bold, align="right"),
        *note(
            at(24.6),
            3,
            "Why the order changes",
            [
                f"Seven squad sports supplied {f['squad_share_by_event_pct']}% of medals",
                f"counted by event, but {f['squad_share_handed_pct']}% of the medals",
                "athletes took home",
            ],
        ),
        *note(
            at(10.2),
            d.y["CUB"],
            "One medal, one winner",
            [
                f"Each of Cuba's {cub.events} medals and Kenya's {ken.events}",
                "came in an event for individuals, not",
                "teams, so both slide down",
            ],
        ),
        *note(
            at(10.2),
            d.y["SRB"],
            f"Serbia: {srb.events} medals become {srb.handed}",
            [
                f"{f['serbia_squad_medals_handed']} of the {srb.handed} went to {f['serbia_squads']} squads: two",
                "in basketball, one in volleyball,",
                "one in water polo",
            ],
            color=ss.BLUE,
        ),
    ]
    chart = alt.layer(*layers).properties(width=W, height=ROW * (last + 3))
    chart = ss.finish(
        chart,
        title=(
            f"Count every medal handed to an athlete, and Serbia jumps from {ordinal(srb.events_rank)} "
            f"to {ordinal(srb.handed_rank)} in the Rio table"
        ),
        subtitle=[
            f"The {len(d)} nations with at least {MIN_MEDALS} medals at the 2016 Summer Games. "
            "Nations are ranked by total medals, not golds first as in most Olympic tables.",
            "Circle: rank when each event won counts as one medal. Arrowhead: rank when every "
            "athlete's medal counts. Blue moves up, grey moves down; a circle alone did not move.",
        ],
        note=[
            "Nations tied on medals share a rank; they are listed by medals handed out. "
            f"Ranks are among these {len(d)} nations; "
            f"Serbia's two ranks are the same among all {everyone['medal_winning_nations']} "
            "medal-winning nations.",
            "Squad sports: basketball, football, handball, field hockey, rugby sevens, indoor "
            "volleyball and water polo. An athlete with several medals counts once for each.",
            "The athlete records hold one Kazakhstan medal that the medal table does not.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
