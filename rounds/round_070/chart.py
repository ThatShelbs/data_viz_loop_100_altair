"""Which weight class do Olympic boxers come back in? A from-to matrix with one dot per return."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
FIRST, LAST = 1952, 2016
CLASSES = [
    "Light-Flyweight",
    "Flyweight",
    "Bantamweight",
    "Featherweight",
    "Lightweight",
    "Light-Welterweight",
    "Welterweight",
    "Light-Middleweight",
    "Middleweight",
    "Light-Heavyweight",
    "Heavyweight",
    "Super-Heavyweight",
]
COLOR = {"up": ss.BLUE, "same": ss.SLATE, "down": ss.INK}


def load_returns():
    """One row per boxer and pair of consecutive appearances, plus the median weight per class."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    d = o[(o.sport == "Boxing") & (o.sex == "M") & o.year.between(FIRST, LAST)].drop_duplicates()
    d = d.assign(cls=d.event.str.replace("Boxing Men's ", "", regex=False))
    d = d.assign(rank=d.cls.map({c: i for i, c in enumerate(CLASSES)}), won=d.medal.notna())
    held = set(zip(d.year, d["rank"]))
    kg = d.groupby("rank").weight.median()
    d = d.sort_values(["id", "year"])
    for col in ("rank", "won", "year"):
        d["next_" + col] = d.groupby("id")[col].shift(-1)
    pairs = d[d.next_rank.notna()].astype({"next_rank": int, "next_won": bool, "next_year": int})
    # A boxer whose class had gone, or was split in 1984, had no free choice: leave him out.
    gone = [(y, r) not in held for y, r in zip(pairs.next_year, pairs["rank"])]
    split = (pairs["rank"] == 10) & (pairs.year < 1984) & (pairs.next_year >= 1984)
    keep = pairs[~(np.array(gone) | split)].copy()
    step = np.sign(keep.next_rank - keep["rank"])
    keep["move"] = step.map({-1: "down", 0: "same", 1: "up"})
    return keep, len(pairs) - len(keep), kg


def pack(returns):
    """Place the dots of each cell in a centred block, at most seven across."""
    rows = []
    for (a, b, move), g in returns.groupby(["rank", "next_rank", "move"]):
        n = len(g)
        across = min(7, int(np.ceil(np.sqrt(n))))
        down = int(np.ceil(n / across))
        for k in range(n):
            x = a + 0.5 + (k % across - (across - 1) / 2) * 0.128
            y = b + 0.5 + ((down - 1) / 2 - k // across) * 0.128
            rows.append((x, y, move))
    return pd.DataFrame(rows, columns=["x", "y", "move"])


def main():
    ss.enable()
    r, dropped, kg = load_returns()
    n = r.move.value_counts()
    moved = int(n["up"] + n["down"])
    won = r.groupby("move").next_won.agg(["mean", "sum", "size"])
    prior = r.groupby(["won", "move"]).next_won.agg(["mean", "size"])
    weights = r.won.value_counts(normalize=True)
    adjusted = {
        m: round(100 * sum(weights[w] * prior.loc[(w, m), "mean"] for w in (False, True)), 1)
        for m in ("up", "same")
    }
    a, b = won.loc["up"], won.loc["same"]
    half = 1.96 * np.sqrt(sum(v["mean"] * (1 - v["mean"]) / v["size"] for v in (a, b)))
    gap_ci = [round(100 * (a["mean"] - b["mean"] + k * half), 1) for k in (-1, 1)]
    young, old = r[r.age <= 20], r[r.age >= 25]
    facts = {
        "returns": len(r),
        "boxers": int(r.id.nunique()),
        "left_out": dropped,
        "up": int(n["up"]),
        "same": int(n["same"]),
        "down": int(n["down"]),
        "changed_class": moved,
        "up_pct_of_changes": round(100 * n["up"] / moved, 1),
        "up_per_down": round(n["up"] / n["down"], 1),
        "up_pct_of_returns": round(100 * n["up"] / len(r), 1),
        "up_two_or_more": int((r.next_rank - r["rank"] >= 2).sum()),
        "medal_pct_next": {m: round(100 * won.loc[m, "mean"], 1) for m in won.index},
        "medals_next": {m: int(won.loc[m, "sum"]) for m in won.index},
        "medal_pct_before": {m: round(100 * v, 1) for m, v in r.groupby("move").won.mean().items()},
        "medal_pct_next_same_past_record": adjusted,
        "medal_gap_up_minus_same_ci95": gap_ci,
        "young_n": len(young),
        "young_up_pct": round(100 * (young.move == "up").mean(), 1),
        "old_n": len(old),
        "old_up_pct": round(100 * (old.move == "up").mean(), 1),
        "median_kg": {CLASSES[i]: float(v) for i, v in kg.items()},
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    scale = alt.Scale(domain=[0, 12], nice=False, zero=True)
    x = alt.X("x:Q", scale=scale, axis=None)
    y = alt.Y("y:Q", scale=scale, axis=None)

    def text(rows, size=13, color=ss.SLATE, weight="normal", align="left", **kw):
        d = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"fontSize": size, "color": color, "fontWeight": weight, "align": align, **kw}
        return alt.Chart(d).mark_text(baseline="middle", **mark).encode(x=x, y=y, text="t:N")

    cells = pd.DataFrame(
        [(i, i + 1, j, j + 1, i == j) for i in range(12) for j in range(12)],
        columns=["x", "x2", "y", "y2", "diag"],
    )
    grid = cells[(cells.y - cells.x).between(0, 4)]
    base = (
        alt.Chart(grid)
        .mark_rect(stroke=ss.MIST, strokeWidth=1)
        .encode(
            x=x,
            x2="x2",
            y=y,
            y2="y2",
            color=alt.condition("datum.diag", alt.value(ss.MIST), alt.value(ss.WHITE)),
        )
    )
    under = cells[(cells.x > cells.y) & (cells.x - cells.y <= 1)]
    below = (
        alt.Chart(under)
        .mark_rect(stroke=ss.MIST, strokeWidth=1, color=ss.WHITE)
        .encode(x=x, x2="x2", y=y, y2="y2")
    )
    dots = (
        alt.Chart(pack(r))
        .mark_circle(size=50, opacity=1)
        .encode(x=x, y=y, color=alt.Color("move:N", scale=ss.fixed(COLOR), legend=None))
    )
    names = [c.replace("-", "-\n").split("\n") for c in CLASSES]
    left = [(-0.15, i + 0.6, c) for i, c in enumerate(CLASSES)]
    left_kg = [(-0.15, i + 0.36, f"{kg[i]:.0f} kg") for i in range(12)]
    top = [(i + 0.5, -0.2 - 0.23 * k, p) for i, ps in enumerate(names) for k, p in enumerate(ps)]
    f, now, was = facts, facts["medal_pct_next"], facts["medal_pct_before"]
    layers = [
        base,
        below,
        dots,
        text(left, 13, ss.INK, 600, "right"),
        text(left_kg, 12, align="right"),
        text(top, 11, ss.INK, 600, "center"),
        text([(-0.15, 12.25, "Class at his next Games")], 13, align="right"),
        text([(12, -0.8, "Class at his earlier Games")], 13, align="right"),
        text([(0.35, 11.35, f"{f['up']} moved up")], 26, ss.BLUE, "bold"),
        text([(0.35, 10.85, "Blue dots, above the shaded squares")], 14),
        text([(0.35, 10.15, "They won medals as often as those who stayed")], 15, ss.INK, "bold"),
        text(
            [
                (0.35, 9.8, f"Medal next time: {now['up']:.0f}% of those who moved up,"),
                (0.35, 9.5, f"{now['same']:.0f}% of those who stayed."),
                (0.35, 9.15, f"Medal the time before: {was['up']:.0f}% of those who moved up,"),
                (0.35, 8.85, f"{was['same']:.0f}% of those who stayed."),
            ],
            14,
        ),
        text([(7.0, 4.6, f"{f['same']} stayed")], 22, ss.SLATE, "bold"),
        text([(7.0, 4.2, "Shaded squares: same class both times")], 14),
        text([(7.0, 3.5, f"{f['down']} moved down")], 22, ss.INK, "bold"),
        text([(7.0, 3.1, "Black dots, below the shaded squares")], 14),
    ]
    chart = alt.layer(*layers).properties(width=960, height=960)
    chart = ss.finish(
        chart,
        title=[
            "When Olympic boxers come back in a new weight class,",
            f"{f['up_pct_of_changes']:.0f}% of the time it is a heavier one",
        ],
        subtitle=[
            f"Men's Olympic boxing, {FIRST}-{LAST}. One dot is one return: read across for the class a boxer fought in,",
            "and up for the class he fought in at his next Games. Classes run from lightest to heaviest.",
        ],
        note=[
            f"{f['returns']} returns by {f['boxers']} boxers; one who fought at three Games counts twice. "
            "Weights are the median recorded for each class.",
            "Stops at 2016 because many returning athletes have a new id in the data from 2018.",
            f"Left out: {dropped} returns where the boxer's old class was no longer held, or was split in 1984 (heavyweight).",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
