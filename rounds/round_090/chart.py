"""Boat plan: how often each member of an Olympic rowing eight is the oldest aboard."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
WIDTH, HEIGHT = 1290, 756
CREW = ["sex", "year", "team"]
SEATS = [235] + [355 + 107 * i for i in range(8)]
SEAT_NAMES = [
    "Coxswain",
    "Lightest rower",
    "2nd",
    "3rd",
    "4th",
    "5th",
    "6th",
    "7th",
    "Heaviest rower",
]
AREA_PER_KG = 64
MIN_GAP = 5  # kg between the lightest and the next: below this the coxswain is not certain


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    first = o[o.season == "Summer"].groupby("id").year.min()
    o = o[(o.sport == "Rowing") & o.year.between(1960, 2016)]
    o = o[o.event.str.contains("Coxed Eights")].copy()
    o["returning"] = o.year > o.id.map(first)
    entered = o.drop_duplicates(CREW)
    g = o.groupby(CREW)
    full = (g.id.transform("size") == 9) & (g.weight.transform("count") == 9)
    f = o[full & (g.age.transform("count") == 9)].sort_values([*CREW, "weight", "height", "id"])
    f["seat"] = f.groupby(CREW).cumcount()
    w = f.pivot(index=CREW, columns="seat", values="weight")
    sure = (w[1] - w[0] >= MIN_GAP).rename("sure").reset_index()
    f = f.merge(sure, on=CREW)
    f = f[f.sure].copy()
    f["top"] = (f.age == f.groupby(CREW).age.transform("max")).astype(float)
    f["oldest"] = f.top / f.groupby(CREW).top.transform("sum")  # a tie is split equally
    return entered, f


def summary(f):
    cox = f[f.seat == 0].set_index(CREW)
    rowers = f[f.seat > 0].groupby(CREW).age.mean()
    return {
        "crews": len(cox),
        "cox_oldest_pct": round(100 * cox.oldest.mean(), 1),
        "cox_oldest_or_tied_crews": int(cox.top.sum()),
        "cox_oldest_alone_crews": int((cox.oldest == 1).sum()),
        "cox_age": round(cox.age.mean(), 1),
        "rower_age": round(rowers.mean(), 1),
        "age_gap": round((cox.age - rowers).mean(), 1),
        "cox_weight": round(cox.weight.mean(), 1),
        "rower_weight": round(f[f.seat > 0].weight.mean(), 1),
    }


def main():
    ss.enable()
    entered, everyone = load()
    now, before = everyone[everyone.year >= 1988], everyone[everyone.year < 1988]
    s_now, s_before = summary(now), summary(before)
    seats = now.groupby(["sex", "seat"])[["oldest", "age", "weight"]].mean().reset_index()

    shapes, lines, discs, texts = [], [], [], []

    def say(x, y, s, color=ss.INK, size=14, weight="normal", align="left"):
        texts.append((x, y, s, color, size, weight, align))

    for sex, top, name in [("F", 0, "Women's eight"), ("M", 325, "Men's eight")]:
        color = ss.SEX[sex]
        d = seats[seats.sex == sex].sort_values("seat")
        crews = int((now[now.sex == sex].seat == 0).sum())
        say(0, top + 14, name, color, 20, "bold")
        say(154 if sex == "F" else 124, top + 15, f"{crews} crews", ss.SLATE)
        mid = top + 128
        # Hull: a long lens, pointed at both ends, as the upper and lower edge at each x
        xs = np.linspace(150, WIDTH, 90)
        t = (xs - 150) / (WIDTH - 150)
        half = 55 * (1 - np.abs(2 * t - 1) ** 5) ** 0.8
        for x, h in zip(xs, half):
            shapes.append({"x": x, "y": mid - h, "y2": mid + h, "boat": sex})
        for i, r in enumerate(d.itertuples()):
            x = SEATS[i]
            if i:
                side = -1 if i % 2 else 1
                end = (x - 26, mid + side * 88)
                lines.append((x, mid + side * 40, x - 17, mid + side * 76, 2.5))
                lines.append((x - 17, mid + side * 76, *end, 9))
            discs.append(
                {"x": x, "y": mid, "area": r.weight * AREA_PER_KG, "who": sex if i == 0 else "row"}
            )
            tone, bold = (color, "bold") if i == 0 else (ss.INK, "normal")
            share = f"{100 * r.oldest:.0f}%"
            say(x, mid, share, ss.WHITE if i == 0 else ss.INK, 22 if i == 0 else 17, bold, "center")
            for dy, s in [(110, SEAT_NAMES[i]), (133, f"{r.age:.1f}"), (156, f"{r.weight:.0f} kg")]:
                say(x, mid + dy, s, tone, 14, bold, "center")
        for dy, s in [(-18, "How often this"), (0, "person is the"), (18, "oldest aboard")]:
            say(0, mid + dy, s, ss.SLATE, 14, "bold")
        for dy, s in [(110, "Crew member"), (133, "Average age"), (156, "Average weight")]:
            say(0, mid + dy, s, ss.SLATE)

    cox = now[now.seat == 0]
    back, new = cox[cox.returning], cox[~cox.returning]
    rowers = now[now.seat > 0]
    rowers_back, rowers_new = rowers[rowers.returning], rowers[~rowers.returning]

    def pct(d):
        return 100 * d.oldest.mean()

    star = cox.loc[cox.age.idxmax()]
    mates = now[(now.sex == star.sex) & (now.year == star.year) & (now.team == star.team)]
    mates_age = mates[mates.seat > 0].age.mean()
    blocks = [
        (
            f"By chance it would be {100 / 9:.0f}%",
            "With nine people aboard, each would be the",
            "oldest in one crew out of nine.",
        ),
        (
            "Oldest more often, new or returning",
            f"At a first Games: coxswain {pct(new):.0f}%, each rower {pct(rowers_new):.0f}%.",
            f"Back for another: coxswain {pct(back):.0f}%, each rower {pct(rowers_back):.0f}%.",
        ),
        (
            f"Aged {star.age:.0f} at Rio {star.year}",
            "Lesley Thompson-Willie steered Canada's women.",
            f"Her eight rowers averaged {mates_age:.0f}.",
        ),
    ]
    assert "Thompson-Willie" in star["name"] and star.team == "Canada"
    lines.append((0, 664, WIDTH, 664, 1))
    for x, (head, a, b) in zip([0, 440, 880], blocks):
        say(x, 698, head, size=16, weight="bold")
        say(x, 724, a, ss.SLATE)
        say(x, 744, b, ss.SLATE)

    sx, sy = alt.Scale(domain=[0, WIDTH], nice=False), alt.Scale(domain=[HEIGHT, 0], nice=False)
    x, y = alt.X("x:Q", scale=sx, axis=None), alt.Y("y:Q", scale=sy, axis=None)
    hull = alt.Chart(pd.DataFrame(shapes)).encode(x=x, y=y, y2="y2:Q", detail="boat:N")
    layers = [hull.mark_area(color=ss.MIST, opacity=0.75, line=False)]
    ln = pd.DataFrame(lines, columns=["x", "y", "x2", "y2", "w"])
    for w, d in ln.groupby("w"):
        rule = alt.Chart(d).mark_rule(
            color=ss.MIST if w == 1 else ss.SLATE, opacity=1 if w == 1 else 0.45, strokeWidth=w
        )
        layers.append(rule.encode(x=x, y=y, x2="x2:Q", y2="y2:Q"))
    dd = pd.DataFrame(discs)
    for who, color in [("row", ss.WHITE), ("F", ss.PINE), ("M", ss.BLUE)]:
        mark = alt.Chart(dd[dd.who == who]).mark_circle(color=color, opacity=1)
        layers.append(mark.encode(x=x, y=y, size=alt.Size("area:Q", scale=None)))
    tx = pd.DataFrame(texts, columns=["x", "y", "s", "color", "size", "weight", "align"])
    for (color, size, weight, align), d in tx.groupby(["color", "size", "weight", "align"]):
        mark = alt.Chart(d[["x", "y", "s"]]).mark_text(
            color=color, fontSize=size, fontWeight=weight, align=align, baseline="middle"
        )
        layers.append(mark.encode(x=x, y=y, text="s:N"))

    each = cox.groupby("id").oldest.mean().mean()
    total = int((entered.year >= 1988).sum())
    chart = ss.finish(
        alt.layer(*layers).properties(width=WIDTH, height=HEIGHT),
        title=[
            "The coxswain, the lightest person in an Olympic rowing eight,",
            f"is the oldest aboard {s_now['cox_oldest_pct']:.0f}% of the time",
        ],
        subtitle=[
            "Eight rowers and the coxswain who steers them, Summer Games 1988-2016. Bigger circle = heavier person.",
            "Rowers are lined up from lightest to heaviest, not in their real seats, which the data does not record.",
        ],
        note=[
            f"{s_now['crews']} of the {total} crews entered: those with exactly nine people listed, all with age and weight. "
            f"The coxswain is taken to be the lightest, by at least {MIN_GAP} kg.",
            "When two or more people share the highest age in whole years, the crew is split equally between them. "
            f"Counting each of the {cox.id.nunique()} coxswains once, at their average, gives {100 * each:.0f}%.",
        ],
    )
    ss.save(chart, HERE)
    regular = cox.groupby("id").size()
    facts = {
        "period_1988_2016": s_now,
        "period_1960_1984": s_before,
        "chance_pct": round(100 / 9, 1),
        "times_chance": round(cox.oldest.mean() * 9, 1),
        "crews_entered_1988_2016": total,
        "different_coxswains": int(cox.id.nunique()),
        "cox_oldest_pct_each_coxswain_once": round(100 * each, 1),
        "returning_cox": {"crews": len(back), "oldest_pct": round(pct(back), 1)},
        "first_time_cox": {"crews": len(new), "oldest_pct": round(pct(new), 1)},
        "returning_rowers": {"rowers": len(rowers_back), "oldest_pct": round(pct(rowers_back), 1)},
        "first_time_rowers": {"rowers": len(rowers_new), "oldest_pct": round(pct(rowers_new), 1)},
        "coxswain_times_rower": {
            "first_time": round(pct(new) / pct(rowers_new), 1),
            "returning": round(pct(back) / pct(rowers_back), 1),
        },
        "returning_share_pct": {
            "coxswains": round(100 * cox.returning.mean(), 1),
            "rowers": round(100 * now[now.seat > 0].returning.mean(), 1),
        },
        "returning_age": {
            "coxswains": round(back.age.mean(), 1),
            "rowers": round(now[(now.seat > 0) & now.returning].age.mean(), 1),
        },
        "most_games_by_one_coxswain": int(regular.max()),
        "women": summary(now[now.sex == "F"]),
        "men": summary(now[now.sex == "M"]),
        "oldest_coxswain": {
            "name": star["name"],
            "age": int(star.age),
            "year": int(star.year),
            "rowers_mean_age": round(mates_age, 1),
        },
        "seats": [
            {
                "sex": r.sex,
                "seat": SEAT_NAMES[r.seat],
                "oldest_pct": round(100 * r.oldest, 1),
                "age": round(r.age, 1),
                "weight": round(r.weight, 1),
            }
            for r in seats.itertuples()
        ],
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, ensure_ascii=False), "utf-8")


if __name__ == "__main__":
    main()
