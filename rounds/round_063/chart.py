"""Change in height at each roster position, shortest to tallest, before and after Sydney 2000."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
RANKS = list(range(1, 13))
NAMES = ["Shortest", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th"]
NAMES.append("Tallest")
SPORTS = ["Volleyball", "Basketball", "Handball", "Hockey", "Water Polo"]
Y = alt.Scale(domain=[-1.4, 6], nice=False)
Y_SMALL = alt.Scale(domain=[-1.8, 4.4], nice=False)
MINUS = "\u2212"


def signed(v: float) -> str:
    text = f"{abs(v):.1f}"
    return text if text == "0.0" else ("+" if v > 0 else MINUS) + text


def load() -> pd.DataFrame:
    d = pd.read_parquet("data/olympics.parquet")
    d = d[(d.season == "Summer") & d.year.between(1984, 2016) & d.sport.isin(SPORTS)]
    # Beach volleyball is filed under the sport "Volleyball".
    d = d[~d.event.str.contains("Beach")]
    return d.drop_duplicates(["id", "year", "sport"])


def teams(d: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """One row per team: heights at 12 evenly spaced roster positions."""
    rows, entered = [], {"before": 0, "after": 0}
    for (year, noc), g in d.groupby(["year", "noc"]):
        era = "before" if year < 2000 else "after"
        entered[era] += 1
        h = np.sort(g.height.dropna().to_numpy())
        if len(h) >= 10:
            at = np.interp(np.linspace(0, 1, 12), np.linspace(0, 1, len(h)), h)
            rows.append([year, noc, era, g.medal.notna().any(), *at])
    return pd.DataFrame(rows, columns=["year", "noc", "era", "medal", *RANKS]), entered


def compare(t: pd.DataFrame, rng: np.random.Generator) -> dict:
    a, b = (t.loc[t.era == e, RANKS].to_numpy() for e in ("before", "after"))

    def draw(m):
        return m[rng.integers(0, len(m), (4000, len(m)))].mean(axis=1)

    boot = draw(b) - draw(a)
    stretch = boot[:, 11] - boot[:, 0]
    change = b.mean(0) - a.mean(0)
    return dict(
        teams_before=len(a),
        teams_after=len(b),
        before_cm=a.mean(0),
        after_cm=b.mean(0),
        change_cm=change,
        shortest_ci95=np.percentile(boot[:, 0], [2.5, 97.5]),
        tallest_ci95=np.percentile(boot[:, 11], [2.5, 97.5]),
        stretch_cm=change[11] - change[0],
        stretch_ci95=np.percentile(stretch, [2.5, 97.5]),
    )


def lollipops(
    r: dict, color: str, x: alt.X, *, stem: float, head: int, opacity: float = 1.0, scale=Y
):
    f = pd.DataFrame({"rank": RANKS, "change": r["change_cm"], "zero": 0.0})
    y = alt.Y("change:Q", scale=scale, axis=None)
    base = alt.Chart(f)
    return f, [
        base.mark_rule(color=color, strokeWidth=stem, opacity=opacity).encode(
            x=x, y=alt.Y("zero:Q", scale=scale, axis=None), y2="change"
        ),
        base.mark_point(color=color, size=head, opacity=1).encode(x=x, y=y),
    ]


def main() -> None:
    ss.enable()
    rng = np.random.default_rng(63)
    d = load()
    res, entered = {}, {}
    for sport in SPORTS:
        for sex in "FM":
            t, n = teams(d[(d.sport == sport) & (d.sex == sex)])
            if (t.era == "before").any():
                res[sport, sex], entered[sport, sex] = compare(t, rng), n
                if (sport, sex) == ("Volleyball", "F"):
                    hero_teams = t
    hero = res["Volleyball", "F"]

    x = alt.X("rank:Q", scale=alt.Scale(domain=[0.4, 12.6], nice=False), axis=None)
    y = alt.Y("change:Q", scale=Y, axis=None)

    def words(at, height, text, size, color, weight="normal", align="left"):
        f = pd.DataFrame({"rank": [at], "change": [height], "t": [text]})
        mark = alt.Chart(f).mark_text(
            align=align, fontSize=size, color=color, fontWeight=weight, baseline="middle"
        )
        return mark.encode(x=x, y=y, text="t:N")

    zero = alt.Chart(pd.DataFrame({"change": [0]})).mark_rule(color=ss.SLATE).encode(y=y)

    # Main panel
    f, marks = lollipops(hero, ss.PINE, x, stem=9, head=620)
    f["t"] = f.change.map(signed)
    up, down = f[f.change >= 0], f[f.change < 0]
    main_layers = [zero, *marks]
    for part, dy in ((up, -26), (down, 26)):
        main_layers.append(
            alt.Chart(part)
            .mark_text(fontSize=17, fontWeight="bold", color=ss.PINE, dy=dy, baseline="middle")
            .encode(x=x, y=y, text="t:N")
        )
    lo, hi = (signed(v) for v in hero["shortest_ci95"])
    main_layers += [
        words(0.4, 5.3, "What changed in 2000: the libero", 17, ss.INK, "bold"),
        words(0.4, 4.8, "Sydney was the first Olympics with this role, a back-court", 14, ss.SLATE),
        words(0.4, 4.37, "defender who may not attack at the net, so reach counts", 14, ss.SLATE),
        words(0.4, 3.94, "for less than it does for an attacker.", 14, ss.SLATE),
        words(1.45, -0.62, f"No clear change: 95% interval {lo} to {hi} cm", 14, ss.SLATE),
    ]
    main_panel = alt.layer(*main_layers).properties(
        width=1240,
        height=340,
        title=alt.TitleParams(
            "Women's volleyball: change in height at each place in the team, cm",
            fontSize=17,
            color=ss.PINE,
            offset=6,
        ),
    )

    # Aligned rows: position names and the two mean heights
    cells = []
    for i, r in enumerate(RANKS):
        cells += [
            dict(rank=r, row=0, t=NAMES[i]),
            dict(rank=r, row=1, t=f"{hero['before_cm'][i]:.1f}"),
            dict(rank=r, row=2, t=f"{hero['after_cm'][i]:.1f}"),
        ]
    cells = pd.DataFrame(cells)
    row_y = alt.Y(
        "row:O",
        axis=alt.Axis(
            title=None,
            labelFontSize=13,
            labelExpr="['', '1984-1996, cm', '2000-2016, cm'][datum.value]",
        ),
    )
    table = alt.layer(
        *[
            alt.Chart(cells[cells.row.isin(rows)])
            .mark_text(fontSize=14, fontWeight=weight, color=color)
            .encode(x=x, y=row_y, text="t:N")
            for rows, weight, color in (([0], "bold", ss.INK), ([1, 2], "normal", ss.SLATE))
        ]
    ).properties(width=1240, height=78)

    # Comparison panels, same vertical scale in cm
    small = []
    for sport, sex, name in (
        ("Volleyball", "M", "Men's volleyball"),
        ("Basketball", "F", "Women's basketball"),
        ("Handball", "F", "Women's handball"),
        ("Hockey", "F", "Women's hockey"),
    ):
        r = res[sport, sex]
        color = ss.BLUE if sex == "M" else ss.SLATE
        f, marks = lollipops(r, color, x, stem=4, head=110, opacity=0.55, scale=Y_SMALL)
        y_small = alt.Y("change:Q", scale=Y_SMALL, axis=None)
        ends = pd.DataFrame(
            {
                "rank": [0.5, 12.5],
                "change": -1.45,
                "t": [
                    f"Shortest {signed(f.change.iloc[0])}",
                    f"Tallest {signed(f.change.iloc[-1])}",
                ],
            }
        )
        line = alt.Chart(pd.DataFrame({"change": [0]})).mark_rule(color=ss.SLATE).encode(y=y_small)
        layers = [line, *marks]
        for k, align in enumerate(("left", "right")):
            layers.append(
                alt.Chart(ends.iloc[[k]])
                .mark_text(align=align, fontSize=14, fontWeight="bold", color=color)
                .encode(x=x, y=y_small, text="t:N")
            )
        clear = r["stretch_ci95"][0] > 0
        small.append(
            alt.layer(*layers).properties(
                width=280,
                height=190,
                title=alt.TitleParams(
                    name,
                    subtitle="Stretched too, but less" if clear else "No clear stretch",
                    fontSize=15,
                    color=color if sex == "M" else ss.INK,
                    subtitleFontSize=13,
                    subtitlePadding=3,
                    offset=4,
                ),
            )
        )
    comparison = alt.hconcat(*small, spacing=40).properties(
        title=alt.TitleParams(
            "The same comparison in other teams, cm",
            subtitle="These four panels share one scale, smaller than the scale above.",
            subtitleFontSize=13,
            subtitlePadding=3,
            fontSize=17,
            offset=12,
        )
    )

    others = {k: v for k, v in res.items() if k[0] != "Volleyball"}
    men = [res[s, "M"]["stretch_cm"] for s in SPORTS[1:]]
    men_clear = [s for s in SPORTS[1:] if res[s, "M"]["stretch_ci95"][0] > 0]
    assert not men_clear and all(
        v["stretch_ci95"][0] < 0 < v["stretch_ci95"][1] for v in others.values()
    )
    c = hero["change_cm"]
    e = entered["Volleyball", "F"]
    small_before = [res[k]["teams_before"] for k in res]
    chart = ss.finish(
        alt.vconcat(alt.vconcat(main_panel, table, spacing=4), comparison, spacing=34),
        title=[
            f"Olympic women's volleyball teams have grown {c[11]:.0f} cm at the tall end",
            "and not at all at the short end",
        ],
        subtitle=[
            "Teammates lined up from shortest to tallest, then averaged across teams. "
            "Each stem is the change in average height",
            "at that place in the line, from the Summer Games of 1984-1996 to those of 2000-2016.",
        ],
        note=[
            f"Teams with at least 10 recorded heights: {hero['teams_before']} of {e['before']} women's volleyball teams "
            f"in 1984-1996 and {hero['teams_after']} of {e['after']} in 2000-2016. Beach volleyball is left out. "
            "Rosters larger or smaller than 12 are scaled to 12 places.",
            f"Stretch = change at the tall end minus change at the short end: {signed(hero['stretch_cm'])} cm in women's volleyball "
            f"(95% interval {signed(hero['stretch_ci95'][0])} to {signed(hero['stretch_ci95'][1])}), "
            f"{signed(res['Volleyball', 'M']['stretch_cm'])} in men's. Men's basketball, handball, hockey and water polo: "
            f"{signed(min(men))} to {signed(max(men))}, none clear.",
            "The timing fits the libero rule but does not prove it is the cause. Stops at 2016 because too few heights are recorded after that.",
        ],
    )
    ss.save(chart, HERE)

    def clean(v):
        if isinstance(v, np.ndarray):
            return [round(float(i), 2) for i in v]
        return round(float(v), 2) if isinstance(v, float) else v

    def shift(t):
        return clean(
            (t[t.era == "after"][RANKS].mean() - t[t.era == "before"][RANKS].mean()).to_numpy()
        )

    both = set(hero_teams[hero_teams.era == "before"].noc) & set(
        hero_teams[hero_teams.era == "after"].noc
    )
    g = hero_teams[hero_teams.noc.isin(both)].groupby(["era", "noc"])[RANKS].mean()
    facts = {
        "tallest_change_cm": round(float(c[11]), 2),
        "shortest_change_cm": round(float(c[0]), 2),
        "by_team_sport": {
            f"{s} {x}": {k: clean(v) for k, v in r.items()} | {"teams_entered": entered[s, x]}
            for (s, x), r in res.items()
        },
        "min_teams_before_any_sport": min(small_before),
        "women_volleyball_checks": {
            "medal_teams_only_change_cm": shift(hero_teams[hero_teams.medal]),
            "medal_teams_before_after": [
                int((hero_teams.medal & (hero_teams.era == k)).sum()) for k in ("before", "after")
            ],
            "without_1996_change_cm": shift(hero_teams[hero_teams.year != 1996]),
            "nations_in_both_eras": len(both),
            "nations_in_both_eras_change_cm": clean(
                (g.loc["after"] - g.loc["before"]).mean().to_numpy()
            ),
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
