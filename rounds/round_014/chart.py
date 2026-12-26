"""Ridgeline of women artistic gymnasts' ages at each Summer Games, 1952-2024."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

from src import slipstream as ss

ss.enable()
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STEP = 62  # pixels between baselines
PX_PER_SHARE = 310  # pixels of ridge height for a share of 1
TOP = 100  # room above the first baseline
WIDTH = 1040
X_MAX = 49
KEY = [1964, 1980, 2024]

df = pd.read_parquet(ROOT / "data" / "olympics.parquet")
df = df[(df.sport == "Gymnastics") & (df.sex == "F") & df.year.between(1952, 2024)]
# The sport also holds rhythmic gymnastics (from 1984) and trampoline (from 2000).
df = df[~df.event.str.startswith(("Rhythmic", "Trampolin"))]
df = df.drop_duplicates(["id", "games"])
missing = int(df.age.isna().sum())
df = df[df.age.notna()].assign(age=lambda d: d.age.astype(int))

by = df.groupby("year").age
stats = pd.DataFrame({"n": by.size(), "median": by.median()})
stats["share_15_or_under"] = by.apply(lambda a: (a <= 15).mean())
stats["share_20_or_over"] = by.apply(lambda a: (a >= 20).mean())
stats["median_16_plus"] = df[df.age >= 16].groupby("year").age.median()
years = list(stats.index)
base = {y: TOP + i * STEP for i, y in enumerate(years)}
height = base[years[-1]] + 34

yscale = alt.Scale(domain=[0, height], reverse=True, nice=False)


def x_at(field):
    axis = alt.Axis(
        values=list(range(0, 50, 5)),
        title="Age at the Games (years)",
        gridOpacity=alt.condition(
            "datum.value >= 10 && datum.value <= 30", alt.value(1), alt.value(0)
        ),
    )
    return alt.X(f"{field}:Q", scale=alt.Scale(domain=[0, X_MAX], nice=False), axis=axis)


def y_at(field):
    return alt.Y(f"{field}:Q", scale=yscale, axis=None)


def text(data, field, size, color, weight="normal", align="left"):
    mark = {"align": align, "fontSize": size, "color": color, "fontWeight": weight}
    return (
        alt.Chart(data)
        .mark_text(baseline="middle", **mark)
        .encode(x=x_at("px"), y=y_at("ty"), text=f"{field}:N")
    )


def label(string, px, ty, size, color, weight="normal", align="left"):
    return text(
        pd.DataFrame({"t": [string], "px": [px], "ty": [ty]}), "t", size, color, weight, align
    )


layers = []
for year in years:  # oldest first, so later Games overlap earlier ones
    ages = df.loc[df.year == year, "age"]
    lo, hi = ages.min() - 1, ages.max() + 1
    whole = np.arange(lo, hi + 1)
    share = ages.value_counts(normalize=True).reindex(whole, fill_value=0).to_numpy()
    fine = np.arange(lo, hi + 0.01, 0.25)
    ridge = pd.DataFrame({"age": fine, "share": PchipInterpolator(whole, share)(fine)})
    ridge["y"] = base[year] - ridge.share * PX_PER_SHARE
    ridge["y0"] = base[year]
    key = year in KEY
    enc = {"x": x_at("age"), "y": y_at("y")}
    split = 15.5 if (ages <= 15).any() else lo  # no dark area when nobody was that young
    fills = [(ridge[ridge.age >= split], ss.PINE, 0.55 if key else 0.25)]
    young = ridge[ridge.age <= split]
    if len(young) > 1:
        fills.append((young, ss.INK, 0.9 if key else 0.5))
    # White backing with a wide white edge, so each ridge stands clear of the one behind it.
    layers.append(alt.Chart(ridge).mark_area(color=ss.WHITE, opacity=1).encode(y2="y0:Q", **enc))
    layers.append(alt.Chart(ridge).mark_line(color=ss.WHITE, strokeWidth=7).encode(**enc))
    for data, color, opacity in fills:
        area = alt.Chart(data).mark_area(color=color, opacity=opacity)
        layers.append(area.encode(y2="y0:Q", **enc))
    outline = alt.Chart(ridge).mark_line(color=ss.PINE, strokeWidth=2 if key else 1.2)
    layers.append(outline.encode(**enc))

rows = stats.reset_index()
rows["y"] = rows.year.map(base)
rows["ty"] = rows.y - 9
rows["key"] = rows.year.isin(KEY)
rows["year_label"] = rows.year.astype(str)
rows["median_label"] = rows["median"].map(lambda v: f"{v:g}")
for flag, weight, color in [(True, "bold", ss.INK), (False, "normal", ss.SLATE)]:
    part = rows[rows.key == flag]
    layers.append(text(part.assign(px=0.4), "year_label", 16 if flag else 13, color, weight))
    layers.append(
        text(part.assign(px=7.2), "median_label", 18 if flag else 13, color, weight, "right")
    )

path = alt.Chart(rows).mark_line(color=ss.INK, strokeWidth=1.5, strokeDash=[3, 3])
layers.append(path.encode(x=x_at("median"), y=y_at("y"), order="year:Q"))
for flag, size in [(False, 60), (True, 190)]:
    dots = alt.Chart(rows[rows.key == flag]).mark_point(
        filled=True, color=ss.INK, stroke=ss.WHITE, strokeWidth=1.5, opacity=1, size=size
    )
    layers.append(dots.encode(x=x_at("median"), y=y_at("y")))


def pct(share):
    return f"{100 * share:.0f}%"


s = stats
adult80, adult24 = s.loc[1980, "median_16_plus"], s.loc[2024, "median_16_plus"]
blocks = [
    (1964, ss.PINE, f"1964: median {s.loc[1964, 'median']:g}")
    + ([f"{pct(s.loc[1964, 'share_20_or_over'])} were 20 or older"],),
    (1980, ss.INK, f"1980: median {s.loc[1980, 'median']:g}")
    + ([f"{pct(s.loc[1980, 'share_15_or_under'])} were 15 or younger (black area)"],),
    (2000, ss.INK, "Losing the youngest is only part of it")
    + (
        [
            "Leave out everyone under 16 and the median",
            f"still rises, from {adult80:g} in 1980 to {adult24:g} in 2024.",
        ],
    ),
    (2024, ss.PINE, f"2024: median {s.loc[2024, 'median']:g}")
    + ([f"{pct(s.loc[2024, 'share_20_or_over'])} were 20 or older"],),
]
for year, color, head, body in blocks:
    top = base[year] - 28
    layers.append(label(head, 35.3, top, 16, color, "bold"))
    for i, string in enumerate(body):
        layers.append(label(string, 35.3, top + 20 + 18 * i, 13, ss.SLATE))

layers.append(label("Games", 0.4, TOP - 46, 12, ss.SLATE))
layers.append(label("Median age", 7.2, TOP - 46, 12, ss.SLATE, align="right"))
bar = pd.DataFrame({"age": [40], "y": [TOP - 30 - 0.1 * PX_PER_SHARE], "y0": [TOP - 30]})
rule = alt.Chart(bar).mark_rule(color=ss.INK, strokeWidth=2)
layers.append(rule.encode(x=x_at("age"), y=y_at("y"), y2="y0:Q"))
layers.append(label("Ridge height:", 40.4, TOP - 54, 12, ss.SLATE))
layers.append(label("10% of gymnasts", 40.4, TOP - 38, 12, ss.SLATE))

m64, m80, m24 = (s.loc[k, "median"] for k in KEY)
down, up = m64 - m80, m24 - m80
words = {3: "three", 4: "four", 5: "five", 6: "six"}
low = s["median"].min()
also_low = [str(y) for y in years if s.loc[y, "median"] == low and y != 1980]
also_low = f"{', '.join(also_low[:-1])} and {also_low[-1]}"
assert low == m80
chart = ss.finish(
    alt.layer(*layers).properties(width=WIDTH, height=height),
    title=[
        f"Women's Olympic gymnastics got {words[down]} years younger from 1964 to 1980,",
        f"and by 2024 was {words[up]} years older again",
    ],
    subtitle=[
        "Ages of women in artistic gymnastics at each Summer Games, 1952-2024. "
        "Taller ridge = more gymnasts of that age.",
        "Dots mark the median age. Grey and black areas are gymnasts aged 15 or younger.",
    ],
    note=[
        f"{len(df):,} entrants, each counted once per Games; {missing} with no recorded age "
        "are left out. Rhythmic gymnastics and trampoline are excluded.",
        f"The median had already slipped from {s.loc[1952, 'median']:g} in 1952 "
        f"to {m64:g} by 1960. "
        f"The 1980 field was small ({s.loc[1980, 'n']:.0f} gymnasts, a boycott year), "
        f"but the median was also {low:g} in {also_low}.",
        "Ages are whole years, joined by a smooth curve. "
        "Ages for 2020 and 2024 are approximated from dates of birth.",
    ],
)
facts = {
    "title_years_younger_1964_1980": down,
    "title_years_older_1980_2024": up,
    "entrants": len(df),
    "missing_age": missing,
    "other_games_at_lowest_median": also_low,
    "median_16_plus_rise_1980_2024": adult24 - adult80,
    "by_games": {str(k): {c: round(float(v), 4) for c, v in r.items()} for k, r in s.iterrows()},
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=float), encoding="utf-8")
ss.save(chart, HERE)
