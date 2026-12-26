"""Marimekko: each nation's Olympic medals split into women's and men's events."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST, MIN_MEDALS = 2000, 2016, 60
PX = 0.31  # row thickness in px per medal
GAP = 4
WIDTH, X0, X1 = 1120, -0.225, 1.1  # plot width in px; share at its left and right edges
SURPLUS_X = 1.092  # right edge of the surplus column, header and values
NAMES = {"USA": "United States", "GBR": "Great Britain", "KOR": "South Korea", "RUS": "Russia"}


def load() -> tuple[pd.DataFrame, pd.DataFrame, int, int]:
    """One row per medal in a women's or men's event, one row per athlete per Games, two counts."""
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[(d.season == "Summer") & d.year.between(FIRST, LAST)]
    athletes = d.drop_duplicates(["year", "id"])
    m = d[d.medal.notna()]
    key = ["year", "event", "medal", "noc", "team"]
    # An event is individual if any of its medals that year went to one athlete alone. There, two
    # compatriots on the same medal are tied and hold one each; a team, pair or relay medal is one.
    winners = m.groupby(key).id.transform("nunique")
    individual = winners.groupby([m.year, m.event]).transform("min") == 1
    repeat = m.duplicated(key)
    n_tied = int((repeat & individual).sum())
    m = m[individual | ~repeat]
    shared = m.event.str.contains("Mixed|Open")
    single = m[~shared].copy()
    single["women"] = single.event.str.contains("Women").astype(int)
    return single, athletes, int(shared.sum()), n_tied


def main() -> None:
    ss.enable()
    m, athletes, n_shared, n_tied = load()
    even = m.women.mean()

    t = m.groupby("noc").women.agg(medals="size", women="sum").reset_index()
    t["share"] = t.women / t.medals
    t["surplus"] = t.women - even * t.medals
    r = t[t.medals >= MIN_MEDALS].sort_values("share", ascending=False).reset_index(drop=True)
    ref = pd.read_csv("data/reference/noc.csv", dtype=str, keep_default_na=False)
    r["name"] = r.noc.map(NAMES).fillna(r.noc.map(ref.set_index("noc").name))
    height = r.medals * PX
    r["y0"] = (height + GAP).cumsum() - height - GAP
    r["y1"] = r.y0 + height
    r["mid"] = (r.y0 + r.y1) / 2
    r["pct"] = (r.share * 100).round().astype(int).astype(str) + "%"
    r["men_pct"] = (100 - (r.share * 100).round()).astype(int).astype(str) + "%"
    r["diff"] = r.surplus.round().astype(int).map(lambda v: f"{v:+d}".replace("-", "\u2212"))
    r["left"], r["right"], r["even"] = 0.0, 1.0, even
    bottom = r.y1.max()
    cn = r[r.noc == "CHN"].iloc[0]

    c = m[m.noc == "CHN"]
    by_games = c.groupby("year").women.agg(["sum", "size"])
    sport_even = m.groupby("sport").women.mean()
    by_sport = c.groupby("sport").women.agg(["sum", "size"])
    gain = by_sport["sum"] - by_sport["size"] * sport_even.reindex(by_sport.index)
    within = gain.sum()
    judo = by_sport.loc["Judo"]

    y_scale = alt.Scale(domain=[bottom, -52], nice=False)
    x_scale = alt.Scale(domain=[X0, X1], nice=False)
    axis = alt.Axis(
        values=[0, 0.25, 0.5, 0.75, 1],
        format=".0%",
        grid=False,
        title="Share of the nation's medals",
        labelFontSize=13,
        titleFontSize=13,
        titleAnchor="middle",
        titleX=(0.5 - X0) / (X1 - X0) * WIDTH,  # under the 50% tick, not the middle of the plot
    )

    def tiles(data, start, end, color, opacity):
        return (
            alt.Chart(data)
            .mark_rect(color=color, opacity=opacity)
            .encode(
                x=alt.X(f"{start}:Q", scale=x_scale, axis=axis),
                x2=f"{end}:Q",
                y=alt.Y("y0:Q", scale=y_scale, axis=None),
                y2="y1:Q",
            )
        )

    def words(rows, align="left", size=13, color=ss.INK, weight="normal"):
        """Text at (x, y, label) rows."""
        return (
            alt.Chart(pd.DataFrame(rows, columns=["x", "y", "label"]))
            .mark_text(
                align=align, baseline="middle", fontSize=size, color=color, fontWeight=weight
            )
            .encode(
                x=alt.X("x:Q", scale=x_scale, axis=axis),
                y=alt.Y("y:Q", scale=y_scale, axis=None),
                text="label:N",
            )
        )

    def column(x, field, data=r):
        return list(zip([x] * len(data), data.mid, data[field].astype(str)))

    above, below = r[r.share > even], r[r.share <= even]
    is_cn = r.noc == "CHN"
    line = pd.DataFrame({"x": [even], "y": [-14], "end": [bottom]})
    layers = [
        tiles(r, "left", "share", ss.PINE, 0.22),
        tiles(r, "share", "right", ss.BLUE, 0.14),
        tiles(above, "even", "share", ss.PINE, 1),
        tiles(below, "share", "even", ss.BLUE, 0.75),
        alt.Chart(line)
        .mark_rule(color=ss.INK, strokeWidth=2)
        .encode(
            x=alt.X("x:Q", scale=x_scale, axis=axis),
            y=alt.Y("y:Q", scale=y_scale, axis=None),
            y2="end:Q",
        ),
        words(column(-0.065, "name", r[~is_cn]), "right", 14),
        words(column(-0.065, "name", r[is_cn]), "right", 20, weight="bold"),
        words(column(-0.012, "medals"), "right", 13, ss.SLATE),
        words(column(0.012, "pct", r[~is_cn]), "left", 13),
        words(column(0.012, "pct", r[is_cn]), "left", 20, weight="bold"),
        words(column(0.988, "men_pct"), "right", 13, ss.SLATE),
        words(column(SURPLUS_X, "diff", r[~is_cn]), "right", 13),
        words(column(SURPLUS_X, "diff", r[is_cn]), "right", 20, weight="bold"),
        words([(0, -14, "Women's events")], "left", 15, ss.PINE, "bold"),
        words([(1, -14, "Men's events")], "right", 15, ss.BLUE, "bold"),
        words([(-0.012, -14, "Medals")], "right", 13, ss.SLATE),
        words([(SURPLUS_X, -31, "Women's"), (SURPLUS_X, -14, "surplus")], "right", 13, ss.SLATE),
        words(
            [(even, -28, f"{even:.0%} of all medals were in women's events")],
            "center",
            14,
            weight="bold",
        ),
        words(
            [
                (even + 0.012, cn.mid - 10, f"{cn.surplus:.0f} more than"),
                (even + 0.012, cn.mid + 10, f"a {even:.0%} share"),
            ],
            "left",
            14,
            ss.WHITE,
            "bold",
        ),
        words(
            [
                (
                    cn.share + 0.015,
                    cn.mid - 20,
                    f"{within:.0f} of the {cn.surplus:.0f} came from beating the",
                ),
                (cn.share + 0.015, cn.mid, "all-nation women's share in each sport,"),
                (
                    cn.share + 0.015,
                    cn.mid + 20,
                    f"led by judo: women won {judo['sum']} of {judo['size']} medals",
                ),
            ],
            "left",
            14,
        ),
    ]

    chart = ss.finish(
        alt.layer(*layers).properties(width=WIDTH, height=bottom + 52),
        title=[
            f"Women won {cn.share:.0%} of China's Olympic medals,",
            f"though only {even:.0%} of medals were in women's events",
        ],
        subtitle=[
            f"Medals in women's and men's events, Summer Games {FIRST}-{LAST}. Thicker rows mean more medals.",
            f"Solid green: the women's share beyond the {even:.0%} for all nations. "
            f"Solid blue: the gap where it falls short of {even:.0%}.",
        ],
        note=[
            f"Nations with at least {MIN_MEDALS} medals in women's and men's events. A team medal counts once; tied individual medals count "
            f"separately. Left out: {n_shared} medals in mixed and open events.",
            "Stops at 2016 because many team medals are missing from the athlete records after that. "
            "Totals can differ from official tables where medals were later stripped or reassigned.",
            "Women's surplus: medals won in women's events minus the number expected "
            f"if the nation matched the {even:.1%} overall share.",
        ],
    )
    ss.save(chart, HERE)

    is_f = athletes.sex == "F"
    facts = {
        "china_medals": int(cn.medals),
        "china_women_medals": int(cn.women),
        "china_women_share": round(cn.share, 4),
        "all_medals": len(m),
        "all_nations_women_share": round(even, 4),
        "china_surplus": round(cn.surplus, 1),
        "china_share_by_games": {
            int(k): round(v["sum"] / v["size"], 4) for k, v in by_games.iterrows()
        },
        "china_surplus_within_sports": round(gain.sum(), 1),
        "china_surplus_from_sport_mix": round(cn.surplus - gain.sum(), 1),
        "china_judo_women_medals": int(by_sport.loc["Judo", "sum"]),
        "china_judo_medals": int(by_sport.loc["Judo", "size"]),
        "china_women_share_of_athletes": round(is_f[athletes.noc == "CHN"].mean(), 4),
        "all_women_share_of_athletes": round(is_f.mean(), 4),
        "tied_individual_medals": n_tied,
        "mixed_open_medals_excluded": n_shared,
        "min_medals": MIN_MEDALS,
        "largest_surplus_noc": t.loc[t.surplus.idxmax(), "noc"],
        "nations": {
            a.name: dict(
                medals=int(a.medals),
                women=int(a.women),
                share=round(a.share, 4),
                women_pct=a.pct,
                men_pct=a.men_pct,
                surplus=round(a.surplus, 1),
            )
            for a in r.rename(columns={"name": "nation"})
            .set_index("nation", drop=False)
            .rename(columns={"nation": "name"})
            .itertuples(index=False)
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
