"""Olympic men's rowing eights drawn from above: rowers got heavier, the cox did not."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
YEARS = [1960, 1988, 2016]
W, H = 1320, 640
ROW_Y = {1960: 130, 1988: 330, 2016: 530}  # centre line of each boat, px from the top
COX_X, FIRST_X, STEP = 190, 284, 87  # seat positions, px
AREA_PER_KG = 56  # circle area in square px per kg
# Rank within the crew (1 = lightest rower) placed at each seat from stern to bow.
SEATS = [2, 4, 6, 8, 7, 5, 3, 1]


def crews(o):
    """One row per person in every eight with all nine weights; the cox is the clear lightest."""
    x = o[(o.sport == "Rowing") & o.event.str.contains("Coxed Eights")]
    x = x[x.year.between(1960, 2016)].copy()
    g = x.groupby(["sex", "year", "noc"])
    x["n"], x["known"] = g.id.transform("nunique"), g.weight.transform("count")
    entered = g.ngroups
    x = x[(x.n == 9) & (x.known == 9)].copy()
    complete = x.groupby(["sex", "year", "noc"]).ngroups
    x["rank"] = x.groupby(["sex", "year", "noc"]).weight.rank(method="first").astype(int) - 1
    wide = x.pivot(index=["sex", "year", "noc"], columns="rank", values="weight")
    clear = wide[wide[1] - wide[0] >= 5].index
    x = x.set_index(["sex", "year", "noc"]).loc[lambda d: d.index.isin(clear)].reset_index()
    return x, {"entered": entered, "complete": complete, "used": len(clear)}


def main():
    ss.enable()
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    x, counts = crews(o)
    m = x[x.sex == "M"]
    mean = m.pivot_table(index="year", columns="rank", values="weight")
    n = m.groupby("year").noc.nunique()
    by = pd.DataFrame({"cox": mean[0], "rower": mean.loc[:, 1:8].mean(axis=1), "crews": n})
    by["boat"] = by.cox + 8 * by.rower
    tall = m.assign(cox=m["rank"] == 0).pivot_table(index="year", columns="cox", values="height")
    d = by.loc[2016] - by.loc[1960]
    others = o[(o.season == "Summer") & (o.sex == "M") & ~o.sport.isin(["Rowing"])]
    others = others.drop_duplicates(["id", "year"]).groupby("year").weight.mean()
    both = set(m[m.year == 1960].noc) & set(m[m.year == 2016].noc)
    same = m[m.noc.isin(both)].groupby(["year", m["rank"] == 0]).weight.mean().unstack()
    f = x[x.sex == "F"].assign(era=lambda q: np.where(q.year <= 1984, "early", "late"))
    f = f[(f.year <= 1984) | (f.year >= 2008)]
    fem = f.groupby(["era", f["rank"] == 0]).weight.mean().unstack()
    cox16 = m[(m.year == 2016) & (m["rank"] == 0)].weight
    facts = {
        "by_games": by.round(1).reset_index().to_dict("records"),
        "seat_means": {str(y): mean.loc[y].round(1).tolist() for y in YEARS},
        "boat_gain_kg": round(d.boat, 1),
        "cox_gain_kg": round(d.cox, 1),
        "rower_gain_kg": round(d.rower, 1),
        "gain_in_1960_rowers": round(d.boat / by.rower[1960], 1),
        "cox_pct_of_rower": {str(y): round(100 * by.cox[y] / by.rower[y]) for y in YEARS},
        "rower_height_cm": tall[False].round(1).to_dict(),
        "rower_height_gain_cm": round(tall[False][2016] - tall[False][1960], 1),
        "other_men_gain_kg": round(others[2016] - others[1960], 1),
        "cox_2016_exactly_55": int((cox16 == 55).sum()),
        "cox_2016_n": len(cox16),
        "same_nations": sorted(both),
        "same_nations_rower_gain": round(same[False][2016] - same[False][1960], 1),
        "same_nations_cox_gain": round(same[True][2016] - same[True][1960], 1),
        "women_1976_84": {
            "rower": round(fem[False]["early"], 1),
            "cox": round(fem[True]["early"], 1),
        },
        "women_2008_16": {
            "rower": round(fem[False]["late"], 1),
            "cox": round(fem[True]["late"], 1),
        },
        "women_rower_gain": round(fem[False]["late"] - fem[False]["early"], 1),
        "crew_counts_both_sexes_1960_2016": counts,
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    ex = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
    down = alt.Scale(domain=[H, 0], nice=False)
    ey = alt.Y("y:Q", scale=down, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    # Hull: a long rounded shape, stern on the left, bow on the right.
    t = np.linspace(-1, 1, 121)
    hull, seats, oars = [], [], []
    for y, cy in ROW_Y.items():
        half = 50 * (1 - np.abs(t) ** 7)
        hull += [
            {"boat": y, "x": 556 + 440 * a, "y": cy - b, "y2": cy + b} for a, b in zip(t, half)
        ]
        seats.append(
            {
                "boat": y,
                "x": COX_X,
                "y": cy,
                "kg": mean.loc[y, 0],
                "base": mean.loc[1960, 0],
                "role": "cox",
            }
        )
        for i, r in enumerate(SEATS):
            sx, side = FIRST_X + i * STEP, -1 if i % 2 else 1
            seats.append(
                {
                    "boat": y,
                    "x": sx,
                    "y": cy,
                    "kg": mean.loc[y, r],
                    "base": mean.loc[1960, r],
                    "role": "rower",
                }
            )
            oars.append({"x": sx, "y": cy + side * 36, "y2": cy + side * 82, "yb": cy + side * 66})
    seats = pd.DataFrame(seats)
    seats["area"] = AREA_PER_KG * seats.kg
    seats["core"] = AREA_PER_KG * seats[["kg", "base"]].min(axis=1)
    seats["t"] = seats.kg.map("{:.0f}".format)
    oars = pd.DataFrame(oars)
    color = alt.Color("role:N", scale=ss.fixed({"cox": ss.INK, "rower": ss.BLUE}), legend=None)

    right = 1040
    rows = [(y, ROW_Y[y], by.loc[y]) for y in YEARS]
    bold = {"fontWeight": "bold"}
    chart = alt.layer(
        alt.Chart(oars).mark_rule(color=ss.SLATE, strokeWidth=2).encode(x=ex, y=ey, y2="y2"),
        alt.Chart(oars)
        .mark_rule(color=ss.SLATE, strokeWidth=8)
        .encode(x=ex, y=alt.Y("yb:Q", scale=down, axis=None), y2="y2"),
        alt.Chart(pd.DataFrame(hull))
        .mark_area(color=ss.MIST, opacity=1)
        .encode(x=ex, y=ey, y2="y2", detail="boat:N"),
        # Full weight in sky, then the 1960 weight on top: the rim left showing is the gain.
        alt.Chart(seats)
        .mark_point(shape="circle", filled=True, opacity=1, color=ss.SKY)
        .encode(x=ex, y=ey, size=alt.Size("area:Q", scale=None, legend=None)),
        alt.Chart(seats)
        .mark_point(shape="circle", filled=True, opacity=1)
        .encode(x=ex, y=ey, size=alt.Size("core:Q", scale=None, legend=None), color=color),
        text(seats[["x", "y", "t"]], align="center", color=ss.WHITE, fontSize=19, **bold),
        text([(0, c - 8, str(y)) for y, c, _ in rows], fontSize=24, **bold),
        text(
            [(0, c + 16, f"{r.crews:.0f} crews") for _, c, r in rows], fontSize=13, color=ss.SLATE
        ),
        text([(COX_X, 22, "Cox")], align="center", fontSize=16, **bold),
        text(
            [(FIRST_X + 3.5 * STEP, 22, "Eight rowers")],
            align="center",
            fontSize=16,
            color=ss.BLUE,
            **bold,
        ),
        text([(right, 22, "Whole crew")], fontSize=16, **bold),
        text([(right, c - 12, f"{r.boat:.0f} kg") for _, c, r in rows], fontSize=28, **bold),
        text(
            [
                (right, c + 17, f"Rowers average {r.rower:.0f} kg, cox {r.cox:.0f} kg")
                for _, c, r in rows
            ],
            fontSize=13,
            color=ss.SLATE,
        ),
        text(
            [(right, 575, f"Since 1960: rowers +{d.rower:.0f} kg each, cox +{d.cox:.0f} kg")],
            fontSize=13,
            color=ss.BLUE,
            **bold,
        ),
        text(
            [
                (
                    COX_X - 40,
                    625,
                    f"{facts['cox_2016_exactly_55']} of {len(cox16)} coxes in 2016 were listed "
                    "at exactly 55 kg",
                )
            ],
            fontSize=13,
            **bold,
        ),
    ).properties(width=W, height=H)
    chart = ss.finish(
        chart,
        title=[
            f"Olympic men's rowing eights weighed {d.boat:.0f} kg more in 2016 than in 1960.",
            f"The cox, who steers and does not row, added just {d.cox:.0f} kg of it",
        ],
        subtitle=[
            "Average crew at three Summer Games, 28 years apart, seen from above. "
            "Circle area and number show body weight in kg.",
            "Pale blue rims show weight added since 1960 by the same place in the crew's weight order.",
        ],
        note=[
            "Seats are not recorded: rowers are averaged by weight order within their crew and "
            "drawn with the heaviest in the middle. The cox is taken as the clear lightest of the nine.",
            "Only crews with nine people and all nine weights recorded are used. "
            f"Other male Summer Olympians gained {facts['other_men_gain_kg']:.0f} kg on average "
            "from 1960 to 2016. Gains are worked out before rounding.",
            f"Women's eights, first held in 1976, went the other way: rowers averaged "
            f"{fem[False]['early']:.0f} kg in 1976-84 and {fem[False]['late']:.0f} kg in 2008-16, "
            f"while coxes went from {fem[True]['early']:.0f} to {fem[True]['late']:.0f} kg.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
