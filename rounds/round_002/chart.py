"""Share of medals won by the shortest, middle and tallest third of each weight class."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
HEROES = {"Taekwondo": ss.BLUE, "Weightlifting": ss.INK}
CONTEXT = ["Boxing", "Judo", "Wrestling"]
THIRDS = ["shortest", "middle", "tallest"]
START = 2000  # taekwondo's first Games as a medal sport: every sport is compared from here


def load(first: int = START, last: int = 2016) -> tuple[pd.DataFrame, dict]:
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[(d.season == "Summer") & d.year.between(first, last)]
    d = d[d.sport.isin([*HEROES, *CONTEXT])]
    # Many top classes have no weight cap, so a shared weight does not hold there.
    top = d.event.str.contains("Heavyweight|Open Class")
    capped = d.event.str.contains("Light-Heavy|Middle-Heavy|Half-Heavy")
    d = d[~top | capped]
    coverage = d.groupby("sport").height.apply(lambda s: s.notna().mean())
    d = d.dropna(subset=["height"]).copy()
    field = d.groupby(["games", "event"])
    d["field"] = field.ngroup()
    position = (field.height.rank() - 0.5) / field.id.transform("size")
    d["third"] = np.minimum((position * 3).astype(int), 2)
    d["win"] = d.medal.notna().astype(int)
    d["gap_cm"] = d.height - field.height.transform("mean")
    return d, coverage.to_dict()


def shares(d: pd.DataFrame) -> pd.DataFrame:
    """Medal share per third, with a 95% interval from resampling whole competitions."""
    rng = np.random.default_rng(2)
    rows = []
    for sport, s in d.groupby("sport"):
        wins = s.pivot_table(index="field", columns="third", values="win", aggfunc="sum")
        wins = wins.reindex(columns=[0, 1, 2]).fillna(0).to_numpy()
        draws = rng.integers(0, len(wins), (5000, len(wins)))
        boot = wins[draws].sum(axis=1)
        boot = boot / boot.sum(axis=1, keepdims=True)
        lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
        gap_lo, gap_hi = np.percentile(boot[:, 2] - boot[:, 0], [2.5, 97.5])
        for t in range(3):
            part = s[s.third == t]
            rows.append(
                dict(sport=sport, third=t, medals=int(wins[:, t].sum()), n=len(part))
                | dict(share=wins[:, t].sum() / wins.sum(), lo=lo[t], hi=hi[t])
                | dict(field_share=len(part) / len(s), gap_cm=part.gap_cm.mean())
                | dict(tall_minus_short_lo=gap_lo, tall_minus_short_hi=gap_hi)
            )
    return pd.DataFrame(rows)


def main() -> None:
    ss.enable()
    d, coverage = load()
    r = shares(d)
    r["label"] = (r.share * 100).round().astype(int).astype(str) + "%"
    pct = {(a.sport, a.third): a.label for a in r.itertuples()}
    gaps = d.groupby("third").gap_cm.mean()
    n = d.groupby("sport").size()
    min_cover = min(coverage.values())

    x = alt.X(
        "third:Q",
        scale=alt.Scale(domain=[-0.42, 2.72], nice=False),
        axis=alt.Axis(
            values=[0, 1, 2],
            grid=False,
            title=None,
            labelFontSize=15,
            labelColor=ss.INK,
            labelLineHeight=20,
            labelExpr=(
                f"[['Shortest third','{abs(gaps[0]):.0f} cm below class average'],"
                "['Middle third','at class average'],"
                f"['Tallest third','{gaps[2]:.0f} cm above class average']][datum.value]"
            ),
        ),
    )
    y_scale = alt.Scale(domain=[0, 0.65], nice=False)
    y_axis = alt.Axis(
        format=".0%",
        values=[0, 0.2, 0.4, 0.6],
        title="Share of the sport's medals",
        labelFontSize=13,
    )
    y = alt.Y("share:Q", scale=y_scale, axis=y_axis)
    hero = r[r.sport.isin(HEROES)]
    colour = alt.Color("sport:N", scale=ss.fixed(HEROES), legend=None)

    even = pd.DataFrame(
        {"third": [-0.42], "share": [1 / 3], "end": [2.03], "label": ["Even share: 33%"]}
    )
    layers = [
        alt.Chart(even).mark_rule(strokeDash=[5, 4], color=ss.SLATE).encode(x=x, x2="end", y=y),
        alt.Chart(even)
        .mark_text(align="left", dy=-10, fontSize=13, color=ss.SLATE)
        .encode(x=x, y=y, text="label"),
        alt.Chart(hero)
        .mark_area(opacity=0.12)
        .encode(x=x, y=alt.Y("lo:Q", scale=y_scale, axis=y_axis), y2="hi", color=colour),
        alt.Chart(r[r.sport.isin(CONTEXT)])
        .mark_line(color=ss.SLATE, opacity=0.4, strokeWidth=2)
        .encode(x=x, y=y, detail="sport"),
        alt.Chart(hero).mark_line(strokeWidth=5).encode(x=x, y=y, color=colour),
        alt.Chart(hero).mark_point(size=170, opacity=1).encode(x=x, y=y, color=colour),
    ]
    # Weightlifting's first label drops below its point to stay clear of the even-share rule.
    for sport, drop, side in (("Taekwondo", 0, 22), ("Weightlifting", 9, -20)):
        for third, place in ((0, dict(align="right", dx=-14, dy=drop)), (1, dict(dy=side))):
            layers.append(
                alt.Chart(hero[(hero.sport == sport) & (hero.third == third)])
                .mark_text(fontSize=17, fontWeight="bold", color=HEROES[sport], **place)
                .encode(x=x, y=y, text="label")
            )
    ends = [
        (0.505, "Taekwondo: " + pct["Taekwondo", 2], ss.BLUE, 20, "bold"),
        (0.468, "as many as the other two", ss.SLATE, 14, "normal"),
        (0.442, "thirds put together", ss.SLATE, 14, "normal"),
        (0.282, "Weightlifting: " + pct["Weightlifting", 2], ss.INK, 20, "bold"),
        (0.247, "within the margin of error", ss.SLATE, 14, "normal"),
        (0.221, "of an even share", ss.SLATE, 14, "normal"),
        (0.172, f"Grey lines: boxing {pct['Boxing', 2]},", ss.SLATE, 14, "normal"),
        (
            0.146,
            f"wrestling {pct['Wrestling', 2]}, judo {pct['Judo', 2]}",
            ss.SLATE,
            14,
            "normal",
        ),
    ]
    for at, text, color, size, weight in ends:
        layers.append(
            alt.Chart(pd.DataFrame({"third": [2.07], "share": [at], "label": [text]}))
            .mark_text(align="left", fontSize=size, fontWeight=weight, color=color)
            .encode(x=x, y=y, text="label")
        )

    early = shares(load(1960, 1996)[0])
    early = early[early.sport == "Weightlifting"].set_index("third")
    title = [
        f"In the same weight class, the tallest third won {pct['Taekwondo', 2]} of taekwondo",
        f"medals but {pct['Weightlifting', 2]} of weightlifting medals",
    ]
    chart = ss.finish(
        alt.layer(*layers).properties(width=1080, height=560),
        title=title,
        subtitle=[
            "Share of medals won by the shortest, middle and tallest third of entrants in each weight class,",
            "Summer Games 2000-2016. Shaded bands are 95% intervals.",
        ],
        note=[
            "Data starts in 2000, taekwondo's first Games as a medal sport, and stops at 2016 because too few heights are recorded after that.",
            f"Entries with a recorded height: taekwondo {n['Taekwondo']:,}, weightlifting {n['Weightlifting']:,}, "
            f"boxing {n['Boxing']:,}, judo {n['Judo']:,}, wrestling {n['Wrestling']:,}; "
            f"at least {np.floor(min_cover * 100):.0f}% coverage in every sport.",
            "Heavyweight, super-heavyweight and open classes are left out because many have no upper weight limit. "
            "Intervals resample whole competitions.",
            f"Weightlifting's gap between shortest ({pct['Weightlifting', 0]}) and tallest "
            f"({pct['Weightlifting', 2]}) is also within the margin of error. "
            f"In 1960-1996 it was wider: {early.share[0]:.0%} and {early.share[2]:.0%}.",
        ],
    )
    ss.save(chart, HERE)

    tk = r[r.sport == "Taekwondo"].set_index("third")
    wl = r[r.sport == "Weightlifting"].set_index("third")
    facts = {
        "taekwondo_tallest_share": round(tk.share[2], 4),
        "weightlifting_tallest_share": round(wl.share[2], 4),
        "weightlifting_shortest_share": round(wl.share[0], 4),
        "taekwondo_tallest_medals": int(tk.medals[2]),
        "taekwondo_other_two_thirds_medals": int(tk.medals[0] + tk.medals[1]),
        "taekwondo_tallest_vs_shortest_ratio": round(tk.share[2] / tk.share[0], 2),
        "weightlifting_shortest_vs_tallest_ratio": round(wl.share[0] / wl.share[2], 2),
        "even_share": round(1 / 3, 4),
        "gap_cm_by_third": {THIRDS[t]: round(gaps[t], 2) for t in range(3)},
        "height_coverage": {k: round(v, 4) for k, v in coverage.items()},
        "entries": {k: int(v) for k, v in n.items()},
        "competitions": {k: int(v) for k, v in d.groupby("sport").field.nunique().items()},
        "by_third": [
            {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}
            for row in r.assign(third=r.third.map(lambda t: THIRDS[t])).to_dict("records")
        ],
        "tall_minus_short_interval": {
            a.sport: [round(a.tall_minus_short_lo, 4), round(a.tall_minus_short_hi, 4)]
            for a in r[r.third == 0].itertuples()
        },
        "weightlifting_1960_1996": {
            THIRDS[t]: {
                "share": round(early.share[t], 4),
                "lo": round(early.lo[t], 4),
                "hi": round(early.hi[t], 4),
                "medals": int(early.medals[t]),
            }
            for t in range(3)
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
