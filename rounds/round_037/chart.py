"""Forest plot: how often a beaten champion nation wins the title straight back, by streak length."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
MIN_RUN = 6
W, T0, T1, XMAX = 1120, 420, 1000, 80  # width, x of 0% and of 80%, axis maximum
WORDS = {1: "One title", 2: "Two in a row", 3: "Three in a row", 4: "Four in a row"}
WORDS |= {5: "Five in a row", 6: "Six or more in a row"}


def streaks(d: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Every unbroken run of wins by one nation in one event, with what happened after it."""
    rows, unbroken = [], 0
    for event, e in d.groupby("event"):
        held = [int(y) for y in sorted(e.year.unique())]
        entered = set(zip(e.year, e.nation, strict=True))
        won = e[e.medal.notna()]
        medals = {m: set(zip(x.year, x.nation, strict=True)) for m, x in won.groupby("medal")}
        gold = medals.get("Gold", set())
        for nation in {n for _, n in gold}:
            run = []
            for i, y in enumerate(held):
                if (y, nation) in gold:
                    run.append(y)
                    continue
                if run:
                    finish = next(
                        (m for m in ("Silver", "Bronze") if (y, nation) in medals.get(m, set())),
                        "None",
                    )
                    later = [z for z in held[i + 1 :] if (z, nation) in gold]
                    follow = held[i + 1] if i + 1 < len(held) else None
                    rows.append(
                        {
                            "event": event,
                            "nation": nation,
                            "wins": run,
                            "n": len(run),
                            "first": run[0],
                            "last": run[-1],
                            "beaten": y,
                            "entered": (y, nation) in entered,
                            "finish": finish,
                            "later": later,
                            "follow": follow,
                            "follow_entered": (follow, nation) in entered,
                            "back": follow is not None and follow in later,
                        }
                    )
                run = []
            unbroken += len(run) >= MIN_RUN
    return pd.DataFrame(rows), unbroken


def rate(frame: pd.DataFrame) -> dict:
    """Share won back, with a 95% Wilson interval, in percent."""
    k, n, z = int(frame.back.sum()), len(frame), 1.96
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"k": k, "n": n, "pct": 100 * p, "lo": 100 * (mid - half), "hi": 100 * (mid + half)}


def main() -> None:
    ss.enable()
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.year != 1906) & (d.year <= 2016) & (d.sport != "Art Competitions")]
    d = d.assign(nation=d.noc.replace({"EUN": "URS", "RUS": "URS"}))
    s, unbroken = streaks(d)
    use = s[s.entered & s.follow.notna()]
    absent = s[(s.n >= MIN_RUN) & ~s.entered]
    usa = use.nation == "USA"

    rows = [
        {"y": 1.6 + i, "label": WORDS[k], **rate(g)}
        for i, (k, g) in enumerate(use.groupby(use.n.clip(upper=MIN_RUN)))
    ]
    groups = {
        "USA, one title": usa & (use.n == 1),
        "USA, four or more in a row": usa & (use.n >= 4),
        "All others, one title": ~usa & (use.n == 1),
        "All others, four or more in a row": ~usa & (use.n >= 4),
    }
    ys = [9.6, 10.6, 11.9, 12.9]
    rows += [
        {"y": y, "label": k, **rate(use[m])} for y, (k, m) in zip(ys, groups.items(), strict=True)
    ]
    t = pd.DataFrame(rows)
    t["strong"] = [i == 5 or (i > 5 and "four" in r) for i, r in enumerate(t.label)]
    one, six = t.iloc[0], t.iloc[5]
    # Sensitivity: only nations that also entered the event at the next Games
    came = use[use.follow_entered]
    one_came, six_came = rate(came[came.n == 1]), rate(came[came.n >= MIN_RUN])
    bottom, row = 13.8, 44
    height = (bottom + 0.6) * row

    def px(v):
        return T0 + v / XMAX * (T1 - T0)

    x_scale = alt.Scale(domain=[0, W], nice=False)
    y_scale = alt.Scale(domain=[0, bottom + 0.6], reverse=True, nice=False)

    def pos(channel, field, scale):
        return channel(f"{field}:Q", scale=scale, axis=None)

    def rule(x, y, x2, y2, **style):
        f = pd.DataFrame({"x": x, "y": y, "x2": x2, "y2": y2})
        enc = {"x": pos(alt.X, "x", x_scale), "y": pos(alt.Y, "y", y_scale)}
        return alt.Chart(f).mark_rule(**style).encode(**enc, x2="x2:Q", y2="y2:Q")

    def text(items, color=ss.INK, size=15, weight="normal", align="left"):
        f = pd.DataFrame(items, columns=["x", "y", "s"])
        return (
            alt.Chart(f)
            .mark_text(align=align, color=color, fontSize=size, fontWeight=weight)
            .encode(x=pos(alt.X, "x", x_scale), y=pos(alt.Y, "y", y_scale), text="s:N")
        )

    ticks = [0, 20, 40, 60, 80]
    layers = [
        # Gridlines break in the gap between the blocks so none crosses the reference label
        rule([px(v) for v in ticks], 0.95, [px(v) for v in ticks], 7.1, color=ss.MIST),
        rule([px(v) for v in ticks], 9.1, [px(v) for v in ticks], bottom, color=ss.MIST),
        rule([px(one.pct)], 0.95, [px(one.pct)], bottom, color=ss.SLATE, strokeDash=[5, 4]),
        text([(px(v), bottom + 0.35, f"{v}%") for v in ticks], ss.SLATE, 13, align="center"),
        text([(0, 0.5, "Titles in a row before defeat")], size=16, weight="bold"),
        text([(0, 8.6, "Not just American strength")], size=16, weight="bold"),
        text([(370, 0.5, "Won back / beaten")], ss.SLATE, 13, align="right"),
        text([(px(0), 0.5, "Share that won the title back at the next Games")], ss.SLATE, 13),
        text([(1045, 0.5, "Share")], ss.SLATE, 13),
    ]
    for strong, g in t.groupby("strong"):
        c = ss.BLUE if strong else ss.SLATE
        w = "bold" if strong else "normal"
        layers += [
            rule(g.lo.map(px), g.y, g.hi.map(px), g.y, color=c, strokeWidth=5, opacity=0.4),
            alt.Chart(pd.DataFrame({"x": g.pct.map(px), "y": g.y}))
            .mark_point(color=c, size=260 if strong else 150, opacity=1)
            .encode(x=pos(alt.X, "x", x_scale), y=pos(alt.Y, "y", y_scale)),
            text([(0, r.y, r.label) for r in g.itertuples()], c if strong else ss.INK, weight=w),
            text(
                [(370, r.y, f"{r.k:,} / {r.n:,}") for r in g.itertuples()], ss.SLATE, align="right"
            ),
            text([(1045, r.y, f"{r.pct:.0f}%") for r in g.itertuples()], c, 18, "bold"),
        ]
    layers += [
        text(
            [
                (
                    px(one.pct) + 8,
                    7.55,
                    f"Dashed line: {one.pct:.0f}%, the rate after a single title",
                )
            ],
            ss.SLATE,
            13,
        ),
    ]
    chart = alt.layer(*layers).properties(width=W, height=height)
    chart = ss.finish(
        chart,
        title=[
            "Beaten Olympic dynasties bounce back: after six or more titles in a row,",
            f"{six.pct:.0f}% won it back at the next Games, against {one.pct:.0f}% after a single title",
        ],
        subtitle=[
            "When a nation holding an Olympic title was beaten, how often did it win that event back at the next Games?",
            "Every event, Summer and Winter, 1896-2016. Dots are the observed share, bars the 95% confidence interval.",
        ],
        note=[
            "In a row means each time the event was held. Next Games means the next time it was held. "
            "Shared titles count. Defeats with no later edition by 2016 are left out.",
            "Defeats where the nation did not enter are left out, including two long Soviet gymnastics "
            "streaks that ended in 1984. The Soviet Union, the 1992 Unified Team and Russia count as one.",
            f"A nation that did not enter the event next time counts as not winning back. Without those cases the shares are "
            f"{six_came['pct']:.0f}% after six or more and {one_came['pct']:.0f}% after one.",
            "Some streaks overlap in time and nation, so the intervals are a guide. Art Competitions and the "
            "1906 Games are left out. Stops at 2016 because event names change after it.",
        ],
    )
    ss.save(chart, HERE)
    assert len(absent) == 2

    def out(r):
        return {
            "won_back": int(r.k),
            "beaten": int(r.n),
            "pct": round(r.pct, 1),
            "ci95": [round(r.lo, 1), round(r.hi, 1)],
        }

    long = use[use.n >= MIN_RUN].sort_values(["back", "n", "event"], ascending=[False, False, True])
    facts = {
        "six_or_more": out(six),
        "one_title": out(one),
        "entered_next_six_or_more": out(pd.Series(six_came)),
        "entered_next_one_title": out(pd.Series(one_came)),
        "ratio_six_to_one": round(six.pct / one.pct, 1),
        "rows": {r.label: out(r) for r in t.itertuples()},
        "four_or_more": out(pd.Series(rate(use[use.n >= 4]))),
        "long_streaks_ended_by_absence": len(absent),
        "long_streaks_unbroken_in_2016": unbroken,
        "long_streaks": [
            {
                "event": r.event,
                "nation": r.nation,
                "titles": r.n,
                "beaten": r.beaten,
                "won_back_next": bool(r.back),
            }
            for r in long.itertuples()
        ],
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
