"""Lexis diagram: who was back at the Olympics 12 years later, with and without a war between."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
STARTS = [1912, 1924, 1936, 1948, 1960]
PEACE = [1924, 1948, 1960]
CANCELLED = [1916, 1940, 1944]
LONG_CAREER = ["Fencing", "Shooting", "Sailing", "Equestrianism"]
WORDS = {0: "none cancelled", 1: "one Games cancelled", 2: "two Games cancelled"}


def main():
    ss.enable()
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.sport != "Art Competitions")]
    o = o[(o.year <= 2016) & (o.year != 1906)]
    a = o.sort_values(["year", "id", "sport"]).drop_duplicates(["id", "year"])
    games = {y: g.set_index("id") for y, g in a.groupby("year")}

    rates, lives = {}, []
    for y in [y for y in games if y + 12 in games]:
        g, later = games[y], games[y + 12]
        back = g.index.isin(later.index)
        core = ~g.sport.isin(LONG_CAREER)
        rates[int(y)] = {
            "athletes": len(g),
            "back": int(back.sum()),
            "pct": round(100 * back.mean(), 1),
            "athletes_other_sports": int(core.sum()),
            "back_other_sports": int((back & core).sum()),
            "pct_other_sports": round(100 * back[core].mean(), 1),
        }
        if y in STARTS:
            d = g[back][["name", "sport", "age"]].assign(age2=later.age, x=y, x2=y + 12)
            lives.append(d.reset_index())
    lives = pd.concat(lives)
    no_age = int(lives[["age", "age2"]].isna().any(axis=1).sum())
    lives = lives.dropna(subset=["age", "age2"]).sort_values(["x", "age", "id"])
    # Ages are whole years: spread athletes of the same age evenly across that year of age.
    grp = lives.groupby(["x", "age"]).id
    lives["shift"] = (grp.cumcount() + 0.5) / grp.transform("size")
    lives["y"] = lives.age.astype(float) + lives["shift"]
    lives["y2"] = lives.age2.astype(float) + lives["shift"]
    elek = lives[(lives.x == 1936) & lives.name.str.startswith("Ilona Elek")]
    assert len(elek) == 1

    def pooled(kind):
        num = sum(rates[y]["back" + kind] for y in PEACE)
        return 100 * num / sum(rates[y]["athletes" + kind] for y in PEACE)

    first = games[1936]
    back36 = first[first.index.isin(games[1948].index)]
    present = first[first.noc.isin(games[1948].noc.unique())]
    gold = o[(o.id == elek.id.iloc[0]) & (o.medal == "Gold")]
    f = {
        "rates_by_start_year": rates,
        "pct_1936": rates[1936]["pct"],
        "peacetime_pct": round(pooled(""), 1),
        "ratio": round(100 * rates[1936]["back"] / rates[1936]["athletes"] / pooled(""), 1),
        "pct_1936_other_sports": rates[1936]["pct_other_sports"],
        "peacetime_pct_other_sports": round(pooled("_other_sports"), 1),
        "fencing_and_shooting_1936": int(back36.sport.isin(["Fencing", "Shooting"]).sum()),
        "from_absent_nations_1936": len(first) - len(present),
        "pct_1936_nations_present_1948": round(
            100 * present.index.isin(games[1948].index).mean(), 1
        ),
        "modern_pct_range": [
            min(rates[y]["pct"] for y in range(1992, 2005, 4)),
            max(rates[y]["pct"] for y in range(1992, 2005, 4)),
        ],
        "life_lines_drawn": len(lives),
        "left_out_no_age": no_age,
        "elek_ages": [int(elek.age.iloc[0]), int(elek.age2.iloc[0])],
        "elek_gold_events": gold[["year", "event"]].astype(str).agg(" ".join, axis=1).tolist(),
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")
    print(json.dumps(f))

    ticks = list(range(1912, 1973, 4))
    label = f"indexof({CANCELLED}, datum.value) >= 0 ? [datum.label, 'cancelled'] : datum.label"
    sx = alt.Scale(domain=[1911, 1973], nice=False, zero=False)
    sy = alt.Scale(domain=[0, 84], nice=False)
    x_axis = alt.Axis(values=ticks, format="d", labelExpr=label, title=None, grid=False)
    ages = [0, 20, 40, 60]
    y_axis = alt.Axis(values=ages, title="Age (years)", titleAnchor="start", grid=False)

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=x_axis)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=y_axis)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "center", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    def lines(df, **mark):
        cols = df[["x", "x2", "y", "y2"]]
        return alt.Chart(cols).mark_rule(**mark).encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")

    band = pd.DataFrame({"x": [1936], "x2": [1948], "y": [0], "y2": [84]})
    panel = (
        alt.Chart(band)
        .mark_rect(color=ss.CLOUD, opacity=1)
        .encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
    )
    # Gridlines are drawn as marks so that they run unbroken across the shaded span.
    levels = pd.DataFrame({"x": 1911, "x2": 1973, "y": ages, "y2": ages})
    seams = pd.DataFrame({"x": [*STARTS, 1972]})
    seam = alt.Chart(seams).mark_rule(color=ss.SLATE, strokeWidth=1, opacity=0.5).encode(x=ex("x"))
    gone = pd.DataFrame({"x": CANCELLED, "y": [13] * 3, "y2": [61] * 3})
    missed = (
        alt.Chart(gone)
        .mark_rule(color=ss.INK, strokeDash=[4, 4], strokeWidth=1.2, opacity=0.7)
        .encode(x=ex("x"), y=ey("y"), y2="y2")
    )

    big, small, held = [], [], []
    for y in STARTS:
        r, n = rates[y], sum(y < c < y + 12 for c in CANCELLED)
        big.append((y + 6, 9.6, f"{r['pct']}%"))
        small.append((y + 6, 5.7, f"{r['back']} of {r['athletes']:,}"))
        held.append((y + 6, 3.3, WORDS[n]))
    key, rest = [2], [0, 1, 3, 4]

    def pick(rows, idx):
        return [rows[i] for i in idx]

    head = {"align": "left", "baseline": "top", "fontSize": 14, "fontWeight": "bold"}
    body = {"align": "left", "baseline": "top", "fontSize": 13, "color": ss.SLATE, "lineHeight": 17}
    e1, e2 = f["elek_ages"]
    chart = alt.layer(
        panel,
        lines(levels, color=ss.MIST, strokeWidth=1),
        seam,
        lines(lives[lives.x != 1936], color=ss.SLATE, strokeWidth=0.9, opacity=0.5),
        lines(lives[lives.x == 1936], color=ss.BLUE, strokeWidth=0.9, opacity=0.75),
        missed,
        lines(elek, color=ss.INK, strokeWidth=4),
        text(pick(big, key), fontSize=34, fontWeight="bold", color=ss.BLUE),
        text(pick(big, rest), fontSize=26, fontWeight="bold", color=ss.SLATE),
        text(pick(small, key), fontSize=14, fontWeight="bold"),
        text(pick(small, rest), fontSize=13, color=ss.SLATE),
        text(pick(held, key), fontSize=14, fontWeight="bold"),
        text(pick(held, rest), fontSize=13, color=ss.SLATE),
        text([(1936.5, 82.5, "Not only sports with long careers")], **head, color=ss.BLUE),
        text(
            [
                (
                    1936.5,
                    80,
                    "Without fencing, shooting, sailing\nand riding, "
                    f"{f['pct_1936_other_sports']}% still came back,\n"
                    f"against {f['peacetime_pct_other_sports']}% in the three spans\n"
                    "with no cancelled Games",
                )
            ],
            **body,
        ),
        text([(1936.5, 70, "Black line: Ilona Elek, Hungary")], **head),
        text([(1936.5, 67.5, f"Won the foil at {e1} and again at {e2}")], **body),
    ).properties(width=1240, height=720)
    chart = ss.finish(
        chart,
        title=[
            f"Olympians of 1936 lost two Games to war, yet {f['pct_1936']}% were back in 1948,",
            "more than double the peacetime rate of their era",
        ],
        subtitle=[
            "Each line is one athlete who competed at two Summer Games 12 years apart, "
            "rising from their age at the first to their age at the second.",
            "Percentages: share of all athletes at the first Games who competed again exactly "
            "12 years later, whether or not they competed in between.",
        ],
        note=[
            f"Peacetime rate: {f['peacetime_pct']}%, the 1924, 1948 and 1960 athletes combined, with no Games cancelled. "
            f"It has since risen to {f['modern_pct_range'][0]:.1f}-"
            f"{f['modern_pct_range'][1]}% (athletes of 1992-2004).",
            f"The 1936 total includes {f['from_absent_nations_1936']} athletes from nations absent "
            "in 1948, Germany and Japan among them. Without them the rate is "
            f"{f['pct_1936_nations_present_1948']}%.",
            f"Art Competitions are excluded. {no_age} returning athletes with no recorded age are "
            "counted in the percentages but have no line. "
            "Lines are spread within each year of age.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
