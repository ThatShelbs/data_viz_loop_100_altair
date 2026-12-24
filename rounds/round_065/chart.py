"""Olympic women got taller in their sports; a changing mix of sports hid it in the average."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
START, END = 1976, 2016
BOYCOTTS = [1980, 1984]
TALL = ["Rowing", "Basketball", "Volleyball"]


def athletes():
    """One row per athlete, Summer Games and sport, 1960-2016, without the two big boycotts."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.sport != "Art Competitions")]
    o = o[o.year.between(1960, END) & ~o.year.isin(BOYCOTTS)]
    return o.drop_duplicates(["id", "year", "sport"])


def decompose(d, start):
    """Chain the change in mean height into growth inside sports and changes in the sport mix."""
    h = d[d.height.notna() & (d.year >= start)]
    mean = h.groupby(["sport", "year"]).height.mean().unstack()
    n = h.groupby(["sport", "year"]).size().unstack(fill_value=0)
    share = n / n.sum()
    overall = (mean * share).sum()
    inside = pd.DataFrame(0.0, index=mean.index, columns=mean.columns)
    mix = inside.copy()
    years = list(mean.columns)
    for a, b in zip(years, years[1:]):
        # A sport present at only one of the two Games keeps its height: it can only change the mix.
        ha, hb = mean[a].fillna(mean[b]), mean[b].fillna(mean[a])
        grew = (share[a] + share[b]) / 2 * (hb - ha)
        moved = (share[b] - share[a]) * ((ha + hb) / 2 - (overall[a] + overall[b]) / 2)
        inside[b] = inside[a] + grew.fillna(0)
        mix[b] = mix[a] + moved.fillna(0)
    old = n[start] > 0
    paths = pd.DataFrame(
        {
            "average": overall - overall[start],
            "inside": inside.sum(),
            "old": mix[old].sum(),
            "new": mix[~old].sum(),
        }
    )
    assert ((paths.inside + paths.old + paths.new - paths.average).abs() < 1e-9).all()
    return paths.rename_axis("year").reset_index(), overall, mean, n, share, old


def summarise(d):
    p, overall, mean, n, share, old = decompose(d, START)
    last = p.iloc[-1]
    both = (n[START] >= 20) & (n[END] >= 20)
    newer = ~old
    r = {
        "average_change_cm": round(last.average, 1),
        "average_change_cm_2dp": round(last.average, 2),
        "inside_sports_change_cm": round(last.inside, 1),
        "sport_mix_effect_cm": round(last.old + last.new, 1),
        "newer_sports_effect_cm": round(last.new, 1),
        "older_sports_mix_effect_cm": round(last.old, 1),
        "mean_height_1976": round(overall[START], 1),
        "mean_height_2016": round(overall[END], 1),
        "newer_share_2016_pct": round(100 * share[END][newer].sum()),
        "newer_mean_height_2016": round((mean[END] * n[END])[newer].sum() / n[END][newer].sum(), 1),
        "older_mean_height_2016": round((mean[END] * n[END])[old].sum() / n[END][old].sum(), 1),
        "tall_share_1976_pct": round(100 * share[START][TALL].sum()),
        "tall_share_2016_pct": round(100 * share[END][TALL].sum()),
        "sports_1976": int(old.sum()),
        "sports_2016": int((n[END] > 0).sum()),
        "sports_with_20_athletes_both_years": int(both.sum()),
        "of_which_taller_in_2016": int((mean[END] > mean[START])[both].sum()),
        "coverage_pct": {
            int(y): round(100 * v)
            for y, v in d[d.year >= START]
            .groupby("year")
            .height.agg(lambda s: s.notna().mean())
            .items()
        },
    }
    for y in (1960, 1972):
        q = decompose(d, y)[0].iloc[-1]
        r[f"from_{y}"] = {"average": round(q.average, 1), "inside": round(q.inside, 1)}
    return p, r


WIDTH, HEIGHT, PX_YEAR = 720, 540, 11


def panel(p, labels, color, wedges, heading, title, width=WIDTH):
    sx = alt.Scale(domain=[START, START + width / PX_YEAR], nice=False, zero=False)
    sy = alt.Scale(domain=[0, 3.8], nice=False)
    ticks = [int(y) for y in p.year]

    def ex(f):
        axis = alt.Axis(values=ticks, format="d", title=None, grid=False, labelFlush=False)
        return alt.X(f, type="quantitative", scale=sx, axis=axis)

    def ey(f):
        return alt.Y(f, type="quantitative", scale=sy, axis=None)

    grid = pd.DataFrame({"y": [0, 1, 2, 3], "a": START, "b": END})
    grid["t"] = ["0", "+1 cm", "+2 cm", "+3 cm"]
    layers = [
        alt.Chart(grid)
        .mark_rule(color=ss.MIST, strokeWidth=1)
        .encode(x=ex("a"), x2="b", y=ey("y")),
        alt.Chart(grid)
        .mark_text(align="right", dx=-10, color=ss.SLATE, fontSize=12)
        .encode(x=ex("a"), y=ey("y"), text="t:N"),
    ]
    for hi, lo, fill, op in wedges:
        layers.append(
            alt.Chart(p.assign(hi=p[hi], lo=p[lo]))
            .mark_area(color=fill, opacity=op)
            .encode(x=ex("year"), y=ey("hi"), y2="lo")
        )
    if len(wedges) > 1:
        layers.append(
            alt.Chart(p)
            .mark_line(color=ss.WHITE, strokeWidth=2.5)
            .encode(x=ex("year"), y=ey("mid"))
        )
    for f, c in (("inside", color), ("average", ss.INK)):
        base = alt.Chart(p).encode(x=ex("year"), y=ey(f))
        layers += [
            base.mark_line(color=c, strokeWidth=4),
            base.mark_point(color=c, size=50, opacity=1),
        ]
    for y, dy, t, size, weight, c in labels:
        df = pd.DataFrame({"x": [END], "y": [y], "t": [t]})
        layers.append(
            alt.Chart(df)
            .mark_text(
                align="left", baseline="middle", dx=16, dy=dy, fontSize=size,
                fontWeight=weight, color=c, lineBreak="\n", lineHeight=18,
            )
            .encode(x=ex("x"), y=ey("y"), text="t:N")
        )  # fmt: skip
    head = alt.TitleParams(
        text=heading, subtitle=title, color=color, fontSize=19, subtitleFontSize=14,
        subtitleLineHeight=19, anchor="start", frame="group", offset=10, subtitlePadding=5,
    )  # fmt: skip
    return alt.layer(*layers).properties(width=width, height=HEIGHT, title=head)


def main():
    ss.enable()
    d = athletes()
    pw, w = summarise(d[d.sex == "F"])
    pm, m = summarise(d[d.sex == "M"])
    pw["mid"] = pw.inside + pw.new
    facts = {"women": w, "men": m}
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=float), encoding="utf-8")
    print(json.dumps(facts, default=float))

    def cm(v):
        return f"{'+' if v > 0 else '−'}{abs(v):.1f} cm"

    e = pw.iloc[-1]
    top, bottom = (e.inside + e.mid) / 2, (e.mid + e.average) / 2
    women = [
        (e.inside, -8, f"{cm(w['inside_sports_change_cm'])} inside their sports", 17, "bold", ss.PINE),
        (top, -25, f"{cm(w['newer_sports_effect_cm'])}: shorter sports joined", 15, "bold", ss.INK),
        (top, -1, f"Field hockey, football, judo and others\nadded since 1976 had {w['newer_share_2016_pct']}% of the women\n"
         f"in 2016: {w['newer_mean_height_2016']:.1f} cm on average, against\n{w['older_mean_height_2016']:.1f} cm in the older sports", 13, "normal", ss.SLATE),
        (bottom, -25, f"{cm(w['older_sports_mix_effect_cm'])}: tall sports lost share", 15, "bold", ss.INK),
        (bottom, -1, f"Rowing, basketball and volleyball\nhad {w['tall_share_1976_pct']}% of the women in 1976,\n"
         f"{w['tall_share_2016_pct']}% in 2016", 13, "normal", ss.SLATE),
        (e.average, 0, f"{cm(w['average_change_cm'])} average of all women", 17, "bold", ss.INK),
        (e.average, 22, f"{w['mean_height_1976']:.1f} to {w['mean_height_2016']:.1f} cm", 13, "normal", ss.SLATE),
    ]  # fmt: skip
    k = pm.iloc[-1]
    men = [
        (k.average, -12, f"{cm(m['average_change_cm'])} average of all men", 17, "bold", ss.INK),
        (k.average, -34, f"{m['mean_height_1976']:.1f} to {m['mean_height_2016']:.1f} cm", 13, "normal", ss.SLATE),
        (k.inside, 12, f"{cm(m['inside_sports_change_cm'])} inside their sports", 17, "bold", ss.BLUE),
        ((k.average + k.inside) / 2, 0, f"{cm(m['sport_mix_effect_cm'])}: mix of sports", 15, "bold", ss.INK),
        (k.inside, 38, "Pale gap: net effect of all changes in\nthe mix of sports, older and newer.\nMen had most of their sports by\n1976, so it stayed small", 13, "normal", ss.SLATE),
    ]  # fmt: skip
    left = panel(
        pw, women, ss.PINE,
        [("inside", "mid", ss.SKY, 0.5), ("mid", "average", ss.SLATE, 0.3)],
        "Women: the average hides the growth",
        f"Their programme went from {w['sports_1976']} sports to {w['sports_2016']}",
    )  # fmt: skip
    right = panel(
        pm, men, ss.BLUE, [("inside", "average", ss.MIST, 1)],
        "Men: the average shows it",
        f"Their programme went from {m['sports_1976']} sports to {m['sports_2016']}", 650,
    )  # fmt: skip
    chart = alt.hconcat(left, right, spacing=40)
    women_cov, men_cov = w["coverage_pct"], m["coverage_pct"]
    other = min(v for c in (women_cov, men_cov) for y, v in c.items() if y not in (1992, 1996))
    chart = ss.finish(
        chart,
        title=[
            f"Sport for sport, Olympic women got {w['inside_sports_change_cm']} cm taller in 40 years.",
            f"Their overall average rose only {w['average_change_cm']} cm",
        ],
        subtitle=[
            "Change in average height since 1976, in centimetres, Summer Games 1976-2016.",
            "Coloured line: height change inside each sport, averaged over sports by number of athletes. "
            "Black line: the plain average of all athletes.",
        ],
        note=[
            "The change between each pair of Games is split into height change inside sports and change in each sport's share of athletes, then added up.",
            f"Changes are calculated before rounding, so women's {w['mean_height_1976']:.1f} to {w['mean_height_2016']:.1f} cm is a rise of {w['average_change_cm']} cm ({w['average_change_cm_2dp']:.2f}), and rounded parts may not add up exactly.",
            "Tall sports lost share: the net effect for all 14 women's sports of 1976. Gymnastics, a short sport, also lost share, which offsets part of the loss from the tall ones.",
            f"The start matters: rowing, basketball and handball for women began in 1976. From 1972 the average rose {w['from_1972']['average']} cm and height inside sports {w['from_1972']['inside']} cm; "
            f"from 1960, {w['from_1960']['average']} and {w['from_1960']['inside']} cm.",
            f"Boycotted Games of 1980 and 1984 are left out. Height is known for {women_cov[1992]}% of women and {men_cov[1992]}% of men in 1992, {women_cov[1996]}% and {men_cov[1996]}% in 1996, and at least {other}% at the other Games. Stops at 2016, before height records thin out.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
