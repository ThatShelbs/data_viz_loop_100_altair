"""Back-to-back stem-and-leaf plot: ages at every Olympic medal won at 50 or over, 1948-2016."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
W, H = 1120, 750
STEM_X, LEAF0, STEP = 560, 52, 30  # stem centre, first leaf offset, leaf spacing
ROW0, ROW_H = 112, 46  # first row centre, row height
TABLE_Y = 570
GROUPS = ["Riding", "Sailing", "All other sports"]
BANDS = ["Under 30", "30 to 39", "40 to 49", "50 and over"]

# Data: one row per athlete per event with a known age
o = pd.read_parquet("data/olympics.parquet")
o = o[(o.year <= 2016) & (o.sport != "Art Competitions")].drop_duplicates()
early = o[(o.year < 1948) & o.medal.notna()]
early_age_missing = int(early.age.isna().sum())
early = early[early.age >= 50]
early_n = early.sport.value_counts()
o = o[o.year >= 1948]
age_missing_pct = 100 * o.age.isna().mean()
medals_age_missing = int((o.medal.notna() & o.age.isna()).sum())
o = o[o.age.notna()].copy()
o["group"] = (
    o.sport.map({"Equestrianism": "Riding", "Sailing": "Sailing"})
    .astype(object)
    .fillna("All other sports")
)
o["band"] = pd.cut(o.age, [0, 29, 39, 49, 99], labels=BANDS).astype(str)
o["won"] = o.medal.notna()
rate = o.groupby(["group", "band"]).won.agg(["size", "sum"]).reset_index()
rate["pct"] = 100 * rate["sum"] / rate["size"]

m = o[o.won & (o.age >= 50)].copy()
m["age"] = m.age.astype(int)
m["side"] = np.where(m.group == "Riding", "left", "right")
m = m.sort_values(["side", "age", "group", "id", "event"])
m["row"] = (m.age - 50) // 2
m["k"] = m.groupby(["side", "row"]).cumcount()
m["x"] = STEM_X + np.where(m.side == "left", -1, 1) * (LEAF0 + STEP * m.k)
m["y"] = ROW0 + ROW_H * m.row
m["leaf"] = (m.age % 10).astype(str)

# 95% interval for the 50-and-over rates, resampling athletes rather than entries
rng = np.random.default_rng(57)
ci = {}
for g in GROUPS:
    a = o[(o.group == g) & (o.band == BANDS[3])].groupby("id").won.agg(["size", "sum"]).to_numpy()
    pick = rng.integers(0, len(a), (4000, len(a)))
    s = a[pick].sum(axis=1)
    ci[g] = [round(float(v), 1) for v in np.percentile(100 * s[:, 1] / s[:, 0], [2.5, 97.5])]

n = m.groupby("group").size().to_dict()
total, riders = len(m), n["Riding"]
old = o[o.age >= 50]
oldest = m.loc[m.age.idxmax()]
skelton = m[m.name.str.contains("Skelton") & (m.year == 2016)].iloc[0]
rider_max = int(m[m.group == "Riding"].age.max())
pct = {(r.group, r.band): r.pct for r in rate.itertuples()}

# "All other sports" at 50 and over is mostly shooting: its own fall, and the under-30 rate
# of the pooled sports reweighted to the sport mix of the 50-and-over entries
others = o[o.group == "All other sports"]
shoot = others[others.sport == "Shooting"].groupby("band").won.agg(["size", "sum"])
shoot_pct = 100 * shoot["sum"] / shoot["size"]
mix = others[others.band == BANDS[3]].sport.value_counts(normalize=True)
young = others[others.band == BANDS[0]].groupby("sport").won.mean()
young_same_mix = 100 * float((young.reindex(mix.index) * mix).sum())
first = early.loc[early.age.idxmax()]

facts = {
    "medals_50_plus": total,
    "medals_50_plus_riding": riders,
    "medals_50_plus_sailing": n["Sailing"],
    "medals_50_plus_other": n["All other sports"],
    "riding_share_of_medals_pct": round(100 * riders / total),
    "riding_share_of_entries_50_plus_pct": round(100 * (old.group == "Riding").mean()),
    "people_50_plus": int(m.id.nunique()),
    "riders_50_plus": int(m[m.group == "Riding"].id.nunique()),
    "medal_rate_pct": {g: {b: round(pct[g, b], 1) for b in BANDS} for g in GROUPS},
    "entries": {
        g: {
            r.band: int(r.size_)
            for r in rate.rename(columns={"size": "size_"}).itertuples()
            if r.group == g
        }
        for g in GROUPS
    },
    "medal_rate_50_plus_ci95": ci,
    "oldest_medallist": {"name": oldest["name"], "age": int(oldest.age), "year": int(oldest.year)},
    "oldest_riding_medal_age": rider_max,
    "oldest_riding_medallists": m[(m.group == "Riding") & (m.age == rider_max)].name.tolist(),
    "skelton_age_2016": int(skelton.age),
    "shooting_entries_50_plus": int(shoot.loc[BANDS[3], "size"]),
    "shooting_medals_50_plus": int(shoot.loc[BANDS[3], "sum"]),
    "shooting_medal_rate_pct": {b: round(float(shoot_pct[b]), 1) for b in BANDS},
    "other_under_30_rate_at_50_plus_sport_mix_pct": round(young_same_mix, 1),
    "before_1948_medals_50_plus": len(early),
    "before_1948_medals_50_plus_by_sport": {s: int(v) for s, v in early_n.items()},
    "before_1948_oldest_medallist": {
        "name": first["name"],
        "age": int(first.age),
        "year": int(first.year),
        "sport": first.sport,
    },
    "before_1948_medals_age_missing": early_age_missing,
    "all_1896_2016_medals_50_plus": total + len(early),
    "all_1896_2016_medals_50_plus_riding": riders + int(early_n["Equestrianism"]),
    "age_missing_pct": round(age_missing_pct, 1),
    "medals_age_missing": medals_age_missing,
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")

ss.enable()
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)


def text(rows, size=13, color=ss.SLATE, weight="normal", align="left"):
    df = pd.DataFrame(rows, columns=["x", "y", "t"])
    return (
        alt.Chart(df)
        .mark_text(fontSize=size, color=color, fontWeight=weight, align=align, baseline="middle")
        .encode(x=X, y=Y, text="t:N")
    )


def leaves(df, color, weight):
    return (
        alt.Chart(df[["x", "y", "leaf"]])
        .mark_text(fontSize=30, color=color, fontWeight=weight, baseline="middle")
        .encode(x=X, y=Y, text="leaf:N")
    )


def box(x, x2, y, y2, color):
    df = pd.DataFrame({"x": [x], "x2": [x2], "y": [y], "y2": [y2]})
    return alt.Chart(df).mark_rect(color=color).encode(x=X, x2="x2:Q", y=Y, y2="y2:Q")


n_rows = int(m.row.max()) + 1
ys = [ROW0 + ROW_H * i for i in range(n_rows)]
stem = [(STEM_X, y, str((50 + 2 * i) // 10)) for i, y in enumerate(ys)]
top, bottom = ys[0] - 25, ys[-1] + 25
y_of = lambda a: ROW0 + ROW_H * ((a - 50) // 2)  # noqa: E731

layers = [
    box(STEM_X - 28, STEM_X + 28, top, bottom, ss.MIST),
    text(stem, 30, ss.INK, "bold", "center"),
    leaves(m[m.group == "Riding"], ss.BLUE, "bold"),
    leaves(m[m.group == "Sailing"], ss.SLATE, "normal"),
    leaves(m[m.group == "All other sports"], ss.INK, "bold"),
    # side headings
    text([(STEM_X - 42, 22, "On horseback")], 20, ss.BLUE, "bold", "right"),
    text([(STEM_X - 42, 50, f"{riders} medals")], 15, ss.BLUE, "bold", "right"),
    text([(STEM_X + 42, 22, "Every other sport")], 20, ss.INK, "bold"),
    text([(STEM_X + 42, 50, f"{n['Sailing']} in sailing (grey)")], 15, ss.SLATE),
    text([(STEM_X + 192, 50, f"{n['All other sports']} in the rest (black)")], 15, ss.INK, "bold"),
    text([(STEM_X, 50, "Age")], 13, ss.SLATE, "normal", "center"),
    # how to read
    text([(880, ys[0] - 8, "How to read it")], 14, ss.INK, "bold"),
    text(
        [
            (880, ys[0] + 14, "The middle column is the first digit of"),
            (880, ys[0] + 32, "the age. Each digit beside it is one"),
            (880, ys[0] + 50, "medal: 5 and 4 mean won at age 54."),
            (880, ys[0] + 68, "Each row covers two years of age."),
        ]
    ),
    # annotations
    text(
        [(STEM_X - 80, y_of(58) - 9, "Nick Skelton, Great Britain")], 14, ss.BLUE, "bold", "right"
    ),
    text(
        [(STEM_X - 80, y_of(58) + 9, f"Jumping gold in 2016, at {int(skelton.age)}")],
        13,
        align="right",
    ),
    text([(STEM_X + 80, y_of(66) - 9, "Louis Noverraz, Switzerland")], 14, ss.SLATE, "bold"),
    text(
        [
            (
                STEM_X + 80,
                y_of(66) + 9,
                f"Sailing silver in {int(oldest.year)}, at {int(oldest.age)}: the oldest in 1948-2016",
            )
        ]
    ),
]

# Medal-rate table
cols = [440, 640, 840, 1040]
rows = [TABLE_Y + 78, TABLE_Y + 114, TABLE_Y + 150]
layers += [
    box(cols[3] - 66, cols[3] + 66, TABLE_Y + 24, rows[2] + 20, ss.CLOUD),
    text(
        [
            (
                0,
                TABLE_Y,
                "Riders and sailors keep winning after 50. Elsewhere the success rate falls sharply",
            )
        ],
        17,
        ss.INK,
        "bold",
    ),
    text([(0, TABLE_Y + 42, "Entries that won a medal, by age")], 13),
    text([(c, TABLE_Y + 42, b) for c, b in zip(cols, BANDS)], 13, ss.SLATE, "normal", "center"),
]
for g, y, color in zip(GROUPS, rows, [ss.BLUE, ss.SLATE, ss.INK]):
    layers.append(text([(0, y, g)], 16, color, "bold"))
    layers.append(
        text(
            [(c, y, f"{pct[g, b]:.0f}%") for c, b in zip(cols[:3], BANDS)],
            16,
            color,
            "normal",
            "center",
        )
    )
    layers.append(text([(cols[3], y, f"{pct[g, BANDS[3]]:.0f}%")], 22, color, "bold", "center"))
rules = pd.DataFrame({"x": 0, "x2": cols[3] + 66, "y": [TABLE_Y + 60, rows[0] + 18, rows[1] + 18]})
layers.append(alt.Chart(rules).mark_rule(color=ss.MIST).encode(x=X, x2="x2:Q", y=Y))

chart = ss.finish(
    alt.layer(*layers).properties(width=W, height=H),
    title=[
        f"Riders won {riders} of the {total} Olympic medals",
        "taken by athletes aged 50 and over, 1948-2016",
    ],
    subtitle="Age of the athlete at every medal won at 50 or over, Summer and Winter Games, 1948-2016. One digit is one medal.",
    note=[
        "Every member of a medal-winning team counts. Riding is all equestrian sport. An entry is one athlete in one event. "
        f"At 50 and over: {facts['entries']['Riding'][BANDS[3]]} riding entries, "
        f"{facts['entries']['Sailing'][BANDS[3]]} sailing, {facts['entries']['All other sports'][BANDS[3]]} other.",
        f"Of those {facts['entries']['All other sports'][BANDS[3]]} other entries, {facts['shooting_entries_50_plus']} are in shooting, "
        f"where {shoot_pct[BANDS[0]]:.1f}% of entries under 30 won a medal and {shoot_pct[BANDS[3]]:.1f}% at 50 and over. "
        f"So part of the {pct['All other sports', BANDS[0]]:.0f}% to {pct['All other sports', BANDS[3]]:.0f}% fall is a change in the mix of sports.",
        f"Starts in 1948, the first Games after the wartime gap. Earlier Games differ: of {len(early)} medals at 50 and over, "
        f"{early_n['Shooting']} came in shooting, {early_n['Archery']} in archery, {early_n['Sailing']} in sailing and only {early_n['Equestrianism']} in riding.",
        f"{medals_age_missing} medals with no recorded age and the Art Competitions are left out. "
        "Stops at 2016 because later records also list team coaches among the medallists.",
    ],
)
ss.save(chart, HERE)
