"""Do hosts win a bigger medal share after their Games than before? One question, 48 ways."""

import itertools
import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
# Hosts with no usable before-and-after: bans or boycotts, dissolution, 1956 riding events only.
LEFT_OUT = {"URS", "RUS", "YUG", "SWE"}
CHOICES = [
    ("season", "Which Games", ["Summer", "Winter", "Both"], ["Summer", "Winter", "Both together"]),
    ("medal", "Which medals", ["total", "gold"], ["All medals", "Gold only"]),
    ("gap", "Time gap", [1, 2], ["One Games each side", "Two Games each side"]),
    ("average", "Typical host", ["mean", "median"], ["Mean", "Median"]),
    ("since", "Hosts since", [1948, 1988], ["1948", "1988"]),
]


def host_shares():
    """Host's % of all medals and of golds, from two Games before its own to two after."""
    m = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    e = pd.read_parquet(ROOT / "data" / "editions.parquet")
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    art = o[(o.sport == "Art Competitions") & o.medal.notna()]
    art = art.drop_duplicates(["year", "season", "noc", "event", "medal"])
    art = art.assign(art_total=1, art_gold=art.medal.eq("Gold").astype(int))
    art = art.groupby(["year", "season", "noc"], as_index=False)[["art_total", "art_gold"]].sum()
    m = m[m.year != 1906].merge(art, on=["year", "season", "noc"], how="left")
    m = m.assign(total=m.total - m.art_total.fillna(0), gold=m.gold - m.art_gold.fillna(0))
    rows = []
    for season in ["Summer", "Winter"]:
        d = m[m.season == season]
        years = sorted(d.year.unique())
        hosts = e[(e.season == season) & e.year.ge(1948) & e.year.isin(years)]
        for year, noc in hosts[["year", "host_noc"]].itertuples(index=False):
            if noc in LEFT_OUT:
                continue
            i = years.index(year)
            for k in range(-2, 3):
                if i + k >= len(years):
                    continue
                y = years[i + k]
                if (season == "Summer" and y in (1980, 1984)) or (noc == "FRG" and y == 1964):
                    continue
                g = d[d.year == y]
                own = g[g.noc == noc]
                for medal in ["total", "gold"]:
                    share = 100 * own[medal].sum() / g[medal].sum()
                    rows.append((season, year, noc, medal, k, share))
    t = pd.DataFrame(rows, columns=["season", "year", "noc", "medal", "k", "share"])
    return t.pivot(index=["season", "year", "noc", "medal"], columns="k", values="share")


def curve(t):
    """One row per combination of choices, sorted by the before-to-after change."""
    r = t.reset_index()
    out = []
    for season, medal, gap, average, since in itertools.product(*[c[2] for c in CHOICES]):
        q = r[(r.medal == medal) & (r.year >= since)]
        if season != "Both":
            q = q[q.season == season]
        q = q.dropna(subset=[0, gap, -gap])
        after, home = q[gap] - q[-gap], q[0] - q[-gap]
        out.append(
            {
                "season": season,
                "medal": medal,
                "gap": gap,
                "average": average,
                "since": since,
                "hosts": len(after),
                "after": round(after.agg(average), 6),
                "home": round(home.agg(average), 6),
            }
        )
    c = pd.DataFrame(out).sort_values("after", kind="stable").reset_index(drop=True)
    return c.assign(x=c.index + 1, yes=c.after > 0)


def main():
    ss.enable()
    t = host_shares()
    c = curve(t)
    yes = {
        f"{key}_{v}": [int(c.yes[c[key] == v].sum()), int((c[key] == v).sum())]
        for key, _, vals, _ in CHOICES
        for v in vals
    }
    n, n_yes = len(c), int(c.yes.sum())
    recent = t.xs("total", level="medal")
    recent = recent[recent.index.get_level_values("year") >= 1988]
    before = (recent[-1] - recent[-2]).dropna()
    facts = {
        "ways": n,
        "ways_yes": n_yes,
        "ways_not": n - n_yes,
        "ways_exactly_zero": int((c.after == 0).sum()),
        "home_boost_positive": int((c.home > 0).sum()),
        "home_boost_median": round(c.home.median(), 1),
        "after_lowest": round(c.after.min(), 1),
        "after_highest": round(c.after.max(), 1),
        "after_median": round(c.after.median(), 1),
        "yes_by_choice": yes,
        "ways_within_0_1_of_zero": int((c.after.abs() < 0.1).sum()),
        "since_1988_rise_before_home_games": {
            season: round(d.mean(), 1) for season, d in before.groupby(level="season")
        },
        "hosts_min": int(c.hosts.min()),
        "hosts_max": int(c.hosts.max()),
        "curve": c.drop(columns="yes").round(2).to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print({k: v for k, v in facts.items() if k != "curve"})

    sx = alt.Scale(domain=[-10.5, 55.5], nice=False)
    top = 6.9
    sy = alt.Scale(domain=[-3.3, top], nice=False)

    def ex(f="x"):
        return alt.X(f, type="quantitative", scale=sx, axis=None)

    def ey(f="y", scale=sy):
        return alt.Y(f, type="quantitative", scale=scale, axis=None)

    def text(rows, scale=sy, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(ex(), ey(scale=scale), text="t:N")

    # Upper panel: the curve
    ticks = [-2, 0, 2, 4, 6]
    grid = pd.DataFrame({"y": ticks, "x": 0.0, "x2": 49.0})
    rule = alt.Chart(grid).encode(ex(), ey(), x2="x2")
    split = n - n_yes + 0.5
    base = alt.Chart(c)
    upper = alt.layer(
        rule.transform_filter("datum.y != 0").mark_rule(color=ss.MIST),
        rule.transform_filter("datum.y == 0").mark_rule(color=ss.INK, strokeWidth=1.5),
        base.mark_point(color=ss.SKY, size=60, opacity=0.75).encode(ex(), ey("home")),
        base.transform_calculate(zero="0")
        .mark_rule(strokeWidth=3, opacity=0.35)
        .encode(
            ex(),
            ey("after"),
            y2="zero:Q",
            color=alt.condition("datum.yes", alt.value(ss.BLUE), alt.value(ss.INK)),
        ),
        base.mark_point(size=120, opacity=1).encode(
            ex(),
            ey("after"),
            color=alt.condition("datum.yes", alt.value(ss.BLUE), alt.value(ss.INK)),
        ),
        text(
            [(-0.4, y, f"{y:+d}".replace("-", "\u2212") if y else "No change") for y in ticks],
            align="right",
            color=ss.SLATE,
        ),
        text(
            [(-10.3, 5.5, "Change in the host's\nshare of medals,\npercentage points")],
            color=ss.SLATE,
        ),
        text([(1, 1.15, f"{n - n_yes} ways: no lasting gain")], fontSize=18, fontWeight="bold"),
        text(
            [(48.5, -1.0, f"{n_yes} ways: yes, a bigger share afterwards")],
            align="right",
            fontSize=18,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        text(
            [(1, 6.5, f"At the home Games themselves (pale dots): a gain all {n} ways")],
            fontSize=14,
            fontWeight="bold",
            color=ss.SLATE,
        ),
    ).properties(width=1240, height=390)

    # Lower panel: which choices made each dot
    cells, names, heads, counts, y = [], [], [], [], 0.0
    for key, head, vals, labels in CHOICES:
        heads.append((-10.3, y, head))
        for v, label in zip(vals, labels):
            names.append((-0.4, y, label))
            a, b = yes[f"{key}_{v}"]
            counts.append((50, y, f"{a} of {b}", key == "since"))
            for r in c.itertuples():
                cells.append((r.x, y, getattr(r, key) == v, r.yes))
            y += 1
        y += 0.55
    sm = alt.Scale(domain=[y - 0.4, -1.5], nice=False)
    d = pd.DataFrame(cells, columns=["x", "y", "on", "yes"])
    grid_dots = alt.Chart(d).encode(ex(), ey(scale=sm))
    band = pd.DataFrame({"x": [-10.5], "x2": [55.5], "y": [y - 3.1], "y2": [y - 1.0]})
    lower = alt.layer(
        alt.Chart(band).mark_rect(color=ss.CLOUD).encode(ex(), ey(scale=sm), x2="x2", y2="y2"),
        grid_dots.transform_filter("!datum.on").mark_point(color=ss.MIST, size=36, opacity=1),
        grid_dots.transform_filter("datum.on")
        .mark_point(size=80, opacity=1)
        .encode(color=alt.condition("datum.yes", alt.value(ss.BLUE), alt.value(ss.INK))),
        text(heads, sm, fontWeight="bold", fontSize=13),
        text(names, sm, align="right", color=ss.SLATE, fontSize=13),
        text([(50, -1.0, "Ways saying yes")], sm, fontWeight="bold", fontSize=13),
        text([r[:3] for r in counts if not r[3]], sm, color=ss.SLATE, fontSize=13),
        text([r[:3] for r in counts if r[3]], sm, color=ss.BLUE, fontSize=16, fontWeight="bold"),
        text([(1, -1.0, "The choices behind each dot above")], sm, fontWeight="bold", fontSize=13),
    ).properties(width=1240, height=360)

    halves = alt.Chart(pd.DataFrame({"x": [split]})).mark_rule(color=ss.SLATE, strokeDash=[4, 4])
    upper_split = halves.encode(ex(), alt.YDatum(-3.3, scale=sy), alt.Y2Datum(6))
    chart = alt.vconcat(upper + upper_split, lower + halves.encode(ex()), spacing=6)
    a48, b48 = yes["since_1948"]
    a88, b88 = yes["since_1988"]
    chart = ss.finish(
        chart,
        title=[
            "Does hosting the Olympics bring lasting medal gains?",
            f"It depends how you ask: {n_yes} ways say yes, {n - n_yes} say no",
        ],
        subtitle=[
            f"Each column is one of {n} ways to compare a host's share of medals before and after its "
            "home Games, sorted from biggest loss to biggest gain.",
            f"The starting year sways the answer most: counting hosts since 1988, {a88} of {b88} "
            f"ways say yes; counting hosts since 1948, only {a48} of {b48}.",
        ],
        note=[
            "Hosts of 1948-2024 whose later Games have been held: "
            f"{facts['hosts_min']} to {facts['hosts_max']} per dot. The {n} ways reuse the same "
            "hosts, so they are not separate tests. An exact zero counts as no.",
            "Left out: the boycotted Summer Games of 1980 and 1984 (also as a before or after); the "
            "Soviet Union, Russia and Yugoslavia; Stockholm's 1956 riding events; Germany's joint "
            "1964 team.",
            "Medals are counted once per event; art contests are excluded. Pale dots compare the home Games with the same "
            "earlier Games.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
