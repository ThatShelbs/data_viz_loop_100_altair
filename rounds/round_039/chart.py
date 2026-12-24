"""What happens next time: results of athletes who re-enter the same individual event."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
RESULTS = ["Gold", "Silver", "Bronze", "No medal"]
CELL, PITCH, WIDTH, HEIGHT = 22, 25, 1180, 540
LEFTS = [0, 292, 584, 930]  # the no-medal grid stands apart


def load():
    """Each entry in an individual event, with the athlete's result the next time they entered it."""
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[o.year.between(1948, 2016) & (o.sport != "Art Competitions")]
    winners = o[o.medal.notna()].groupby(["event", "year", "medal", "noc"]).id.nunique()
    per_nation = winners.groupby("event").median()
    o = o[o.event.isin(per_nation.index[per_nation == 1])]
    o = o.assign(result=pd.Categorical(o.medal.fillna("No medal"), RESULTS, ordered=True))
    o = o.sort_values(["year", "result"]).drop_duplicates(["id", "event", "year"])
    return o.assign(next=o.groupby(["id", "event"], observed=True).result.shift(-1))


def squares_of_100(row):
    """Medal squares equal the printed chance; largest remainder splits them by colour."""
    medals = row[RESULTS[:3]].to_numpy(dtype=float)
    total = round(100 * medals.sum() / row.sum())
    v = total * medals / medals.sum()
    n = np.floor(v).astype(int)
    n[np.argsort(n - v, kind="stable")[: total - n.sum()]] += 1
    return dict(zip(RESULTS, [*n.tolist(), 100 - total]))


def main():
    ss.enable()
    o = load()
    pairs = o[o.next.notna()].astype({"result": str, "next": str})
    counts = pd.crosstab(pairs.result, pairs.next).loc[RESULTS, RESULTS]
    share = counts.div(counts.sum(axis=1), axis=0)
    again = 1 - share["No medal"]
    grid = {r: squares_of_100(counts.loc[r]) for r in RESULTS}
    had = pairs.result != "No medal"
    won = pairs.next != "No medal"
    # Same comparison inside each event, weighted by where the medallists compete
    ev = (
        pairs.assign(won=won, had=had)
        .pivot_table(index="event", columns="had", values="won", aggfunc=["mean", "size"])
        .dropna()
    )
    weight = ev["size"][True]
    adjusted = (ev["mean"][False] * weight).sum() / weight.sum()
    same = (ev["mean"][True] * weight).sum() / weight.sum()
    last = o[o.year <= 2012]
    back = last.next.notna().groupby(last.result, observed=True).mean()
    facts = {
        "pairs": len(pairs),
        "athletes": int(pairs.id.nunique()),
        "events": int(pairs.event.nunique()),
        "counts": counts.to_dict("index"),
        "n": counts.sum(axis=1).to_dict(),
        "next_result_pct": (share * 100).round(1).to_dict("index"),
        "medal_again_pct": (again * 100).round(1).to_dict(),
        "squares": grid,
        "medallists_n": int(had.sum()),
        "medallists_medal_pct": round(100 * won[had].mean()),
        "others_n": int((~had).sum()),
        "others_medal_pct": round(100 * won[~had].mean()),
        "share_of_medals_won_by_others_pct": round(100 * (won & ~had).sum() / won.sum()),
        "bronze_vs_no_medal_ratio": round(again["Bronze"] / again["No medal"], 1),
        "same_event_medallists_pct": round(100 * same),
        "same_event_others_pct": round(100 * adjusted),
        "entered_again_pct": (back * 100).round(1).to_dict(),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    sy = alt.Scale(domain=[0, HEIGHT], nice=False, reverse=True)
    ex = alt.X("x:Q", scale=sx, axis=None)
    ey = alt.Y("y:Q", scale=sy, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        style = {"align": "left", "baseline": "alphabetic"} | mark
        return alt.Chart(df).mark_text(**style).encode(ex, ey, text="t:N")

    top, cells, layers = 112, [], []
    names = ["Won gold", "Won silver", "Won bronze", "Won no medal"]
    for left, r, name in zip(LEFTS, RESULTS, names):
        order = np.repeat(RESULTS, list(grid[r].values()))
        for i, nxt in enumerate(order):  # fill from the bottom row upwards
            x, y = left + (i % 10) * PITCH, top + (9 - i // 10) * PITCH
            cells.append(dict(x=x, x2=x + CELL, y=y, y2=y + CELL, next=nxt))
        layers += [
            text([(left, 18, name)], fontSize=17, fontWeight="bold"),
            text(
                [(left, 38, f"{int(counts.loc[r].sum()):,} returns")], fontSize=13, color=ss.SLATE
            ),
            text(
                [(left, 88, f"{100 * again[r]:.0f}%")],
                fontSize=40,
                fontWeight="bold",
                color=ss.INK if r == "No medal" else ss.BLUE,
            ),
            text(
                [(left + 92 if again[r] > 0.095 else left + 68, 88, "won a medal next time")],
                fontSize=13,
                color=ss.SLATE,
            ),
        ]
        for j, k in enumerate(RESULTS[:3]):
            y = top + 10 * PITCH + 24 + j * 22
            layers.append(text([(left + 22, y, f"{k} {100 * share.loc[r, k]:.0f}%")], fontSize=14))
            cells.append(dict(x=left, x2=left + 14, y=y - 12, y2=y + 2, next=k))
        y = top + 10 * PITCH + 24 + 66
        layers.append(
            text(
                [(left + 22, y, f"No medal {100 * share.loc[r, 'No medal']:.0f}%")],
                fontSize=14,
                color=ss.SLATE,
            )
        )
        cells.append(dict(x=left, x2=left + 14, y=y - 12, y2=y + 2, next="No medal"))
    colour = ss.fixed(ss.MEDAL | {"No medal": ss.MIST})
    squares = (
        alt.Chart(pd.DataFrame(cells))
        .mark_rect()
        .encode(ex, ey, x2="x2", y2="y2", color=alt.Color("next:N", scale=colour, legend=None))
    )
    split = (
        alt.Chart(pd.DataFrame({"x": [881], "y": [4], "y2": [450]}))
        .mark_rule(color=ss.SLATE, strokeDash=[3, 4])
        .encode(ex, ey, y2="y2")
    )
    f = facts
    notes = [
        text(
            [
                (
                    0,
                    492,
                    f"Even bronze medallists go on to a medal {f['bronze_vs_no_medal_ratio']} times as often as those who had missed the podium",
                )
            ],
            fontSize=15,
            fontWeight="bold",
        ),
        text(
            [
                (
                    0,
                    514,
                    f"Compared inside the same events, the gap holds: {f['same_event_medallists_pct']:.0f}% of "
                    f"returning medallists won another, against {f['same_event_others_pct']:.0f}% of the rest.",
                ),
                (
                    0,
                    534,
                    f"Yet the rest are so many that they still won {f['share_of_medals_won_by_others_pct']:.0f}% "
                    "of all the medals that returning athletes took.",
                ),
            ],
            fontSize=14,
            color=ss.SLATE,
        ),
    ]
    chart = alt.layer(squares, split, *layers, *notes).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=[
            f"Olympic medallists who come back win another medal {f['medallists_medal_pct']:.0f}% of the time;",
            f"for everyone else who returns, it is {f['others_medal_pct']:.0f}%",
        ],
        subtitle=[
            "What athletes won the next time they entered the same individual event, by what they won the time before. "
            "Olympic Games, 1948-2016.",
            "Each grid shows 100 returning athletes; one square is one in every hundred.",
        ],
        note=[
            f"{f['pairs']:,} returns by {f['athletes']:,} athletes in {f['events']} individual events, Summer and Winter. "
            "Pairs, relays, team events and Art Competitions are excluded.",
            "An athlete counts once for each event and each return. Events must keep the same name in the data. "
            "The next entry is usually, not always, four years later.",
            "Only athletes who came back are counted, and medallists come back more often. "
            "Percentages are rounded, so a medal colour can be one square off its label.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
