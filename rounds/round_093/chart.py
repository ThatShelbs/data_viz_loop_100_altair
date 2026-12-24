"""Which nations ever had a Games outside the range of luck? One control chart per nation, 1996-2024."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy import stats

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
START, FLOOR, KEEP = 1996, 70, 0.95
GUTTER = 30  # room for y labels, the same in every panel so that all rows line up
EXCLUDED = ["RUS", "ROC", "AIN", "BLR", "MIX"]  # changed code or were barred during the period
HOSTS = {"USA": 1996, "AUS": 2000, "GRE": 2004, "CHN": 2008, "GBR": 2012, "BRA": 2016}
HOSTS |= {"JPN": 2020, "FRA": 2024}
CAPTION = {
    "CHN": "Above at home, 2008",
    "JPN": "Below early, above at home",
    "FRA": "Above at home, 2024",
    "GBR": "Below in 1996 and 2000",
    "GER": "Above in 1996",
    "ROU": "Above in 2000, below in 2020",
    "CUB": "Below in 2024",
}


def limits(total, share):
    """Range each Games' haul stays in, all eight at once, 95 times in 100 if only luck acts."""
    tail = (1 - KEEP ** (1 / len(share))) / 2
    return stats.binom.ppf(tail, total, share), stats.binom.ppf(1 - tail, total, share)


def build():
    m = pd.read_parquet(DATA / "medal_table.parquet")
    m = m[(m.season == "Summer") & (m.year >= START)]
    awarded = m.groupby("year").total.sum()
    share = awarded / awarded.sum()
    p = m.pivot_table(index="noc", columns="year", values="total", aggfunc="sum", fill_value=0)
    p = p[p.sum(axis=1) >= FLOOR].drop(index=EXCLUDED, errors="ignore")
    names = pd.read_csv(DATA / "reference" / "noc.csv", dtype=str).set_index("noc").name
    rows = []
    for noc, r in p.iterrows():
        total = int(r.sum())
        lo, hi = limits(total, share.to_numpy())
        for y, v, a, b in zip(p.columns, r, lo, hi):
            rows.append([noc, names[noc], total, int(y), int(v), total * share[y], a, b])
    cols = ["noc", "name", "total", "year", "medals", "expected", "low", "high"]
    d = pd.DataFrame(rows, columns=cols)
    d["out"] = (d.medals < d.low) | (d.medals > d.high)
    return d, p, awarded, share


def facts_of(d, p, awarded, share):
    ys = list(p.columns)
    swings = [
        stats.binomtest(int(r[b]), int(r[a] + r[b]), awarded[b] / (awarded[a] + awarded[b])).pvalue
        for _, r in p.iterrows()
        for a, b in zip(ys, ys[1:])
    ]
    out = d[d.out]
    inside = [n for n in p.index if n not in set(out.noc)]
    overall = {n: stats.chisquare(p.loc[n], p.loc[n].sum() * share).pvalue for n in inside}
    uneven = {n: round(float(v), 3) for n, v in overall.items() if v < 0.05}
    rng = np.random.default_rng(93)
    alarms = []
    for total in p.sum(axis=1):
        lo, hi = limits(int(total), share.to_numpy())
        sim = rng.multinomial(int(total), share.to_numpy(), size=4000)
        alarms.append(((sim < lo) | (sim > hi)).any(axis=1).mean())
    home = {n: y for n, y in HOSTS.items() if n in p.index}
    us = d[d.noc == "USA"]
    return {
        "nations": len(p),
        "nations_inside": len(inside),
        "nations_outside": len(p) - len(inside),
        "inside_list": inside,
        "points_outside": out[["noc", "year", "medals", "low", "high"]].to_dict("records"),
        "false_alarms_expected_from_luck": round(float(sum(alarms)), 1),
        "swings": len(swings),
        "swings_flagged": int((np.array(swings) < 0.05).sum()),
        "swings_flagged_pct": round(100 * float((np.array(swings) < 0.05).mean()), 1),
        "inside_but_uneven_overall_p": uneven,
        "hosts_among_nations": home,
        "hosts_outside_at_home": [
            n for n, y in home.items() if ((out.noc == n) & (out.year == y)).any()
        ],
        "usa_min": int(us.medals.min()),
        "usa_max": int(us.medals.max()),
        "usa": us[["year", "medals", "low", "high"]].to_dict("records"),
        "medals_awarded": {str(k): int(v) for k, v in awarded.items()},
    }


def panel(d, w, h, big=False, caption=None):
    top = max(d.high.max(), d.medals.max())
    step = next(s for s in (5, 10, 20, 25, 50) if top / s <= 4)
    ticks = list(range(0, int(top) + 1, step if big else step * (int(top) // step)))
    years = sorted(d.year)
    x = alt.X(
        "year:Q",
        title=None,
        scale=alt.Scale(domain=[START - 1.2, 2025.2], zero=False, nice=False),
        axis=alt.Axis(
            values=years if big else [years[0], years[-1]], format="d", grid=False, labelPadding=9
        ),
    )
    y_axis = alt.Axis(values=ticks, title=None, labelPadding=5, minExtent=GUTTER, maxExtent=GUTTER)
    scale = alt.Scale(domain=[0, top * (1.3 if d.out.any() else 1.12)], nice=False)
    y = alt.Y("medals:Q", scale=scale, axis=y_axis)
    base = alt.Chart(d)
    layers = [
        base.mark_area(color=ss.SKY, opacity=0.3).encode(
            x=x, y=alt.Y("low:Q", scale=scale, axis=y_axis), y2="high:Q"
        ),
        base.mark_line(color=ss.SLATE, strokeWidth=1, strokeDash=[3, 3], opacity=0.6).encode(
            x=x, y=alt.Y("expected:Q", scale=scale, axis=y_axis)
        ),
        base.mark_line(color=ss.INK, strokeWidth=3 if big else 1.6).encode(x=x, y=y),
        base.transform_filter("!datum.out")
        .mark_point(color=ss.INK, filled=True, opacity=1, size=80 if big else 18)
        .encode(x=x, y=y),
    ]
    out = d[d.out]
    if len(out):
        layers.append(
            alt.Chart(out)
            .mark_point(color=ss.BLUE, filled=True, opacity=1, size=110)
            .encode(x=x, y=y)
        )
        # Low points near the zero line get their label above, nudged away from the line's path.
        near_zero = out.medals < 0.3 * top
        nudge = (out.year.map({years[0]: -4, years[-1]: 4}).fillna(0) * near_zero).astype(int)
        below = (out.medals < out.low) & ~near_zero
        for (under, dx), side in out.groupby([below, nudge]):
            if len(side):
                layers.append(
                    alt.Chart(side)
                    .mark_text(
                        color=ss.BLUE,
                        fontSize=13,
                        fontWeight="bold",
                        dx=int(dx),
                        dy=15 if under else -13,
                    )
                    .encode(x=x, y=y, text="medals:Q")
                )
    if big:
        for test, dy in (
            ("datum.medals >= datum.expected", -15),
            ("datum.medals < datum.expected", 17),
        ):
            layers.append(
                base.transform_filter(test)
                .mark_text(color=ss.INK, fontSize=13, fontWeight="bold", dy=dy)
                .encode(x=x, y=y, text="medals:Q")
            )
        mid = d[d.year == 2012]
        layers.append(
            alt.Chart(mid.assign(at=mid.low - 9, t="Blue band: what luck alone could produce"))
            .mark_text(color=ss.BLUE, fontSize=13, fontWeight="bold")
            .encode(x=x, y=alt.Y("at:Q", scale=scale, axis=y_axis), text="t:N")
        )
    title = alt.TitleParams(
        text=d.name.iloc[0] + (": medals won" if big else ""),
        subtitle=caption or [],
        fontSize=16 if big else 13,
        lineHeight=17,
        subtitleFontSize=12,
        subtitleLineHeight=15,
        subtitlePadding=2,
        subtitleColor=ss.BLUE,
        offset=8,
        frame="group",
        dx=-GUTTER,
    )
    return alt.layer(*layers).properties(width=w, height=h, title=title)


def side_text(f, w, h):
    rows = [
        (0, f"{f['nations_inside']} of {f['nations']}", ss.BLUE, 40, "bold"),
        (42, "big medal-winning nations never left their band", ss.INK, 15, "bold"),
        (64, "at any one Games. But over all eight together, New", ss.SLATE, 14, "normal"),
        (84, "Zealand and Australia swung more than luck suggests.", ss.SLATE, 14, "normal"),
        (134, f"{f['swings_flagged']} of {f['swings']}", ss.BLUE, 40, "bold"),
        (176, "changes between Games were flagged as unusual", ss.INK, 15, "bold"),
        (
            198,
            f"That is {f['swings_flagged_pct']:.0f}%. Luck alone would flag up to 5%, so",
            ss.SLATE,
            14,
            "normal",
        ),
        (218, "even these six could be chance.", ss.SLATE, 14, "normal"),
    ]
    layers = [
        alt.Chart(pd.DataFrame({"t": [t]}))
        .mark_text(align="left", baseline="top", color=c, fontSize=s, fontWeight=wt)
        .encode(x=alt.value(0), y=alt.value(y), text="t:N")
        for y, t, c, s, wt in rows
    ]
    return alt.layer(*layers).properties(width=w, height=h)


def section(chart, text):
    head = alt.TitleParams(text=text, fontSize=16, offset=14, lineHeight=20)
    return alt.vconcat(chart).properties(title=head)


def main():
    ss.enable()
    d, p, awarded, share = build()
    f = facts_of(d, p, awarded, share)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, default=float), encoding="utf-8")

    uneven = f["inside_but_uneven_overall_p"]
    order = d.drop_duplicates("noc").sort_values("total", ascending=False).noc
    steady = [n for n in order if n in f["inside_list"] and n != "USA"]
    of = {n: g for n, g in d.groupby("noc")}
    top = alt.hconcat(panel(of["USA"], 760, 250, big=True), side_text(f, 360, 250), spacing=60)
    broke = alt.hconcat(
        *[panel(of[n], 136, 125, caption=c) for n, c in CAPTION.items()], spacing=26
    )
    per_row = 9
    grid = alt.vconcat(
        *[
            alt.hconcat(*[panel(of[n], 99, 75) for n in steady[i : i + per_row]], spacing=22)
            for i in range(0, len(steady), per_row)
        ],
        spacing=18,
    )
    chart = alt.vconcat(
        top,
        section(broke, f"The {f['nations_outside']} that broke out of the band"),
        section(grid, f"The other {len(steady)} that stayed inside"),
        spacing=34,
    )
    chart = ss.finish(
        chart,
        title=[
            f"In 28 years, {f['nations_inside']} of {f['nations']} big Olympic nations",
            "never had a Games too good or bad to be luck",
        ],
        subtitle=[
            "Medals won at each Summer Games, 1996-2024, by nations with 70 or more in total. Each panel has its own scale, from zero.",
            "Band: where all eight results would fall 95% of the time if a nation's medals were scattered over the eight Games at random.",
        ],
        note=[
            "Random scatter is in proportion to the medals on offer at each Games. Dashed line: the average it would give. Staying inside the band does not prove luck:",
            f"New Zealand (p = {uneven['NZL']:.3f}) and Australia (p = {uneven['AUS']:.3f}) fail a chi-square test of all eight results together. Medals won by the same athlete are not independent.",
            "Russia and Belarus are left out: barred or renamed during the period.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
