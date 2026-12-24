"""Path of the Summer Games on a men-by-women plane, 1896 to 2024."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
SCALE = 0.14  # pixels per athlete on both axes, so the parity line sits at 45 degrees
X_MAX, Y_MAX = 7900, 6000
START, END = 1996, 2024
# Year labels: position relative to the point (dx, dy, align)
LABELS = {
    1896: (-2, -14, "left"),
    1924: (11, 6, "left"),
    1932: (0, -13, "center"),
    1936: (0, 20, "center"),
    1956: (-2, -14, "center"),
    1972: (12, 5, "left"),
    1976: (4, 20, "center"),
    1980: (-12, 4, "right"),
    1984: (12, 8, "left"),
    1988: (12, 8, "left"),
    1992: (14, 6, "left"),
    2000: (14, 4, "left"),
    2004: (14, -3, "left"),
    2008: (13, 5, "left"),
    2012: (2, 21, "center"),
    2016: (14, -6, "left"),
    2020: (14, 0, "left"),
}


def main() -> None:
    ss.enable()
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & (d.sport != "Art Competitions")]
    c = d.groupby(["year", "sex"]).id.nunique().unstack(fill_value=0)
    c = c.rename(columns={"M": "men", "F": "women"}).reset_index()
    c["share"] = c.women / (c.men + c.women)
    at = c.set_index("year")
    a, b = at.loc[START], at.loc[END]
    fewer, more = int(a.men - b.men), int(b.women - a.women)
    gap0, gap1 = int(a.men - a.women), int(b.men - b.women)
    part = fewer / (gap0 - gap1)
    since = {
        s: float((at.men[s] - b.men) / ((at.men[s] - at.women[s]) - gap1))
        for s in (1988, 1992, 1996, 2000, 2004)
    }
    # The same split if the count stops one Games earlier, in 2020
    prev = at.loc[2020]
    fewer_2020 = int(a.men - prev.men)
    closed_2020 = gap0 - int(prev.men - prev.women)
    fewer_last = int(prev.men - b.men)
    sports = d.groupby(["sport", "year", "sex"]).id.nunique().unstack("sex", fill_value=0)

    def x(field="men:Q"):
        return alt.X(
            field,
            scale=alt.Scale(domain=[0, X_MAX], nice=False),
            axis=alt.Axis(
                title="Men competing",
                values=list(range(0, 7001, 1000)),
                format=",d",
                labelFontSize=13,
            ),
        )

    def y(field="women:Q"):
        return alt.Y(
            field,
            scale=alt.Scale(domain=[0, Y_MAX], nice=False),
            axis=alt.Axis(
                title="Women competing",
                values=list(range(0, 6001, 1000)),
                format=",d",
                labelFontSize=13,
            ),
        )

    def text(px, py, label, color=ss.INK, size=15, weight="normal", align="left", angle=0):
        frame = pd.DataFrame({"men": [px], "women": [py], "label": [label]})
        mark = alt.Chart(frame).mark_text(
            align=align, color=color, fontSize=size, fontWeight=weight, angle=angle
        )
        return mark.encode(x=x(), y=y(), text="label")

    def segment(x1, y1, x2, y2, **style):
        frame = pd.DataFrame({"men": [x1], "women": [y1], "men2": [x2], "women2": [y2]})
        return alt.Chart(frame).mark_rule(**style).encode(x=x(), y=y(), x2="men2", y2="women2")

    before, after = c[c.year <= START], c[c.year >= START]
    minor = c[~c.year.isin([START, END])]
    # White backing over whole grid cells, so no gridline runs through the text block
    backing = pd.DataFrame({"men": [10], "men2": [2990], "women": [4010], "women2": [5990]})
    layers = [
        alt.Chart(backing)
        .mark_rect(color=ss.WHITE, opacity=1)
        .encode(x=x(), y=y(), x2="men2", y2="women2"),
        segment(0, 0, Y_MAX, Y_MAX, color=ss.SLATE, strokeDash=[6, 5], strokeWidth=1.5),
        text(2690, 2890, "Equal numbers of men and women", ss.SLATE, 14, "normal", "center", 315),
        alt.Chart(before)
        .mark_line(color=ss.SLATE, opacity=0.45, strokeWidth=2.5, strokeJoin="round")
        .encode(x=x(), y=y(), order="year:Q"),
        segment(a.men, a.women, b.men, a.women, color=ss.BLUE, strokeWidth=7),
        segment(b.men, a.women, b.men, b.women, color=ss.PINE, strokeWidth=7),
        alt.Chart(after)
        .mark_line(color=ss.INK, strokeWidth=4, strokeJoin="round")
        .encode(x=x(), y=y(), order="year:Q"),
        alt.Chart(minor[minor.year < START])
        .mark_point(color=ss.SLATE, size=45, opacity=1)
        .encode(x=x(), y=y()),
        alt.Chart(minor[minor.year > START])
        .mark_point(color=ss.INK, size=70, opacity=1)
        .encode(x=x(), y=y()),
        alt.Chart(c[c.year.isin([START, END])])
        .mark_point(color=ss.INK, size=260, opacity=1)
        .encode(x=x(), y=y()),
        text(
            (a.men + b.men) / 2,
            a.women - 170,
            f"{fewer:,} fewer men",
            ss.BLUE,
            18,
            "bold",
            "center",
        ),
        text(b.men - 90, 4330, f"{more:,}", ss.PINE, 18, "bold", "right"),
        text(b.men - 90, 4170, "more women", ss.PINE, 18, "bold", "right"),
        text(a.men + 130, a.women + 60, f"{START}", size=20, weight="bold"),
        text(a.men + 130, a.women - 90, f"{a.share:.0%} women", ss.SLATE, 14),
        segment(4960, b.women, b.men - 90, b.women, color=ss.SLATE, strokeWidth=1),
        text(4920, b.women + 75, f"{END}", size=20, weight="bold", align="right"),
        text(4920, b.women - 75, f"{b.share:.0%} women", ss.SLATE, 14, align="right"),
    ]
    for year, (dx, dy, align) in LABELS.items():
        layers.append(
            alt.Chart(c[c.year == year])
            .mark_text(dx=dx, dy=dy, align=align, fontSize=13, color=ss.SLATE)
            .encode(x=x(), y=y(), text="year:N")
        )
    story = [
        (5560, f"The gap shrank from {gap0:,} to {gap1:,}.", ss.INK, 18, "bold"),
        (5370, f"Fewer men account for {part:.0%} of that,", ss.INK, 15, "normal"),
        (5220, f"more women for {1 - part:.0%}.", ss.INK, 15, "normal"),
    ]
    layers += [text(250, py, s, col, size, w) for py, s, col, size, w in story]
    box = sports.loc["Boxing"]
    boxing = [
        f"Boxing shows the swap: {box.M[START]} men and no women",
        f"in {START}, {box.M[END]} men and {box.F[END]} women in {END}.",
    ]
    layers += [text(250, 4850 - 150 * i, s, ss.SLATE, 15) for i, s in enumerate(boxing)]

    chart = ss.finish(
        alt.layer(*layers).properties(width=X_MAX * SCALE, height=Y_MAX * SCALE),
        title=f"Since {START}, {part:.0%} of the closing Olympic gender gap came from fewer men",
        subtitle="Men and women competing at each Summer Games, 1896-2024. Each dot is one Games, joined in order.",
        note=[
            "Athletes counted once per Games; art competitions excluded. 1906 Intercalated Games and 1956 equestrian events in Stockholm included.",
            f"The men's and women's shares split the change in the gap (men minus women) between {START} and {END}. "
            f"{START} was the peak for men.",
            f"The result depends on both the start and the end. Counting to {END}, men's share is "
            f"{since[1992]:.0%} from 1992, {since[2000]:.0%} from 2000 and {since[2004]:.0%} from 2004.",
            f"Stopping at 2020, it is {fewer_2020 / closed_2020:.0%} from {START}: "
            f"{fewer_last} of the {fewer:,} fewer men come from {END} alone.",
        ],
    )
    ss.save(chart, HERE)

    e = pd.read_parquet("data/editions.parquet")
    official = e[e.season == "Summer"].groupby("year").participants.max()
    m = sports.M.unstack("year", fill_value=0).fillna(0)
    w = sports.F.unstack("year", fill_value=0).fillna(0)
    change = (m[END] - m[START]).sort_values()
    facts = {
        "men_1996": int(a.men),
        "women_1996": int(a.women),
        "men_2024": int(b.men),
        "women_2024": int(b.women),
        "women_share_1996": round(float(a.share), 4),
        "women_share_2024": round(float(b.share), 4),
        "fewer_men": fewer,
        "more_women": more,
        "gap_1996": gap0,
        "gap_2024": gap1,
        "gap_closed": gap0 - gap1,
        "share_from_fewer_men": round(part, 4),
        "share_from_more_women": round(1 - part, 4),
        "peak_year_men": int(at.men.idxmax()),
        "share_from_fewer_men_if_start": {str(s): round(v, 4) for s, v in since.items()},
        "if_end_2020": {
            "fewer_men": fewer_2020,
            "gap_closed": closed_2020,
            "share_from_fewer_men": round(fewer_2020 / closed_2020, 4),
        },
        "fewer_men_2020_to_2024": fewer_last,
        "athletes_vs_olympedia": {
            str(s): {"here": int(at.men[s] + at.women[s]), "olympedia": int(official[s])}
            for s in (2020, 2024)
        },
        "women_share_2024_if_men_unchanged": round(float(b.women / (b.women + a.men)), 4),
        "largest_falls_in_men": {
            k: {"men_1996": int(m[START][k]), "men_2024": int(m[END][k])}
            | {"women_1996": int(w[START][k]), "women_2024": int(w[END][k])}
            for k in change.index[:6]
        },
        "by_games": {
            str(r.year): {"men": int(r.men), "women": int(r.women)} for r in c.itertuples()
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
