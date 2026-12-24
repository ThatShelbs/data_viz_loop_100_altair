"""Height lineup: men of the biggest Olympic sports stand beside the average woman basketball player."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MIN_MEN = 500
HER = "Women's basketball"
ALL_WOMEN = "All women"

WIDTH, PX_PER_CM = 1480, 2.0
Y_DOMAIN = [-46, 262]

# Right half of the body: (u, v), u = share of the body's half width, v = share of height.
BODY = [(0, 0.47), (0.05, 0.47), (0.08, 0.40), (0.10, 0.20), (0.10, 0.05), (0.08, 0), (0.08, 0)]
BODY += [(0.50, 0), (0.58, 0), (0.57, 0.02), (0.46, 0.045), (0.42, 0.08), (0.50, 0.19)]
BODY += [(0.48, 0.28), (0.60, 0.40), (0.63, 0.49), (0.57, 0.60), (0.63, 0.695), (0.67, 0.695)]
BODY += [(0.73, 0.62), (0.76, 0.50), (0.72, 0.44), (0.74, 0.395), (0.84, 0.378), (0.95, 0.395)]
BODY += [(0.97, 0.45), (0.95, 0.51), (1.0, 0.61), (1.0, 0.71), (1.0, 0.79), (0.88, 0.825)]
BODY += [(0.62, 0.838)]
# Neck and head keep natural proportions on screen: (s, v), s = horizontal distance / height.
HEAD = [(0.031, 0.848), (0.027, 0.865), (0.028, 0.880)]
HEAD += [(0.048 * np.cos(a), 0.935 + 0.065 * np.sin(a)) for a in np.radians(range(-32, 90, 12))]


def outline(half, h, aspect):
    """Smooth closed outline in data units; x is linear in half, the body's half width."""
    right = [(u * half, v) for u, v in BODY] + [(s * h * aspect, v) for s, v in HEAD]
    p = np.array(right + [(-x, v) for x, v in right[::-1]])
    for _ in range(4):
        q = np.roll(p, -1, axis=0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], axis=1).reshape(-1, 2)
    return p * [1, h / p[:, 1].max()]


def area(p):
    x, y = p.T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def half_width(target, h, aspect):
    """Half width that gives the figure exactly the target area (area is linear in half width)."""
    a0, a1 = (area(outline(k, h, aspect)) for k in (0.3, 0.4))
    return 0.3 + 0.1 * (target - a0) / (a1 - a0)


def main():
    ss.enable()
    alt.data_transformers.disable_max_rows()
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year.between(2000, 2016)]
    every_man = o[o.sex == "M"].groupby("id").height.count()
    d = o[o.height.notna()]
    s = d.groupby(["id", "sex", "sport"], as_index=False)[["height", "weight"]].mean()
    people = d.groupby(["id", "sex"], as_index=False)[["height", "weight"]].mean()
    men, women = people[people.sex == "M"], people[people.sex == "F"]
    her = s[(s.sport == "Basketball") & (s.sex == "F")]
    level = her.height.mean()

    f_sports = s[s.sex == "F"].groupby("sport").height.mean().sort_values(ascending=False)
    m = s[s.sex == "M"].groupby("sport")
    m = m.agg(
        n=("id", "size"),
        h=("height", "mean"),
        w=("weight", "mean"),
        shorter=("height", lambda x: 100 * (x < level).mean()),
    ).reset_index()
    big = m[m.n >= MIN_MEN].assign(kind=lambda t: np.where(t.h < level, "below", "above"))
    extra = [
        {"sport": HER, "n": len(her), "h": level, "w": her.weight.mean(), "kind": "her"},
        {
            "sport": ALL_WOMEN,
            "n": len(women),
            "h": women.height.mean(),
            "w": women.weight.mean(),
            "kind": "all",
        },
    ]
    g = pd.concat([big, pd.DataFrame(extra)]).sort_values("h").reset_index(drop=True)
    g["x"] = np.arange(len(g)) + 0.5

    facts = {
        "her_mean_cm": round(level, 1),
        "her_n": len(her),
        "men_n": len(men),
        "men_shorter_pct": round(100 * (men.height < level).mean()),
        "men_shorter_or_183_pct": round(100 * (men.height <= 183).mean()),
        "men_shorter_than_average_woman_pct": round(
            100 * (men.height < women.height.mean()).mean()
        ),
        "men_mean_cm": round(men.height.mean(), 1),
        "women_mean_cm": round(women.height.mean(), 1),
        "sex_gap_cm": round(men.height.mean() - women.height.mean(), 1),
        "basketball_gap_cm": round(level - women.height.mean(), 1),
        "tallest_womens_sport": f_sports.index[0],
        "womens_sports": len(f_sports),
        "second_tallest_womens_sport": f_sports.index[1],
        "second_tallest_womens_sport_cm": round(f_sports.iloc[1], 1),
        "big_sports": len(big),
        "big_sports_below": int((big.h < level).sum()),
        "all_sports": len(m),
        "all_sports_below": int((m.h < level).sum()),
        "male_basketball_cm": round(big.set_index("sport").h["Basketball"], 1),
        "men_with_height_pct": round(100 * (every_man > 0).mean()),
        "groups": json.loads(g.drop(columns="x").round(1).to_json(orient="records")),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))

    # Body width is solved so that figure area is exactly proportional to mean weight.
    aspect = PX_PER_CM / (WIDTH / len(g))
    big_one = g.loc[g.w.idxmax()]
    per_kg = area(outline(0.465, big_one.h, aspect)) / big_one.w
    parts = []
    for r in g.itertuples():
        p = outline(half_width(per_kg * r.w, r.h, aspect), r.h, aspect)
        assert np.isclose(area(p), per_kg * r.w)
        f = pd.DataFrame({"x": r.x + p[:, 0], "y": p[:, 1]})
        parts.append(f.assign(o=range(len(f)), id=r.sport, kind=r.kind))
    fig = pd.concat(parts)

    sx = alt.Scale(domain=[0, len(g)], nice=False)
    sy = alt.Scale(domain=Y_DOMAIN, nice=False)
    ex = alt.X("x:Q", scale=sx, axis=None)
    ey = alt.Y(
        "y:Q",
        scale=sy,
        axis=alt.Axis(values=[0, 50, 100, 150, 200], labelExpr="datum.value + ' cm'", title=None),
    )

    def figures(kinds, color, opacity):
        return (
            alt.Chart(fig[fig.kind.isin(kinds)])
            .mark_line(filled=True, fill=color, strokeWidth=0, fillOpacity=opacity)
            .encode(x=ex, y=ey, detail="id:N", order="o:Q")
        )

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "center", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    at = g.set_index("sport")
    hx = at.x[HER]
    ax = at.x[ALL_WOMEN]
    line = pd.DataFrame({"x": [0.0], "x2": [len(g)], "y": [level]})
    rule = (
        alt.Chart(line)
        .mark_rule(color=ss.PINE, strokeWidth=1.5, strokeDash=[6, 4])
        .encode(x=ex, x2="x2", y=ey)
    )
    pointer = (
        alt.Chart(pd.DataFrame({"x": [hx], "y": [level + 3], "y2": [258]}))
        .mark_rule(color=ss.PINE, strokeWidth=1.5)
        .encode(x=ex, y=ey, y2="y2")
    )
    label = {HER: "Women's\nbasketball", ALL_WOMEN: "All women\nOlympians"}
    males = g[g.kind.isin(["below", "above"])]
    hers = g[g.kind.isin(["her", "all"])]
    bold = {"fontWeight": "bold"}
    chart = alt.layer(
        figures(["above", "all"], ss.WHITE, 1),
        figures(["below"], ss.BLUE, 1),
        figures(["above"], ss.BLUE, 0.35),
        figures(["all"], ss.PINE, 0.45),
        figures(["her"], ss.PINE, 1),
        rule,
        *[
            text(
                [(r.x, 0.76 * r.h, f"{r.h:.0f}") for r in g[g.kind.isin(kinds)].itertuples()],
                fontSize=18,
                color=color,
                **bold,
            )
            for kinds, color in ((["below", "her"], ss.WHITE), (["above", "all"], ss.INK))
        ],
        pointer,
        text(
            [(r.x, -8.5, r.sport.replace("Ice Hockey", "Ice hockey")) for r in males.itertuples()],
            fontSize=12.5,
            **bold,
        ),
        text(
            [(r.x, -8.5, label[r.sport]) for r in hers.itertuples()],
            fontSize=12.5,
            color=ss.PINE,
            **bold,
        ),
        text(
            [(r.x, -38, f"{r.shorter:.0f}%") for r in males.itertuples()],
            fontSize=14,
            color=ss.SLATE,
        ),
        text(
            [
                (
                    0.05,
                    -28,
                    "Share of men in each sport who are shorter than the average woman in basketball",
                )
            ],
            align="left",
            fontSize=13,
            color=ss.SLATE,
            **bold,
        ),
        text(
            [(hx - 0.1, 254, "The average woman in Olympic basketball")],
            align="right",
            fontSize=17,
            color=ss.PINE,
            **bold,
        ),
        text(
            [
                (
                    hx - 0.1,
                    242,
                    f"{level:.0f} cm: taller than the average man in {facts['big_sports_below']} "
                    f"of these {facts['big_sports']} sports,\n"
                    f"and in {facts['all_sports_below']} of all {facts['all_sports']} men's sports",
                )
            ],
            align="right",
            fontSize=14,
            color=ss.SLATE,
        ),
        text(
            [(0.05, 254, "At the extreme, sport can matter as much as sex")],
            align="left",
            fontSize=17,
            **bold,
        ),
        text(
            [
                (
                    0.05,
                    242,
                    f"{facts['tallest_womens_sport']} has the tallest average of any women's sport:\n"
                    f"{facts['basketball_gap_cm']:.0f} cm above the average woman Olympian.\n"
                    f"Men average {facts['sex_gap_cm']:.0f} cm more than women.",
                )
            ],
            align="left",
            fontSize=14,
            color=ss.SLATE,
        ),
    ).properties(width=WIDTH, height=PX_PER_CM * (Y_DOMAIN[1] - Y_DOMAIN[0]))
    chart = ss.finish(
        chart,
        title=(
            "The average woman in Olympic basketball is taller than "
            f"{facts['men_shorter_pct']}% of Olympic men"
        ),
        subtitle=[
            "Average height in cm, Summer and Winter Games 2000-2016. Blue: men in the "
            f"{facts['big_sports']} sports with at least {MIN_MEN} male athletes, shortest to "
            "tallest. Green: women.",
            "Dark blue: shorter than the average woman in basketball. Pale blue: taller. Figure height "
            "shows average height; figure area shows average weight.",
        ],
        note=[
            f"The {facts['men_shorter_pct']}% covers {len(men):,} men across all sports, each counted "
            f"once; {facts['men_with_height_pct']}% of male athletes have a recorded height. "
            f"Women's basketball: {len(her)} players, average {level:.1f} cm.",
            "Heights are recorded in whole centimetres. Counting men listed at exactly 183 cm as "
            f"shorter would make it {facts['men_shorter_or_183_pct']}%. Stops at 2016 because few "
            "heights are recorded after that.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
