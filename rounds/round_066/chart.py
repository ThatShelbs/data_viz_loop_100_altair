"""Olympic footballers by birth year, coiled so that one turn is one four-year Olympic cycle."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST = 1973, 1992  # birth years: five full four-year cycles
R0, PITCH, PX = 34, 52, 0.46  # inner radius, growth per turn, pixels per player
HALF_W, HALF_H = 350, 400
CENTRE = {"M": 350, "F": 1070}
# Position in the cycle: 0 = age 23 at a Games, 1 = age 22, 2 = age 21, 3 = age 20
QUARTERS = ["23", "22", "21", "20"]


def players() -> pd.DataFrame:
    cols = ["id", "sex", "age", "year", "season", "sport"]
    d = pd.read_parquet("data/olympics.parquet", columns=cols)
    d = d[(d["sport"] == "Football") & (d["season"] == "Summer") & d["year"].between(1992, 2016)]
    d = d.sort_values(["id", "year"]).drop_duplicates("id")  # each player once
    return d.assign(born=(d["year"] - d["age"]).astype(int))


def baseline(theta):
    return R0 + PITCH * theta / (2 * np.pi)


def segment(sex: str, born: int, n: int) -> pd.DataFrame:
    """Outline of one quarter-turn segment, clockwise from 12 o'clock."""
    start = (born - FIRST) * np.pi / 2
    t = np.linspace(start + 0.012, start + np.pi / 2 - 0.012, 40)
    r = np.concatenate([baseline(t), baseline(t[::-1]) + n * PX])
    a = np.concatenate([t, t[::-1]])
    return pd.DataFrame(
        {
            "x": CENTRE[sex] + r * np.sin(a),
            "y": r * np.cos(a),
            "o": range(len(a)),
            "seg": f"{sex}{born}",
            "sex": sex,
            "strong": (born - FIRST) % 4 < 2,
        }
    )


ss.enable()
d = players()
count = (
    d[d["born"].between(FIRST, LAST)]
    .groupby(["sex", "born"])
    .size()
    .rename("n")
    .reset_index()
    .assign(q=lambda f: (f["born"] - FIRST) % 4)
)
total = count.groupby(["sex", "q"])["n"].sum().unstack()
men, women = total.loc["M"], total.loc["F"]
ratio = men[0] / men[3]
half = 1.96 * np.sqrt(1 / men[0] + 1 / men[3])
young = (
    d[(d["sex"] == "M") & (d["age"] <= 23) & d["born"].between(FIRST, LAST)]["born"]
    .sub(FIRST)
    .mod(4)
    .value_counts()
)
facts = {
    "men_first_picked_by_23_age_23_quarter": int(young[0]),
    "men_first_picked_by_23_age_20_quarter": int(young[3]),
    "men_by_quarter": {f"age_{QUARTERS[q]}": int(men[q]) for q in range(4)},
    "women_by_quarter": {f"age_{QUARTERS[q]}": int(women[q]) for q in range(4)},
    "men_best_over_worst": round(ratio, 2),
    "men_best_over_worst_ci95": [round(ratio * np.exp(-half), 2), round(ratio * np.exp(half), 2)],
    "women_same_quarters_ratio": round(women[0] / women[3], 2),
    "men_total": int(men.sum()),
    "women_total": int(women.sum()),
    "men_older_group_share_pct": round(100 * (men[0] + men[1]) / men.sum(), 1),
    "women_older_group_share_pct": round(100 * (women[0] + women[1]) / women.sum(), 1),
    "men_vs_women_chi2_p": float(f"{chi2_contingency(total.to_numpy())[1]:.2g}"),
    "cycles_where_23_beats_20": int(
        sum(
            count.query("sex=='M' and born==@b")["n"].iloc[0]
            > count.query("sex=='M' and born==@b+3")["n"].iloc[0]
            for b in range(1973, 1993, 4)
        )
    ),
    "players_by_birth_year": {
        s: {str(b): int(n) for b, n in zip(g["born"], g["n"])} for s, g in count.groupby("sex")
    },
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

X = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, 1420], nice=False))
Y = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-HALF_H, HALF_H], nice=False))

outline = pd.concat([segment(r.sex, r.born, r.n) for r in count.itertuples()])
bands = []
for sex, color in ss.SEX.items():
    for strong, opacity in ((True, 1.0), (False, 0.3)):
        part = outline[(outline["sex"] == sex) & (outline["strong"] == strong)]
        bands.append(
            alt.Chart(part)
            .mark_line(filled=True, fill=color, fillOpacity=opacity, strokeWidth=0)
            .encode(x=X, y=Y, order="o:Q", detail="seg:N")
        )

# Cross-hairs that cut each coil into its four quarters
cross = pd.DataFrame(
    [(cx - 330, 0, cx + 330, 0) for cx in CENTRE.values()]
    + [(cx, -380, cx, 380) for cx in CENTRE.values()],
    columns=["x", "y", "x2", "y2"],
)
rules = alt.Chart(cross).mark_rule(color=ss.MIST, strokeWidth=1.5).encode(X, Y, x2="x2", y2="y2")

mid = (count["born"] - FIRST + 0.5) * np.pi / 2
inside = count["n"] * PX >= 19
r_text = baseline(mid) + np.where(inside, count["n"] * PX / 2, count["n"] * PX + 12)
labels = count.assign(
    x=count["sex"].map(CENTRE) + r_text * np.sin(mid),
    y=r_text * np.cos(mid),
    # The outermost turn spells out the unit; the inner turns are too tight for it
    label=count["born"].astype(str)
    + ": "
    + count["n"].astype(str)
    + np.where(count["born"] > LAST - 4, " players", ""),
    # Text follows its band: every band is centred on a diagonal
    angle=np.where(count["q"] % 2 == 0, 45, 315),
    white=inside & (count["q"] < 2),
)


def text(frame, size, color, weight="normal", align="center", angle=0):
    return (
        alt.Chart(frame)
        .mark_text(
            fontSize=size,
            color=color,
            fontWeight=weight,
            align=align,
            baseline="middle",
            angle=angle,
        )
        .encode(x=X, y=Y, text="label:N")
    )


# The spiral itself: the zero line every band stands on
t = np.linspace(0, 10 * np.pi, 500)
coil = pd.concat(
    [
        pd.DataFrame(
            {"x": cx + baseline(t) * np.sin(t), "y": baseline(t) * np.cos(t), "o": t, "sex": s}
        )
        for s, cx in CENTRE.items()
    ]
)
spiral = (
    alt.Chart(coil)
    .mark_line(color=ss.SLATE, strokeWidth=1.5)
    .encode(x=X, y=Y, order="o:Q", detail="sex:N")
)

layers = [
    rules,
    *bands,
    spiral,
    *[
        text(part, 12, ss.WHITE if white else ss.INK, 600, angle=int(angle))
        for (white, angle), part in labels.groupby(["white", "angle"])
    ],
]

# Corner blocks: age at the Games, total, birth years
AGES = {
    0: "Age 19, then 23 at the next Games",
    1: "Age 18, then 22 at the next Games",
    2: "Age 21, then over the limit at 25",
    3: "Age 20, then over the limit at 24",
}
for sex, cx in CENTRE.items():
    for q in range(4):
        right, top = q < 2, q in (0, 3)
        x = cx + (HALF_W - 5 if right else 5 - HALF_W)
        years = ", ".join(str(b) for b in range(FIRST + q, LAST + 1, 4))
        age = AGES[q] if sex == "M" else f"Age {QUARTERS[q]} at one Games"
        y = 385 if top else -340
        align = "right" if right else "left"
        strong = {"M": ss.BLUE, "F": ss.PINE}[sex] if right else ss.SLATE
        rows = [(f"{total.loc[sex, q]} players", 20, strong, "bold", 0)]
        rows += [(age, 12, ss.INK, "normal", 22), (f"Born {years}", 12, ss.SLATE, "normal", 40)]
        for label, size, color, weight, dy in rows:
            f = pd.DataFrame({"x": [x], "y": [y - dy], "label": [label]})
            layers.append(text(f, size, color, weight, align))

panel = alt.layer(*layers).properties(width=1420, height=2 * HALF_H)
heads = pd.DataFrame(
    {
        "x": [5, 5, 725, 725],
        "y": [1, 0, 1, 0],
        "label": [
            "Men: limited to age 23, plus up to three older players from 1996",
            f"The best birth years give {ratio:.1f} times as many players as the worst",
            "Women: no such age limit",
            "The men's lucky years bring no advantage",
        ],
        "k": ["M", "s", "F", "s"],
    }
)
head = (
    alt.Chart(heads)
    .mark_text(align="left", fontSize=16, fontWeight=600)
    .encode(
        x=X,
        y=alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[-0.5, 1.5], nice=False)),
        text="label:N",
        color=alt.Color(
            "k:N", scale=ss.fixed({"M": ss.BLUE, "F": ss.PINE, "s": ss.SLATE}), legend=None
        ),
    )
    .properties(width=1420, height=48)
)
chart = ss.finish(
    alt.vconcat(head, panel, spacing=14),
    title=(
        "The right birth year doubles a man's chance of playing Olympic football: "
        f"{men[0]} players against {men[3]}"
    ),
    subtitle=[
        "Olympic footballers at the 1992-2016 Games, by birth year. Each coil starts at the centre with 1973 and runs clockwise to 1992.",
        "One full turn is four birth years, the gap between Games. The thicker the band, the more players: each label gives the birth year, then the number of players.",
    ],
    note=[
        "Each player counts once. Birth year is Games year minus age, so “1974” means roughly August 1973 to July 1974. Women's football began in 1996.",
        "“Chance” assumes similar numbers of boys were born in each year of the cycle. Stops at 2016: many returning players have a new id in the data after that.",
    ],
)
ss.save(chart, HERE)
