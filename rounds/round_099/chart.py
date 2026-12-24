"""Five-time Olympians dropped through a Galton board: pure chance against real careers."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
STEP = 92  # horizontal distance between pegs, and bin width
ROW = 58  # vertical distance between peg rows
TOP = 70  # y of the first peg
FLOOR = 700  # y of the bin floor
BALL = 9.4  # ball spacing
PER_ROW = 8  # balls side by side in a bin
WIDTH, HEIGHT = 1300, 836
CENTRES = {"chance": 290, "real": 1010}
MAX_WIDTH = 34  # path thickness for all athletes
ORDINALS = ["First", "Second", "Third", "Fourth", "Fifth"]


def careers():
    """One row per athlete: medal (1/0) at each of exactly five Games, plus main sport."""
    df = pd.read_parquet("data/olympics.parquet")
    df = df[(df.year <= 2016) & (df.sport != "Art Competitions")]
    df = df.assign(won=df.medal.notna().astype(int), summer=(df.season == "Summer").astype(int))
    df["order"] = df.year.astype(int) * 2 + df.summer
    games = df.groupby(["id", "order"], as_index=False).won.max().sort_values(["id", "order"])
    games["n"] = games.groupby("id").cumcount() + 1
    total = games.groupby("id").n.max()
    five = games[games.id.isin(total[total == 5].index)]
    wide = five.pivot(index="id", columns="n", values="won").astype(int)
    entries = df[df.id.isin(wide.index)].drop_duplicates(["id", "order", "sport"])
    main = entries.groupby(["id", "sport"]).size().reset_index(name="k")
    main = main.sort_values(["id", "k", "sport"], ascending=[True, False, True])
    return wide, main.drop_duplicates("id").set_index("id").sport


def flows(wide, rates):
    """Athletes on every step of the lattice, for real careers and for independent chance."""
    out = []
    before = wide.cumsum(axis=1).shift(1, axis=1).fillna(0).astype(int)
    level = np.array([float(len(wide))])
    for n in range(1, 6):
        p, nxt = rates[n - 1], np.zeros(n + 1)
        for k in range(n):
            here = before[n] == k
            for won in (0, 1):
                chance = level[k] * (p if won else 1 - p)
                nxt[k + won] += chance
                real = int((here & (wide[n] == won)).sum())
                out += [("chance", n, k, won, chance), ("real", n, k, won, real)]
        level = nxt
    return pd.DataFrame(out, columns=["board", "n", "k", "won", "athletes"]), level


def whole(values):
    """Round to whole athletes that still add up (largest remainder)."""
    base = np.floor(values).astype(int)
    for i in np.argsort(base - values)[: int(round(values.sum())) - base.sum()]:
        base[i] += 1
    return base


def px(board, n, k):
    return CENTRES[board] + (k - n / 2) * STEP


wide, sport = careers()
total = len(wide)
rates = wide.mean().to_numpy()
paths, expected = flows(wide, rates)
medal_games = wide.sum(axis=1)
bins = {
    "chance": whole(expected),
    "real": medal_games.value_counts().reindex(range(6), fill_value=0).to_numpy(),
}
by_sport = pd.DataFrame({"sport": sport, "k": medal_games}).groupby("sport").k
by_sport = by_sport.agg(n="size", never=lambda s: int((s == 0).sum()))

# The same luck test, but with every athlete given the average medal rate of their own sport
own_rate = (medal_games / 5).groupby(sport).transform("mean")
sport_never, sport_all = float(((1 - own_rate) ** 5).sum()), float((own_rate**5).sum())

facts = {
    "athletes": total,
    "medal_rate_pct_by_games": [round(100 * r, 1) for r in rates],
    "real_bins": [int(v) for v in bins["real"]],
    "chance_bins": [int(v) for v in bins["chance"]],
    "chance_bins_unrounded": [round(float(v), 2) for v in expected],
    "never_pct_real": round(100 * bins["real"][0] / total, 1),
    "never_pct_chance": round(100 * expected[0] / total, 1),
    "luck_by_sport_never": round(sport_never, 1),
    "luck_by_sport_all_five": round(sport_all, 1),
    "never_by_sport": {
        s: {"never": int(by_sport.never[s]), "of": int(by_sport.n[s])}
        for s in by_sport[by_sport.n >= 25].sort_values("n", ascending=False).index
    },
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

# Geometry
paths["x"] = [px(b, n - 1, k) for b, n, k in zip(paths.board, paths.n, paths.k)]
paths["x2"] = [px(b, n, k + w) for b, n, k, w in zip(paths.board, paths.n, paths.k, paths.won)]
paths["y"] = TOP + (paths.n - 1) * ROW
paths["y2"] = paths.y + ROW
paths["w"] = paths.athletes / total * MAX_WIDTH
never = (paths.k == 0) & (paths.won == 0)
always = (paths.k == paths.n - 1) & (paths.won == 1)
paths["kind"] = np.where(never, "never", np.where(always, "always", "mixed"))
kind_colour = alt.Color(
    "kind:N",
    legend=None,
    scale=alt.Scale(domain=["never", "always", "mixed"], range=[ss.INK, ss.BLUE, ss.SLATE]),
)

pegs = pd.DataFrame(
    [(px(b, n, k), TOP + n * ROW) for b in CENTRES for n in range(5) for k in range(n + 1)],
    columns=["x", "y"],
)
balls, walls, counts, texts = [], [], [], []
for b in CENTRES:
    for k in range(6):
        cx = px(b, 5, k)
        kind = "never" if k == 0 else "always" if k == 5 else "mixed"
        for i in range(bins[b][k]):
            row, col = divmod(i, PER_ROW)
            across = min(PER_ROW, bins[b][k])
            x = cx + (col - (across - 1) / 2) * BALL
            balls.append((x, FLOOR - 6 - row * BALL, kind))
        height = -(-bins[b][k] // PER_ROW) * BALL
        counts.append((cx, FLOOR - height - 16, f"{bins[b][k]}", kind))
        name = "Never" if k == 0 else "All five" if k == 5 else str(k)
        texts.append((cx, FLOOR + 18, name, kind))
    walls += [(px(b, 5, k) - STEP / 2, TOP + 5 * ROW + 8, FLOOR) for k in range(7)]
balls = pd.DataFrame(balls, columns=["x", "y", "kind"])
counts = pd.DataFrame(counts, columns=["x", "y", "t", "kind"])
names = pd.DataFrame(texts, columns=["x", "y", "t", "kind"])
walls = pd.DataFrame(walls, columns=["x", "y", "y2"])
floors = pd.DataFrame(
    [(c - 3 * STEP, c + 3 * STEP, FLOOR) for c in CENTRES.values()], columns=["x", "x2", "y"]
)

X = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, WIDTH], nice=False))
Y = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[HEIGHT, 0], nice=False))


def write(rows, size, weight="normal", color=ss.SLATE, align="center"):
    data = pd.DataFrame(rows, columns=["x", "y", "t"])
    return (
        alt.Chart(data)
        .mark_text(fontSize=size, fontWeight=weight, color=color, align=align, baseline="middle")
        .encode(X, Y, text="t:N")
    )


lattice = alt.Chart(paths).mark_rule(color=ss.MIST, strokeWidth=1.5).encode(X, Y, x2="x2", y2="y2")
flow = [
    alt.Chart(paths[paths.kind == kind])
    .mark_rule(strokeCap="round", opacity=opacity)
    .encode(
        X,
        Y,
        x2="x2",
        y2="y2",
        color=kind_colour,
        strokeWidth=alt.StrokeWidth(
            "w:Q", legend=None, scale=alt.Scale(domain=[0, MAX_WIDTH], range=[0, MAX_WIDTH])
        ),
    )
    for kind, opacity in (("mixed", 0.3), ("never", 1), ("always", 1))
]
peg_marks = (
    alt.Chart(pegs).mark_circle(size=70, color=ss.WHITE, stroke=ss.INK, strokeWidth=1.5, opacity=1)
).encode(X, Y)
ball_marks = [
    alt.Chart(balls[balls.kind == kind])
    .mark_circle(size=58, opacity=opacity)
    .encode(X, Y, color=kind_colour)
    for kind, opacity in (("mixed", 0.4), ("never", 1), ("always", 1))
]
wall_marks = alt.Chart(walls).mark_rule(color=ss.SLATE, opacity=0.5).encode(X, Y, y2="y2")
floor_marks = alt.Chart(floors).mark_rule(color=ss.SLATE, strokeWidth=1.5).encode(X, Y, x2="x2")

ends = counts[counts.kind != "mixed"]
middle = counts[counts.kind == "mixed"]
count_marks = [
    alt.Chart(middle).mark_text(fontSize=15, color=ss.SLATE).encode(X, Y, text="t:N"),
    alt.Chart(ends)
    .mark_text(fontSize=28, fontWeight="bold", dy=-4)
    .encode(X, Y, text="t:N", color=kind_colour),
]
name_marks = [
    alt.Chart(names[names.kind == "mixed"]).mark_text(fontSize=13, color=ss.SLATE),
    alt.Chart(names[names.kind != "mixed"]).mark_text(fontSize=13, fontWeight="bold"),
]
name_marks = [
    name_marks[0].encode(X, Y, text="t:N"),
    name_marks[1].encode(X, Y, text="t:N", color=kind_colour),
]

mid = (CENTRES["chance"] + CENTRES["real"]) / 2
row_y = [TOP + (n + 0.5) * ROW for n in range(5)]
heads = write(
    [(CENTRES["chance"], 14, "If every medal were luck"), (CENTRES["real"], 14, "What happened")],
    19,
    "bold",
    ss.INK,
)
subheads = write(
    [
        (CENTRES["chance"], 38, "Same medal rates, but past results make no difference"),
        (CENTRES["real"], 38, f"The real careers of the same {total} athletes"),
    ],
    13,
)
row_heads = write([(mid, y - 9, f"{o} Games") for y, o in zip(row_y, ORDINALS)], 13, "bold", ss.INK)
row_rates = write([(mid, y + 9, f"{100 * r:.0f}% medalled") for y, r in zip(row_y, rates)], 12)
directions = write(
    [
        (c + s * 105, TOP + 22, t)
        for c in CENTRES.values()
        for s, t in ((-1, "No medal"), (1, "Medal"))
    ],
    12,
)
bin_title = write(
    [(c, FLOOR + 40, "Games with a medal, out of five") for c in CENTRES.values()], 12
)

sp = facts["never_by_sport"]


def of(s):
    return f"{sp[s]['never']} of {sp[s]['of']}"


note_heads = write(
    [(14, 777, "Sport explains part of the gap, not all of it")], 15, "bold", ss.INK, "left"
)
notes = write(
    [
        (
            14,
            801,
            f"Five-time Olympians who never won a medal: rowing {of('Rowing')}, "
            f"fencing {of('Fencing')}, track and field {of('Athletics')}, shooting {of('Shooting')}.",
        ),
        (
            14,
            823,
            "Give every athlete the average medal rate of their own sport, and luck would still leave "
            f"only {sport_never:.0f} with none and {sport_all:.0f} with a medal at all five.",
        ),
    ],
    14,
    align="left",
)

chart = alt.layer(
    lattice,
    *flow,
    peg_marks,
    wall_marks,
    floor_marks,
    *ball_marks,
    *count_marks,
    *name_marks,
    heads,
    subheads,
    row_heads,
    row_rates,
    directions,
    bin_title,
    note_heads,
    notes,
).properties(width=WIDTH, height=HEIGHT)

r, c = bins["real"], bins["chance"]
ss.enable()
chart = ss.finish(
    chart,
    title=[
        f"If medals were luck, {c[5]} of {total} five-time Olympians would have won",
        f"one at every Games. In fact {r[5]} did, and {r[0]} never won any",
    ],
    subtitle=[
        "Each ball is an athlete who went to exactly five Olympics, Summer or Winter, 1896-2016. "
        "At each Games it falls right for a medal, left for none.",
        "Thicker paths carry more athletes.",
    ],
    note=[
        "A medal in any event counts, team events included. The luck board gives every athlete "
        "the average medal rate of the group at each Games; its counts are expected values, rounded.",
        "Careers are counted to 2016 because many athletes have a new id in the data after that. "
        "Art Competitions are excluded; the 1906 Games are included.",
    ],
)
ss.save(chart, HERE)
