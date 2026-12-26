"""From any medal to the full set: a funnel of Olympic medallists."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
COLORS = ["Gold", "Silver", "Bronze"]
# Famous athletes without the set: dataset id -> display name
NEAR = {
    87390: "Paavo Nurmi, Finland",
    69210: "Carl Lewis, United States",
    35550: "Birgit Fischer, Germany",
    18826: "Věra Čáslavská, Czechoslovakia",
    124146: "Franziska van Almsick, Germany",
    90007: "Merlene Ottey, Jamaica",
}
WIDTH, HEIGHT = 1360, 610
CENTRE, SPAN = 495, 620  # centre line and width of the widest stage, in px
BAR, TAPER, TOP = 74, 92, 10


def colour_counts():
    """Medals of each colour per athlete, 1896-2016."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    o = o[o.medal.notna() & (o.year <= 2016) & (o.year != 1906)]
    o = o[o.sport != "Art Competitions"]
    return o.groupby(["id", "medal"]).size().unstack(fill_value=0)[COLORS]


def main():
    ss.enable()
    c = colour_counts()
    n, full = c.sum(axis=1), (c > 0).all(axis=1)
    many = n >= 3
    # Chance of holding all three colours after n medals if each colour were equally likely
    odds = (1 - 3 * (2 / 3) ** n + 3 * (1 / 3) ** n)[many].mean()
    count = [len(c), int((n >= 2).sum()), int(many.sum()), int(full.sum())]
    rate = [100 * b / a for a, b in zip(count, count[1:])]
    f = {
        "medallists": count[0],
        "two_or_more_medals": count[1],
        "three_or_more_medals": count[2],
        "full_set": count[3],
        "one_in": round(count[0] / count[3], 1),
        "pct_with_second_medal": round(rate[0], 1),
        "pct_with_third_medal": round(rate[1], 1),
        "full_set_pct_of_three_or_more": round(rate[2], 1),
        "equal_odds_pct": round(100 * odds, 1),
        "near_misses": {v: {k: int(x) for k, x in c.loc[i].items()} for i, v in NEAR.items()},
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f)
    assert not full.loc[list(NEAR)].any()

    ex = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)
    ey = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)

    def text(rows, **mark):
        d = pd.DataFrame(rows, columns=["x", "y", "t"])
        return alt.Chart(d).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    half = [SPAN * k / count[0] / 2 for k in count]
    tops = [TOP + i * (BAR + TAPER) for i in range(4)]
    layers = []
    for i in range(3):
        d = pd.DataFrame(
            {
                "x": [CENTRE - half[i], CENTRE - half[i + 1]],
                "x2": [CENTRE + half[i], CENTRE + half[i + 1]],
                "y": [tops[i] + BAR, tops[i + 1]],
            }
        )
        layers.append(
            alt.Chart(d)
            .mark_area(orient="horizontal", color=ss.BLUE, opacity=0.16)
            .encode(x=ex, x2="x2", y=ey)
        )
    for i in range(4):
        d = pd.DataFrame(
            {
                "x": [CENTRE - half[i]],
                "x2": [CENTRE + half[i]],
                "y": [tops[i]],
                "y2": [tops[i] + BAR],
            }
        )
        color = ss.INK if i == 3 else ss.BLUE
        layers.append(alt.Chart(d).mark_rect(color=color).encode(x=ex, x2="x2", y=ey, y2="y2"))

    stage = ["Won a medal", "Won two or more", "Won three or more", "Won all three colours"]
    for i in range(4):
        y = tops[i] + BAR / 2
        layers.append(text([(0, y - 14, stage[i])], align="left", fontSize=15, fontWeight="bold"))
        layers.append(
            text(
                [(0, y + 12, f"{count[i]:,}")],
                align="left",
                fontSize=26 if i < 3 else 32,
                fontWeight="bold",
                color=ss.BLUE if i < 3 else ss.INK,
            )
        )
    step = [
        f"{rate[0]:.0f}% won another medal",
        f"{rate[1]:.0f}% of those won a third",
        f"{rate[2]:.0f}% of those have gold, silver and bronze",
    ]
    for i, s in enumerate(step):
        x = CENTRE + max(half[i + 1], 0) + (half[i] - half[i + 1]) * 0.5 + 22
        x = CENTRE if i == 0 else x
        layers.append(
            text(
                [(x, tops[i] + BAR + TAPER / 2, s)],
                align="center" if i == 0 else "left",
                fontSize=15,
                fontWeight="bold",
                color=ss.INK,
            )
        )

    rx, cols = 880, [1235, 1295, WIDTH]
    layers.append(
        text(
            [(rx, 22, "Most serial winners never complete the set")],
            align="left",
            fontSize=17,
            fontWeight="bold",
        )
    )
    body = [
        f"{rate[2]:.0f}% of athletes with three or more medals have all three",
        "colours. If every medal were equally likely to be gold,",
        f"silver or bronze, {f['equal_odds_pct']:.0f}% would. Winners tend to repeat a colour.",
    ]
    layers.append(
        text(
            [(rx, 50 + 22 * i, s) for i, s in enumerate(body)],
            align="left",
            fontSize=14,
            color=ss.SLATE,
        )
    )
    ty = 200
    layers.append(
        text(
            [(rx, ty, "Great careers, one colour missing")],
            align="left",
            fontSize=17,
            fontWeight="bold",
        )
    )
    layers.append(
        text(
            [(x, ty + 38, k) for x, k in zip(cols, COLORS)],
            align="right",
            fontSize=13,
            color=ss.SLATE,
        )
    )
    who, some, none, lines = [], [], [], []
    for i, (k, label) in enumerate(NEAR.items()):
        y = ty + 76 + 40 * i
        who.append((rx, y, label))
        lines.append(y - 20)
        for x, col in zip(cols, COLORS):
            (some if c.loc[k, col] else none).append((x, y, str(c.loc[k, col])))
    layers.append(
        alt.Chart(pd.DataFrame({"x": rx, "x2": WIDTH, "y": lines}))
        .mark_rule(color=ss.MIST)
        .encode(x=ex, x2="x2", y=ey)
    )
    layers.append(text(who, align="left", fontSize=15))
    layers.append(text(some, align="right", fontSize=15, color=ss.SLATE))
    layers.append(text(none, align="right", fontSize=20, fontWeight="bold", color=ss.INK))

    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=[
            f"Only 1 in {f['one_in']:.0f} Olympic medallists has won gold, silver and bronze.",
            "Carl Lewis and Paavo Nurmi never did",
        ],
        subtitle=[
            "Athletes who won a medal at the Summer or Winter Games, 1896-2016, and how many got "
            "further.",
            "The width of each bar shows the number of athletes.",
        ],
        note=[
            "Medals from all events and all of an athlete's Games count, team medals included. "
            "The 1906 Games and Art Competitions are left out.",
            "Stops at 2016 because many athletes have a new identity number in later data, which "
            "would split their medals. Later medals may have completed some sets.",
            "Birgit Fischer's medals include those won for East Germany.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
