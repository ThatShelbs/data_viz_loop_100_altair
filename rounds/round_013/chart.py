"""Heatmap of medal rates by sport and age band, Olympic Games 1988-2016."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
BANDS = ["Under 20", "20-24", "25-29", "30-34", "35+"]
YOUNG, OLD = "20-24", "30-34"
MIN_COMPARE, MIN_CELL, Z95 = 40, 20, 1.96
CELL_W, CELL_H, LEFT, TOP, GAP, RIGHT = 118, 22, 190, 34, 16, 270


def load():
    o = pd.read_parquet("data/olympics.parquet")
    o = o[o.year.between(1988, 2016) & (o.sport != "Art Competitions")]
    coverage = float(o.age.notna().mean())
    o = o[o.age.notna()].assign(won=lambda d: d.medal.notna())
    a = o.groupby(["sport", "games", "id"], as_index=False).agg(
        age=("age", "first"), won=("won", "max"), sex=("sex", "first"), noc=("noc", "first")
    )
    a["band"] = pd.cut(a.age.astype(int), [0, 19, 24, 29, 34, 120], labels=BANDS).astype(str)
    return a, coverage


def compare(a):
    """30-34 against 20-24 by sport: rates, counts, ratio and pooled two-proportion z."""
    g = a[a.band.isin([YOUNG, OLD])].groupby(["sport", "band"]).won.agg(["mean", "size"])
    rate, n = g["mean"].unstack(), g["size"].unstack().fillna(0)
    keep = (n[YOUNG] >= MIN_COMPARE) & (n[OLD] >= MIN_COMPARE)
    rate, n = rate[keep], n[keep]
    p = (rate[OLD] * n[OLD] + rate[YOUNG] * n[YOUNG]) / (n[OLD] + n[YOUNG])
    error = (p * (1 - p) * (1 / n[OLD] + 1 / n[YOUNG])) ** 0.5
    return pd.DataFrame({"ratio": rate[OLD] / rate[YOUNG], "z": (rate[OLD] - rate[YOUNG]) / error})


def split(c):
    """Counts of sports leading either way, and of those clear at the 95% level."""
    return {
        "sports_compared": len(c),
        "lead_30_34": int((c.z > 0).sum()),
        "lead_20_24": int((c.z < 0).sum()),
        "clear_30_34": int((c.z > Z95).sum()),
        "clear_20_24": int((c.z < -Z95).sum()),
    }


def team_clustered_z(a, sports):
    """z per sport when athletes of one nation, sex and Games are not treated as independent."""
    out = {}
    for sport in sports:
        d = a[(a.sport == sport) & a.band.isin([YOUNG, OLD])]
        size, mean = d.groupby("band").won.size(), d.groupby("band").won.mean()
        part = (d.won - d.band.map(mean)) / d.band.map(size)
        part = part.where(d.band == OLD, -part)
        error = (part.groupby([d.games, d.noc, d.sex]).sum() ** 2).sum() ** 0.5
        out[sport] = (mean[OLD] - mean[YOUNG]) / error
    return pd.DataFrame({"z": pd.Series(out)})


def main():
    ss.enable()
    a, coverage = load()
    g = a.groupby(["sport", "band"]).won.agg(["mean", "size"])
    rate, n = g["mean"].unstack()[BANDS], g["size"].unstack()[BANDS].fillna(0)
    average = a.groupby("sport").won.mean()
    test = compare(a).sort_values("ratio", ascending=False)
    dropped = sorted(set(n.index) - set(test.index))
    rate, n = rate.loc[test.index], n.loc[test.index]
    older = list(test.index[test.z > Z95])
    younger = list(test.index[test.z < -Z95])
    level = [s for s in test.index if s not in older + younger]
    order = older + level + younger
    total = split(test)
    men, women = split(compare(a[a.sex == "M"])), split(compare(a[a.sex == "F"]))
    clustered = split(team_clustered_z(a, order))

    level_y = TOP + CELL_H * len(older) + GAP
    younger_y = level_y + CELL_H * len(level) + GAP
    y0 = {}
    for start, block in [(TOP, older), (level_y, level), (younger_y, younger)]:
        y0 |= {sport: start + CELL_H * i for i, sport in enumerate(block)}
    width = LEFT + CELL_W * len(BANDS) + RIGHT
    height = younger_y + CELL_H * len(younger)
    cells = []
    for sport in order:
        for i, band in enumerate(BANDS):
            enough = n.loc[sport, band] >= MIN_CELL
            index = rate.loc[sport, band] / average[sport] if enough else None
            cells.append(
                {
                    "x": LEFT + CELL_W * i + 1,
                    "x2": LEFT + CELL_W * (i + 1) - 1,
                    "y": y0[sport] + 1,
                    "y2": y0[sport] + CELL_H - 1,
                    "cx": LEFT + CELL_W * (i + 0.5),
                    "cy": y0[sport] + CELL_H / 2,
                    "fill": ss.diverging_color(min(index, 2) / 2) if enough else ss.WHITE,
                    "label": f"{rate.loc[sport, band]:.0%}" if enough else "",
                    "ink": ss.WHITE if enough and (index < 0.3 or index > 1.7) else ss.INK,
                    "weight": band in (YOUNG, OLD),
                }
            )
    cells = pd.DataFrame(cells)
    x = alt.X("x:Q", scale=alt.Scale(domain=[0, width], nice=False), axis=None)
    y = alt.Y("y:Q", scale=alt.Scale(domain=[0, height], reverse=True, nice=False), axis=None)

    def text(items, color=ss.SLATE, size=13, weight="normal", align="left"):
        """items: (x, y, label) triples that share one style."""
        return (
            alt.Chart(pd.DataFrame(items, columns=["x", "y", "label"]))
            .mark_text(
                align=align, baseline="middle", fontSize=size, fontWeight=weight, color=color
            )
            .encode(x=x, y=y, text="label:N")
        )

    def rects(d, **mark):
        return alt.Chart(d).mark_rect(**mark).encode(x=x, x2="x2:Q", y=y, y2="y2:Q")

    names = cells.drop(columns=["x", "y"]).rename(columns={"cx": "x", "cy": "y"})
    names = names[names.label != ""]

    def values(d, weight):
        return (
            alt.Chart(d)
            .mark_text(baseline="middle", fontSize=12, fontWeight=weight)
            .encode(x=x, y=y, text="label:N", color=alt.Color("ink:N", scale=None))
        )

    edge = LEFT + CELL_W * len(BANDS)
    side = edge + 26
    brackets = pd.DataFrame(
        {
            "x": [edge + 12] * 3,
            "y": [TOP + 1, level_y + 1, younger_y + 1],
            "y2": [level_y - GAP - 1, younger_y - GAP - 1, height - 1],
            "color": [ss.PINE, ss.MIST, ss.BLUE],
        }
    )
    head = {b: LEFT + CELL_W * (i + 0.5) for i, b in enumerate(BANDS)}
    pooled = a.groupby("band").won.mean()
    key_y = TOP + 270
    swatch = 40
    legend = pd.DataFrame(
        [
            {
                "x": side + swatch * i,
                "x2": side + swatch * (i + 1),
                "y": key_y,
                "y2": key_y + 14,
                "fill": ss.diverging_color(i / 4),
            }
            for i in range(5)
        ]
    )
    fill = alt.Color("fill:N", scale=None)
    top, last = order[0], order[-1]
    layers = [
        rects(cells[cells.label != ""]).encode(color=fill),
        values(names[names.weight], "bold"),
        values(names[~names.weight], "normal"),
        text([(LEFT - 12, y0[s] + CELL_H / 2, s) for s in order], ss.INK, align="right"),
        text([(head[b], 14, b) for b in BANDS if b not in (YOUNG, OLD)], align="center"),
        text([(head[b], 14, b) for b in (YOUNG, OLD)], ss.INK, 16, "bold", "center"),
        text([(LEFT - 12, 14, "Age at the Games")], align="right"),
        alt.Chart(brackets)
        .mark_rule(strokeWidth=4)
        .encode(x=x, y=y, y2="y2:Q", color=alt.Color("color:N", scale=None)),
        text([(side, TOP + 14, f"{len(older)} sports")], ss.PINE, 24, "bold"),
        text(
            [
                (side, TOP + 42, "Ages 30-34 clearly ahead: they won"),
                (side, TOP + 60, "medals more often than ages 20-24"),
            ],
            ss.INK,
        ),
        text(
            [
                (side, TOP + 90, f"Largest ratio: {top.lower()},"),
                (side, TOP + 108, f"{rate.loc[top, OLD]:.0%} against {rate.loc[top, YOUNG]:.0%}"),
            ]
        ),
        text([(side, TOP + 142, "Clear gaps, each sex on its own")], ss.INK, 13, "bold"),
        text(
            [
                (
                    side,
                    TOP + 162,
                    f"Men: {men['clear_30_34']} for 30-34, {men['clear_20_24']} for 20-24",
                ),
                (
                    side,
                    TOP + 180,
                    f"Women: {women['clear_30_34']} for 30-34, {women['clear_20_24']} for 20-24",
                ),
            ]
        ),
        text([(side, level_y + 14, f"{len(level)} sports")], ss.SLATE, 24, "bold"),
        text(
            [
                (side, level_y + 42, "No clear gap: the difference"),
                (side, level_y + 60, "could be chance"),
            ],
            ss.INK,
        ),
        text(
            [
                (side, level_y + 96, "Counting every gap, however small,"),
                (side, level_y + 114, "ages 30-34 were ahead in:"),
            ]
        ),
        text(
            [
                (
                    side,
                    level_y + 138,
                    f"{total['lead_30_34']} of {total['sports_compared']} sports overall",
                ),
                (
                    side,
                    level_y + 156,
                    f"{women['lead_30_34']} of {women['sports_compared']} for women",
                ),
                (
                    side,
                    level_y + 174,
                    f"{men['lead_30_34']} of {men['sports_compared']} for men, under half",
                ),
            ],
            ss.INK,
        ),
        text([(side, younger_y + 14, f"{len(younger)} sports")], ss.BLUE, 24, "bold"),
        text(
            [
                (side, younger_y + 40, "Ages 20-24 clearly ahead"),
            ],
            ss.INK,
        ),
        text(
            [
                (side, younger_y + 68, f"Largest ratio: {last.lower()},"),
                (
                    side,
                    younger_y + 86,
                    f"{rate.loc[last, YOUNG]:.0%} against {rate.loc[last, OLD]:.0%}",
                ),
            ]
        ),
        text([(side, key_y - 34, "Medal rate against the")], ss.INK, 13, "bold"),
        text([(side, key_y - 16, "sport's own average")], ss.INK, 13, "bold"),
        rects(legend, stroke=ss.MIST).encode(color=fill),
        text([(side, key_y + 28, "None")]),
        text([(side + 2.5 * swatch, key_y + 28, "Average")], align="center"),
        text([(side + 5 * swatch, key_y + 28, "Double+")], align="right"),
        text([(side, key_y + 52, f"Blank: fewer than {MIN_CELL} athletes")]),
    ]

    chart = ss.finish(
        alt.layer(*layers).properties(width=width, height=height),
        title=[
            f"In {len(older)} Olympic sports, athletes in their early thirties clearly won medals",
            f"more often than those in their early twenties; the reverse was clear in only {len(younger)}",
        ],
        subtitle=[
            "Share of athletes who won at least one medal, by sport and age, Summer and Winter Games 1988-2016.",
            f"Within each block, sports are ordered by the ratio of the {OLD} rate to the {YOUNG} rate.",
        ],
        note=[
            "Clear = the gap passes a 95% significance test that treats athletes as independent. Allowing for team-mates "
            f"sharing results, the count is {clustered['clear_30_34']} against {clustered['clear_20_24']}.",
            f"Sports need {MIN_COMPARE} athletes in both compared bands: {len(order)} qualify and {len(dropped)} do not "
            f"({men['sports_compared']} qualify for men alone, {women['sports_compared']} for women alone).",
            "Each athlete counts once per sport per Games. Team medals count for every member. "
            f"Age is recorded for {coverage:.1%} of entries.",
            "Those still competing past 30 are a selected group, so this does not show that ageing improves anyone's chances.",
        ],
    )
    ss.save(chart, HERE)
    facts = {
        "sports_compared": len(order),
        "clear_30_34": len(older),
        "no_clear_gap": len(level),
        "clear_20_24": len(younger),
        "split_all": total,
        "split_men": men,
        "split_women": women,
        "split_allowing_for_team_mates": clustered,
        "largest_ratio": {
            "sport": top,
            "rate_30_34": round(float(rate.loc[top, OLD]), 4),
            "rate_20_24": round(float(rate.loc[top, YOUNG]), 4),
        },
        "largest_ratio_other_way": {
            "sport": last,
            "rate_20_24": round(float(rate.loc[last, YOUNG]), 4),
            "rate_30_34": round(float(rate.loc[last, OLD]), 4),
        },
        "clear_30_34_sports": older,
        "clear_20_24_sports": younger,
        "pooled_rate_by_band": {b: round(float(pooled[b]), 4) for b in BANDS},
        "age_coverage": round(coverage, 4),
        "athlete_games": len(a),
        "sports_left_out": dropped,
        "ratio_30_34_to_20_24": {s: round(float(v), 3) for s, v in test.ratio.items()},
        "no_clear_gap_sports": level,
        "rates": {
            s: {b: round(float(rate.loc[s, b]), 4) for b in BANDS if n.loc[s, b]} for s in order
        },
        "athletes": {s: {b: int(n.loc[s, b]) for b in BANDS} for s in order},
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
