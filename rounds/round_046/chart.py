"""Who wins the medals in each weight class, light to heavy, for men and women."""

import json
import re
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
SPORTS = ["Boxing", "Judo", "Taekwondo", "Weightlifting", "Wrestling"]
FOUR = ["CHN", "JPN", "KOR", "PRK"]
LAYERS = ["four", "asia", "europe", "other"]
EDGES = {"M": [0, 55, 62, 70, 80, 95, 999], "F": [0, 50, 55, 60, 66, 76, 999]}
KEY = ["sport", "year", "sex", "event"]


def class_weight(event: str) -> float:
    """Class limit in kg from a 2020-2024 event name; open top classes count as 10% over their floor."""
    if m := re.search(r"\(>([\d.]+)", event):
        return float(m[1]) * 1.1
    if m := re.search(r"(?:≤|-)([\d.]+) k", event):
        return float(m[1])
    return np.nan


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    """95% Wilson interval for k out of n."""
    p = k / n
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((p + z * z / (2 * n) + s * half) / (1 + z * z / n), 4) for s in (-1, 1)]


def load() -> pd.DataFrame:
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[d.sport.isin(SPORTS) & d.year.between(2000, 2024) & (d.event != "Judo Team, Mixed")]
    median = d.groupby(KEY).weight.transform("median")
    d["kg"] = d.event.map(class_weight).astype(float).fillna(median.astype(float))
    d["band"] = 0
    for sex, edges in EDGES.items():
        rows = d.sex == sex
        d.loc[rows, "band"] = pd.cut(d.kg[rows], edges, labels=False).astype(int)
    continent = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False)
    continent = d.noc.map(continent.set_index("noc").continent)
    d["layer"] = np.select(
        [d.noc.isin(FOUR), continent == "Asia", continent == "Europe"], LAYERS[:3], "other"
    )
    return d


def text(x, y, label, size=14, color=ss.INK, weight="normal", align="left", **kw):
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y], "t": [label]}))
        .mark_text(align=align, fontSize=size, color=color, fontWeight=weight, **kw)
        .encode(x="x:Q", y="y:Q", text="t:N")
    )


def panel(s: pd.DataFrame, sex: str, head: str, sub: list, names: list) -> alt.LayerChart:
    main = ss.SEX[sex]
    e = EDGES[sex]
    bands = [f"Up to {e[1]}", *[f"{a}-{b}" for a, b in zip(e[1:-2], e[2:-1])], f"Over {e[-2]}"]
    n = s.groupby("band").medals.sum()
    ticks = ",".join(f"['{b} kg','{n[i]} medals']" for i, b in enumerate(bands))
    x = alt.X(
        "band:Q",
        scale=alt.Scale(domain=[0, 5], nice=False),
        axis=alt.Axis(
            values=list(range(6)),
            grid=False,
            title=None,
            labelFontSize=12.5,
            labelColor=ss.INK,
            labelLineHeight=17,
            labelFlush=False,
            labelOverlap=False,
            labelPadding=12,
            labelExpr=f"[{ticks}][datum.value]",
        ),
    )
    axis = alt.Axis(format=".0%", values=[0, 0.25, 0.5, 0.75, 1], title=None, labelFontSize=13)
    y = alt.Y("lo:Q", scale=alt.Scale(domain=[0, 1], nice=False), axis=axis)
    paint = dict(zip(LAYERS, [(main, 1), (ss.SLATE, 0.5), (ss.SLATE, 0.24), (ss.MIST, 0.75)]))
    marks = [
        alt.Chart(s[s.layer == k])
        .mark_area(color=c, opacity=o, line=False)
        .encode(x=x, y=y, y2="hi:Q")
        for k, (c, o) in paint.items()
    ]
    for k in LAYERS[:3]:
        marks.append(
            alt.Chart(s[s.layer == k])
            .mark_line(color=ss.WHITE, strokeWidth=2)
            .encode(x=x, y=alt.Y("hi:Q", axis=axis))
        )
    top = s[s.layer == "four"]
    for r in top.itertuples():
        label = f"{r.share:.0%}"
        if r.band == 5:
            marks.append(text(5, r.hi, label, 28, main, "bold", dx=10))
        else:
            side = dict(align="left", dx=8) if r.band == 0 else dict(align="center")
            marks.append(text(r.band, r.hi, label, 15, ss.WHITE, "bold", dy=18, **side))
    for args in names:
        marks.append(text(*args))
    return alt.layer(*marks).properties(
        width=600,
        height=520,
        title=alt.TitleParams(
            head, subtitle=sub, anchor="start", frame="group", color=main, fontSize=19,
            subtitleFontSize=14, offset=12,
        ),
    )  # fmt: skip


def main() -> None:
    ss.enable()
    d = load()
    won = d[d.medal.notna()]
    s = won.groupby(["sex", "band", "layer"]).size().rename("medals").reset_index()
    full = pd.MultiIndex.from_product(
        [["F", "M"], range(6), LAYERS], names=["sex", "band", "layer"]
    )
    s = s.set_index(["sex", "band", "layer"]).reindex(full, fill_value=0).reset_index()
    g = s.groupby(["sex", "band"]).medals
    s["share"] = s.medals / g.transform("sum")
    s["hi"] = s.groupby(["sex", "band"]).share.cumsum()
    s["lo"] = s.hi - s.share
    four = s[s.layer == "four"].set_index(["sex", "band"])
    m0, m5, f0, f5 = (four.share[k] for k in (("M", 0), ("M", 5), ("F", 0), ("F", 5)))

    same = won[(won.band == 5) & won.sport.isin(["Judo", "Weightlifting"])]
    same_n = same.groupby("sex").size()
    same_four = same[same.noc.isin(FOUR)].groupby("sex").size()
    heavy_men = won[(won.sex == "M") & (won.band == 5)]
    trio = {k: int((heavy_men.noc == k).sum()) for k in ("IRI", "UZB", "KAZ")}
    heavy_women = won[(won.sex == "F") & (won.band == 5) & won.noc.isin(FOUR)]
    entrants = d[(d.year <= 2016) & (d.band == 5) & d.sport.isin(["Judo", "Weightlifting"])]
    is_four = entrants.noc.isin(FOUR)
    rates = entrants.assign(four=is_four, win=entrants.medal.notna()).groupby(["sex", "four"])
    win = rates.win.mean()
    stateless = won[won.noc.isin(["EOR", "AIN"])]  # no continent, so they fall in "other"
    by_sport = won[won.band == 5].assign(four=won.noc.isin(FOUR)).groupby(["sex", "sport"]).four

    facts = {
        "men_heaviest_ci95": wilson(four.medals["M", 5], len(heavy_men)),
        "women_heaviest_ci95": wilson(four.medals["F", 5], same_n["F"]),
        "men_lightest_share": round(m0, 4),
        "men_heaviest_share": round(m5, 4),
        "women_lightest_share": round(f0, 4),
        "women_heaviest_share": round(f5, 4),
        "judo_weightlifting_heaviest": {
            k: {
                "medals": int(same_n[k]),
                "four": int(same_four[k]),
                "share": round(same_four[k] / same_n[k], 4),
            }
            for k in "MF"
        },
        "heaviest_men_iran_uzbekistan_kazakhstan": trio | {"total": sum(trio.values())},
        "heaviest_women_by_nation": {k: int(v) for k, v in heavy_women.noc.value_counts().items()},
        "heaviest_by_sport": {f"{a} {b}": [int(v.sum()), len(v)] for (a, b), v in by_sport},
        "heaviest_judo_weightlifting_entrants_2000_2016": {
            f"{a} {'four' if b else 'rest'}": {
                "entries": len(v),
                "medals": int(v.win.sum()),
                "medal_rate": round(v.win.mean(), 4),
            }
            for (a, b), v in rates
        },
        "shares": [
            dict(
                sex=r.sex,
                band=int(r.band),
                layer=r.layer,
                medals=int(r.medals),
                share=round(r.share, 4),
            )
            for r in s.itertuples()
        ],
        "no_continent_medals_in_other": [
            dict(
                noc=r.noc,
                year=int(r.year),
                sex=r.sex,
                sport=r.sport,
                medal=r.medal,
                band=int(r.band),
            )
            for r in stateless.itertuples()
        ],
        "medals_total": {k: int(v) for k, v in won.groupby("sex").size().items()},
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    def mid(sex, band, layer):
        r = s[(s.sex == sex) & (s.band == band) & (s.layer == layer)].iloc[0]
        return (r.lo + r.hi) / 2

    men = [
        (0.07, 0.035, "China, Japan, North and South Korea", 15, ss.WHITE, "bold"),
        (3.0, mid("M", 3, "asia"), "Rest of Asia", 15, ss.INK, "bold", "center"),
        (3.0, mid("M", 3, "europe"), "Europe", 15, ss.INK, "bold", "center"),
        (3.0, mid("M", 3, "other"), "Americas, Africa, Oceania", 15, ss.INK, "bold", "center"),
    ]
    women = [
        (0.07, 0.035, "China, Japan, North and South Korea", 15, ss.WHITE, "bold"),
        (2.0, mid("F", 2, "asia"), "Rest of Asia", 15, ss.INK, "bold", "center"),
        (3.0, mid("F", 3, "europe"), "Europe", 15, ss.INK, "bold", "center"),
        (4.05, 0.93, "Americas, Africa, Oceania", 15, ss.INK, "bold", "center"),
    ]
    body = alt.hconcat(
        panel(s[s.sex == "M"], "M", "Men: the four fade as the classes get heavier",
              ["Counting only judo and weightlifting, the two sports with women's",
               f"classes over 76 kg, their share over 95 kg is {same_four['M'] / same_n['M']:.0%}"], men),
        panel(s[s.sex == "F"], "F", "Women: the four stay strong to the top",
              [f"In 2000-2016, {win['F', True]:.0%} of their entries over 76 kg won a medal. For their men",
               f"over 95 kg in the same two sports, judo and weightlifting, it was {win['M', True]:.0%}"], women),
        spacing=80,
    )  # fmt: skip
    chart = ss.finish(
        body,
        title=[
            "In Olympic lifting and combat sports, China, Japan and the Koreas",
            f"win {m5:.0%} of men's heaviest-class medals but {f5:.0%} of women's",
        ],
        subtitle=[
            "Share of Olympic medals by weight class, lightest to heaviest, in boxing, judo, taekwondo, weightlifting and wrestling.",
            "Summer Games 2000-2024.",
        ],
        note=[
            f"The heaviest women's classes are judo and weightlifting only. There, China, Japan and the two Koreas won "
            f"{same_four['M']} of {same_n['M']} men's medals over 95 kg ({same_four['M'] / same_n['M']:.0%}) and "
            f"{same_four['F']} of {same_n['F']} women's over 76 kg ({same_four['F'] / same_n['F']:.0%}).",
            "Classes are grouped by the median recorded weight of their entrants in 2000-2016 and by their official limit in 2020-2024. "
            "Lines between groups only connect them.",
            "Boxing, judo, taekwondo and wrestling mostly award two bronzes per class. Judo's mixed team event is left out. "
            "Turkey, Israel and the Caucasus count as Europe, as in the Olympic associations.",
            "The Americas, Africa, Oceania layer also holds two 2024 bronzes that belong to no continent: the Refugee Olympic Team's "
            "in women's boxing (66-76 kg) and a neutral athlete's in men's weightlifting (over 95 kg).",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
