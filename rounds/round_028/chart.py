"""Which continents share each Summer Olympic podium: 1948-1976 against 2008-2024."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
ROWS = ["Europe", "Americas", "Asia", "Oceania", "Africa"]  # by share of podiums, now
GROUPS = ["all", "mixed", "none"]
COLOR = {"all": ss.INK, "mixed": ss.SLATE, "none": ss.BLUE}
PITCH, BAR, GAP, PX = 54, 23, 34, 9  # column pitch, bar width, group gap, px per point
LEFT, FIRST = 330, 190  # label column, width given to the all-European group
ROW_TOP, ROW_H = 42, 36


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & o.medal.notna() & (o.sport != "Art Competitions")]
    o = o[o.year.between(1948, 1976) | (o.year >= 2008)]
    noc = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", keep_default_na=False)
    o = o.merge(noc[["noc", "continent"]], on="noc", how="left")
    o = o.astype({c: object for c in ("continent", "noc", "sport", "event", "medal")})
    o.loc[(o.noc == "AIN") & (o.year == 2024), "continent"] = "Europe"
    o.loc[(o.noc == "IOA") & (o.year == 2016), "continent"] = "Asia"  # entered as KUW before
    o["era"] = o.year.lt(1980).map({True: "then", False: "now"})
    return o


def podiums(o):
    known = o[o.continent.isin(ROWS)]
    d = known.groupby(["era", "year", "sport", "event"])["continent"].agg(
        lambda s: "+".join(r for r in ROWS if r in set(s))
    )
    d = d.reset_index(name="mix")
    d["group"] = ["all" if m == "Europe" else "mixed" if "Europe" in m else "none" for m in d.mix]
    return d


def solo_events(o):
    """Events with one athlete per medal: some NOC won some medal there with a single athlete."""
    key = ["year", "sport", "event"]
    size = o.groupby([*key, "medal", "noc"])["id"].nunique().groupby(key).min()
    solo = set(size[size == 1].index)
    solo.add((1948, "Gymnastics", "Gymnastics Men's Pommelled Horse"))  # three Finns tied for gold
    return solo


def recorded(d):
    """Podiums with recorded medallists against the number of medal events, per Games."""
    ed = pd.read_parquet(ROOT / "data" / "editions.parquet")
    held = ed[(ed.season == "Summer") & ed.year.isin([2020, 2024])].set_index("year").medal_events
    return {
        int(y): dict(
            held=int(h), recorded=int((d.year == y).sum()), missing=int(h - (d.year == y).sum())
        )
        for y, h in held.items()
    }


def pct(d, col, value):
    return {e: round(100 * float((d[d.era == e][col] == value).mean()), 2) for e in ("then", "now")}


def show(v):
    return "0%" if v == 0 else "<1%" if v < 0.5 else f"{v:.0f}%"


def main():
    ss.enable()
    o = load()
    d = podiums(o)
    n = d.era.value_counts()
    counts = pd.crosstab(d.mix, d.era)
    share = 100 * counts / counts.sum()
    group = {g: pct(d, "group", g) for g in GROUPS}
    present = {
        r: {e: round(100 * float(d[d.era == e].mix.str.contains(r).mean()), 2) for e in n.index}
        for r in ROWS
    }
    same = set(d[d.era == "then"].sport) & set(d[d.era == "now"].sport)
    same_group = {g: pct(d[d.sport.isin(same)], "group", g) for g in GROUPS}
    central = ["KAZ", "UZB", "KGZ", "TJK", "TKM"]
    ca = podiums(o.assign(continent=o.continent.mask(o.noc.isin(central), "Europe")))
    medals = o.drop_duplicates(["year", "event", "noc", "medal"])
    medal_share = {r: pct(medals, "continent", r) for r in ROWS}
    gap = recorded(d)
    missing, held = (sum(g[k] for g in gap.values()) for k in ("missing", "held"))
    solo = solo_events(o)
    is_solo = pd.Series([k in solo for k in zip(d.year, d.sport, d.event)], index=d.index)
    solo_group = {g: pct(d[is_solo], "group", g) for g in GROUPS}
    before = d[d.year.between(2008, 2016)]  # every podium here has its medallists
    before_group = {g: round(100 * float((before.group == g).mean()), 2) for g in GROUPS}
    crews = before[~is_solo[before.index]]
    crew_group = {g: round(100 * float((crews.group == g).mean()), 2) for g in GROUPS}
    # What "now" would be if the missing podiums had the 2008-2016 mix of team events.
    filled = {
        g: round(
            100
            * ((d[d.era == "now"].group == g).sum() + missing * (crews.group == g).mean())
            / (n["now"] + missing),
            2,
        )
        for g in GROUPS
    }
    f = {
        "podiums": n.to_dict(),
        "group_pct": group,
        "group_n": pd.crosstab(d.group, d.era).to_dict("index"),
        "present_pct": present,
        "medal_share_pct": medal_share,
        "same_sports_group_pct": same_group,
        "central_asia_as_europe_group_pct": {g: pct(ca, "group", g) for g in GROUPS},
        "podium_gap": {**gap, "missing": missing, "held": held},
        "complete_games_2008_2016_group_pct": before_group,
        "complete_games_2008_2016_podiums": len(before),
        "team_events_2008_2016_group_pct": crew_group,
        "solo_events_group_pct": solo_group,
        "solo_events_podiums": d[is_solo].era.value_counts().to_dict(),
        "gap_filled_at_team_rate_group_pct": filled,
        "by_games_group_pct": (100 * pd.crosstab(d.year, d.group, normalize="index"))
        .round(1)
        .to_dict("index"),
        "mix_n": counts.to_dict("index"),
        "mix_pct": share.round(2).to_dict("index"),
        "unplaced_medallists": o[~o.continent.isin(ROWS)][["year", "noc", "event"]]
        .drop_duplicates()
        .to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(f, indent=2, default=int), encoding="utf-8")
    print(json.dumps({k: v for k, v in f.items() if not k.startswith("mix")}, default=int))

    # One column per mix; mixes under 1% in both eras are pooled inside their group.
    kind = d.drop_duplicates("mix").set_index("mix").group
    cols, x, start, end = [], LEFT, {}, {}
    for g in GROUPS:
        s = share[kind.reindex(share.index) == g]
        big = s[s.max(axis=1) >= 1].sort_values(["now", "then"], ascending=False)
        small = s.drop(big.index)
        start[g] = x
        items = [dict(mix=m, then=r.then, now=r.now, pooled=0) for m, r in big.iterrows()]
        if len(small):
            t = small.sum()
            items.append(dict(mix="", then=t.then, now=t.now, pooled=len(small)))
        cols += [{**it, "group": g, "x": x + PITCH * i + BAR + 1} for i, it in enumerate(items)]
        end[g] = x + PITCH * len(items)
        x = x + FIRST if g == "all" else end[g] + GAP
    cols = pd.DataFrame(cols)
    right, bottom = end["none"], ROW_TOP + ROW_H * len(ROWS)
    top = -40 * PX - 112
    sx = alt.Scale(domain=[0, right], nice=False)
    sy = alt.Scale(domain=[bottom, top], nice=False)

    def ex(c="x"):
        return alt.X(f"{c}:Q", scale=sx, axis=None)

    def ey(c="y"):
        return alt.Y(f"{c}:Q", scale=sy, axis=None)

    def rects(df, **mark):
        return alt.Chart(df).mark_rect(**mark).encode(x=ex(), x2="x2:Q", y=ey(), y2="y2:Q")

    def rules(df, **mark):
        return alt.Chart(df).mark_rule(**mark).encode(x=ex(), x2="x2:Q", y=ey(), y2="y2:Q")

    def text(df, **mark):
        return alt.Chart(df).mark_text(**mark).encode(x=ex(), y=ey(), text="t:N")

    def say(x, y, *lines, step=18, **mark):
        mark = {"align": "left", "fontSize": 13, **mark}
        rows = [dict(x=x, y=y + step * i, t=s) for i, s in enumerate(lines)]
        return text(pd.DataFrame(rows), **mark)

    levels = range(0, 41, 10)
    ticks = pd.DataFrame([dict(x=LEFT - 8, x2=right, y=-v * PX, y2=-v * PX) for v in levels])
    tick_text = ticks.assign(x=LEFT - 14, t=[f"{v}%" for v in levels])
    row_top = [ROW_TOP + ROW_H * i for i in (0, 2, 4)]
    band = pd.DataFrame([dict(x=0, x2=right, y=y, y2=y + ROW_H) for y in row_top])
    row_y = {r: ROW_TOP + ROW_H * (i + 0.5) for i, r in enumerate(ROWS)}
    layers = [
        rules(ticks.iloc[1:], color=ss.MIST),
        text(tick_text, align="right", fontSize=12, color=ss.SLATE),
        rects(band, color=ss.CLOUD),
    ]
    heads = {"all": "All European", "mixed": "Europeans and others", "none": "No European"}
    for g in GROUPS:
        c = cols[cols.group == g]
        for era, opacity, lo in (("then", 0.3, -BAR - 1), ("now", 1, 1)):
            b = c.assign(x=c.x + lo, x2=c.x + lo + BAR, y=-c[era] * PX, y2=0)
            if era == "then":  # opaque base, so gridlines pass behind the pale bars
                layers.append(rects(b, color=ss.WHITE, opacity=1))
            layers.append(rects(b, color=COLOR[g], opacity=opacity))
            lab = b.assign(x=b.x + BAR / 2, y=b.y - 9, t=b[era].map(show))
            style = dict(color=ss.SLATE) if era == "then" else dict(color=ss.INK, fontWeight="bold")
            near = lab[((lab.y + 45) % 90 - 45).abs().lt(8) & (lab.y > -300)]  # clear the gridline
            if len(near):
                layers.append(rects(near.assign(y2=near.y + 7, y=near.y - 7), color=ss.WHITE))
            layers.append(text(lab, fontSize=11, **style))
        dots = pd.DataFrame(
            [
                dict(x=r.x, y=row_y[k], on=k in r.mix.split("+"))
                for r in c[c.mix != ""].itertuples()
                for k in ROWS
            ]
        )
        on = dots[dots.on]
        link = on.groupby("x").y.agg(["min", "max"]).reset_index()
        link = link.assign(x2=link.x, y=link["min"], y2=link["max"])
        link = link[link.y < link.y2]
        layers.append(
            alt.Chart(dots[~dots.on]).mark_circle(size=150, color=ss.MIST).encode(x=ex(), y=ey())
        )
        if len(link):
            layers.append(rules(link, color=COLOR[g], strokeWidth=3.5))
        layers.append(alt.Chart(on).mark_circle(size=190, color=COLOR[g]).encode(x=ex(), y=ey()))
        for r in c[c.mix == ""].itertuples():
            words = (str(r.pooled), "rarer", "mixes")
            style = dict(align="center", fontSize=12, color=ss.SLATE)
            layers.append(say(r.x, row_y["Asia"] - 15, *words, step=15, **style))
        change = f"{group[g]['then']:.0f}% → {group[g]['now']:.0f}%"
        bold = dict(fontWeight="bold", color=COLOR[g])
        layers.append(say(start[g], top + 12, heads[g], fontSize=17, **bold))
        layers.append(say(start[g], top + 42, change, fontSize=26, **bold))
    layers.append(rules(ticks.iloc[:1], color=ss.SLATE))

    then_x, now_x = LEFT - 118, LEFT - 50
    small = dict(fontSize=12, color=ss.SLATE)
    layers += [
        say(8, ROW_TOP - 18, "On the podium", **small),
        say(then_x, ROW_TOP - 18, "Then", align="right", **small),
        say(now_x, ROW_TOP - 18, "Now", align="right", **small),
    ]
    for r in ROWS:
        color, weight = (ss.PINE, "bold") if r == "Asia" else (ss.INK, "normal")
        style = dict(align="right", fontSize=14, color=color, fontWeight=weight)
        layers += [
            say(8, row_y[r], r, fontSize=15, fontWeight="bold", color=color),
            say(then_x, row_y[r], f"{present[r]['then']:.0f}%", **style),
            say(now_x, row_y[r], f"{present[r]['now']:.0f}%", **style),
        ]

    euro = cols.iloc[0]
    asia, m_asia, m_eur = present["Asia"], medal_share["Asia"], medal_share["Europe"]
    ax, nx = start["mixed"] + 4 * PITCH, start["none"] + 2 * PITCH
    big = dict(fontSize=15, fontWeight="bold")
    layers += [
        say(euro.x + 8, -euro.then * PX + 14, "Pale: then,", "1948-1976", color=ss.SLATE),
        say(euro.x + BAR + 10, -72, "Dark: now,", "2008-2024", color=ss.INK),
        say(ax, -254, "Asia rose the most", color=ss.PINE, **big),
        say(
            ax,
            -232,
            f"An Asian medallist stood on {asia['then']:.0f}% of podiums then, {asia['now']:.0f}% now.",
            f"Its share of medals rose from {m_asia['then']:.0f}% to {m_asia['now']:.0f}%,",
            f"while Europe's fell from {m_eur['then']:.0f}% to {m_eur['now']:.0f}%.",
            color=ss.SLATE,
        ),
        say(nx, -160, "Same reversal in solo events", color=ss.BLUE, **big),
        say(
            nx,
            -138,
            f"No European: {solo_group['none']['then']:.0f}% then, {solo_group['none']['now']:.0f}% now.",
            f"All European: {solo_group['all']['then']:.0f}% then, {solo_group['all']['now']:.0f}% now.",
            color=ss.SLATE,
        ),
    ]

    none, every, s = group["none"], group["all"], same_group
    chart = alt.layer(*layers).properties(width=right, height=bottom - top)
    chart = ss.finish(
        chart,
        title=[
            "Olympic podiums with no European now outnumber all-European ones,",
            f"{none['now']:.0f}% to {every['now']:.0f}%; "
            f"it used to be {none['then']:.0f}% to {every['then']:.0f}%",
        ],
        subtitle=[
            "Share of Summer Olympic podiums by the mix of continents on them. "
            f"Then: {n['then']:,} podiums, 1948-1976. "
            f"Now: {n['now']:,} podiums with recorded medallists, 2008-2024.",
            "Each pair of bars is one mix; the joined dots below it show which continents shared "
            "the podium.",
        ],
        note=[
            "One podium is one event, with tied and shared medals included. The Games of 1980-2004 "
            "are left out: they span the big boycotts and the break-up of the Soviet Union.",
            f"The data names no medallists for {missing} of the {held} podiums of 2020 and 2024, "
            f"{gap[2020]['missing']} at each Games: relays, doubles, crews and most small-team events.",
            "The lead does not depend on that gap: 2008-2016 alone, where every event has its medallists, gives "
            f"{before_group['none']:.0f}% no European to {before_group['all']:.0f}% all European.",
            "New sports are not the reason: in sports held in both periods, podiums with no "
            f"European still lead now, {s['none']['now']:.0f}% to {s['all']['now']:.0f}%.",
            "Continents follow the Olympic associations, so Turkey, Israel and the Soviet Union "
            "count as Europe. So do neutral athletes from Russia and Belarus in 2024.",
            "Two independent medallists in 2016 count as Asia, because they had competed for Kuwait. "
            "One refugee medallist (2024) is left unplaced. Art Competitions are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
