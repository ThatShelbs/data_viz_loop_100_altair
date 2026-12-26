"""Lane diagram: every Olympic pool and track race since 1972 in which a medal was shared."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST = 1972, 2024
LANE = 48
W, WALL, TRACK, LINE = 1500, 800, 990, 1364
# Display names, checked against the data by the fragment before the colon
SHOW = {
    (1984, "100 m freestyle"): ["Hogshead:Nancy Hogshead", "Steinseifer:Carrie Steinseifer"],
    (1988, "50 m freestyle"): ["Katrin:Katrin Meissner", "Sterkel:Jill Sterkel"],
    (2000, "50 m freestyle"): ["Ervin:Anthony Ervin", "Hall:Gary Hall Jr."],
    (2000, "100 m freestyle"): ["Thompson:Jenny Thompson", "Torres:Dara Torres"],
    (2004, "200 m backstroke"): ["Buschschulte:Antje Buschschulte", "Nakamura:Reiko Nakamura"],
    (2008, "100 m backstroke"): ["Stoeckel:Hayden Stoeckel", "Vyachanin:Arkady Vyatchanin"],
    (2008, "100 m freestyle"): ["Cielo:César Cielo", "Lezak:Jason Lezak"],
    (2012, "100 m butterfly"): ["Korotyshkin:Yevgeny Korotyshkin", "Clos:Chad le Clos"],
    (2012, "200 m freestyle"): ["Park:Park Tae-hwan", "Sun:Sun Yang"],
    (2016, "100 m butterfly"): ["Cseh:László Cseh", "Clos:Chad le Clos", "Phelps:Michael Phelps"],
    (2016, "100 m backstroke"): ["Fu:Fu Yuanhui", "Masse:Kylie Masse"],
    (2016, "100 m freestyle"): ["Manuel:Simone Manuel", "Oleksiak:Penny Oleksiak"],
    (2024, "100 m breaststroke"): ["Fink:Nic Fink", "Peaty:Adam Peaty"],
    (1984, "100 m hurdles"): ["Chardonnet:Michèle Chardonnet", "Turner:Kim Turner"],
    (2008, "100 m"): ["Simpson:Sherone Simpson", "Stewart:Kerron Stewart"],
}
# Races of broadly similar length in time: 50-200 m in the pool, 100-800 m on the track
SHORT = {
    "pool": r"(?:^|\D)(?:50|100|200) metres",
    "track": r"(?:^|\D)(?:100|110|200|400|800) metres|100 / 80 metres",
}


def races(o, sport, unit="metres"):
    """Medal rows of individual pool races, or of individual track races, by distance unit."""
    s = o[(o.season == "Summer") & (o.sport == sport)].drop_duplicates()
    s = s[~s.event.str.contains("Relay|Team|4 x|4 ×|Open Water|Marathon|Walk")]
    return s[s.event.str.contains(unit) & s.medal.notna()]


def ties(m):
    """Races where one medal went to two or more people, leaving out podiums with no gold."""
    out, vacant = [], []
    for (year, event), g in m.groupby(["year", "event"]):
        n = g.medal.value_counts()
        if n.max() < 2:
            continue
        if "Gold" not in n:
            vacant.append(f"{year} {event}")
            continue
        medal = n.idxmax()
        label = event.split(" ", 1)[1].replace("Men's ", "").replace("Women's ", "")
        label = label.split(",")[0].replace(" metres", " m").lower()
        t = g[g.medal == medal]
        people = []
        for item in SHOW[(year, label)]:
            key, name = item.split(":")
            hit = t[t.name.str.contains(key, regex=False)]
            assert len(hit) == 1, item
            people.append(f"{name} {hit.noc.iloc[0]}")
        assert len(people) == n.max()
        missing = [x for x in ("Silver", "Bronze") if x not in n]
        out.append(
            dict(
                year=int(year),
                race=("Women's " if t.sex.iloc[0] == "F" else "Men's ") + label,
                medal=medal,
                n=int(n.max()),
                people=people,
                not_awarded=missing[0].lower() if missing else None,
                distance_m=int(label.split(" ")[0]),
            )
        )
    return out, vacant


def earlier(o, sport):
    """The same count for the Games before the window, where no display names are needed."""
    m = races(o, sport).query("year < @FIRST")
    n = m.groupby(["year", "event"]).medal.value_counts().unstack(fill_value=0)
    tied = n[(n.max(axis=1) > 1) & (n["Gold"] > 0)]
    wide = races(o, sport, "metres|[Yy]ard| [Mm]ile").query("year < @FIRST")
    k = wide.groupby(["year", "event"]).medal.value_counts().unstack(fill_value=0)
    return dict(
        first_games=int(m.year.min()),
        last_games=int(m.year.max()),
        races_held=len(n),
        races_tied=len(tied),
        ties=[
            dict(
                year=int(y),
                race=e.split(" ", 1)[1],
                medal=row.idxmax(),
                n=int(row.max()),
            )
            for (y, e), row in tied.iterrows()
        ],
        races_held_with_yards_and_miles=len(k),
        races_tied_with_yards_and_miles=int(((k.max(axis=1) > 1) & (k["Gold"] > 0)).sum()),
    )


def compute():
    o = pd.read_parquet("data/olympics.parquet")
    facts = dict(first_games=FIRST, last_games=LAST)
    found = {}
    for key, sport in (("pool", "Swimming"), ("track", "Athletics")):
        every = races(o, sport)
        m = every[every.year.between(FIRST, LAST)]
        t, vacant = ties(m)
        held = m.groupby(["year", "event"]).ngroups
        found[key] = t
        facts[key] = dict(
            races_held=held,
            races_tied=len(t),
            tied_pct=round(100 * len(t) / held, 1),
            one_in=round(held / len(t)),
            longest_tied_m=max(x["distance_m"] for x in t),
            shortest_tied_m=min(x["distance_m"] for x in t),
            people_sharing=sum(x["n"] for x in t),
            left_out_no_gold=vacant,
            ties=t,
        )
        short = m[m.event.str.contains(SHORT[key])]
        facts[key]["short_races_held"] = short.groupby(["year", "event"]).ngroups
        old = facts[key]["before_1972"] = earlier(o, sport)
        facts[key]["all_years_races_held"] = held + old["races_held"]
        facts[key]["all_years_races_tied"] = len(t) + old["races_tied"]
    pool = facts["pool"]
    facts["pool_ties_2000_2016"] = sum(2000 <= x["year"] <= 2016 for x in pool["ties"])
    facts["rate_ratio"] = round(
        (pool["races_tied"] / pool["races_held"])
        / (facts["track"]["races_tied"] / facts["track"]["races_held"]),
        1,
    )
    text = json.dumps(facts, indent=2, ensure_ascii=False)
    (HERE / "facts.json").write_text(text, encoding="utf-8")
    return facts, found


def main():
    ss.enable()
    f, found = compute()
    top = 66
    height = top + LANE * len(found["pool"]) + 6
    xs, ys = alt.Scale(domain=[0, W]), alt.Scale(domain=[height, 0])
    layers = []

    def enc(**kw):
        return dict(x=alt.X("x:Q", scale=xs, axis=None), y=alt.Y("y:Q", scale=ys, axis=None), **kw)

    def text(x, y, s, size=13, color=ss.INK, weight="normal", align="left"):
        d = pd.DataFrame([dict(x=x, y=y, s=s)])
        layers.append(
            alt.Chart(d)
            .mark_text(size=size, color=color, fontWeight=weight, align=align, baseline="middle")
            .encode(**enc(text="s:N"))
        )

    def rect(x, x2, y, y2, color, opacity):
        d = pd.DataFrame([dict(x=x, x2=x2, y=y, y2=y2)])
        layers.append(
            alt.Chart(d).mark_rect(color=color, opacity=opacity).encode(**enc(x2="x2:Q", y2="y2:Q"))
        )

    def line(pts, color, width, **kw):
        d = pd.DataFrame([dict(x=a, y=b, i=i) for i, (a, b) in enumerate(pts)])
        layers.append(
            alt.Chart(d)
            .mark_line(color=color, strokeWidth=width, strokeCap="round", **kw)
            .encode(**enc(order="i:Q"))
        )

    bodies, limbs, heads = [], [], []

    def athlete(x, y, medal, kind):
        """Seen from above, moving right: x is the finish."""
        k = len(heads)
        if kind == "pool":
            for dx, w in ((-74, 1.5), (-56, 4), (-40, 6), (-30, 8.5), (-24, 6)):
                bodies.append(dict(k=k, x=x + dx, y=y, w=w, medal=medal))
            for side in (-1, 1):
                for j, (dx, dy) in enumerate(((-29, 3), (-14, 4), (-2, 2))):
                    limbs.append(dict(k=f"{k}{side}", j=j, x=x + dx, y=y + side * dy, medal=medal))
            heads.append(dict(x=x - 20, y=y, medal=medal))
        else:
            for dx, w in ((-44, 1.5), (-28, 4), (-12, 7), (-8, 7)):
                bodies.append(dict(k=k, x=x + dx, y=y, w=w, medal=medal))
            for j, dy in enumerate((-7, 7)):
                limbs.append(dict(k=f"{k}", j=j, x=x - 10, y=y + dy, medal=medal))
            heads.append(dict(x=x - 7, y=y, medal=medal))

    def result(t):
        return f"{t['n']} {t['medal'].lower()}s", (
            f"no {t['not_awarded']}" if t["not_awarded"] else ""
        )

    def lanes(rows, x0, finish, kind):
        end = top + LANE * len(rows)
        rect(x0, finish, top, end, ss.SKY if kind == "pool" else ss.SLATE, 0.16)
        for i in range(len(rows) + 1):
            y = top + LANE * i
            if kind == "pool":
                line([(x0, y), (finish, y)], ss.BLUE, 3, strokeDash=[7, 6], opacity=0.45)
            else:
                line([(x0, y), (finish, y)], ss.WHITE, 3)
        for i, t in enumerate(rows):
            y = top + LANE * (i + 0.5)
            gap = 20 if t["n"] == 2 else 15
            for j in range(t["n"]):
                athlete(finish, y + (j - (t["n"] - 1) / 2) * gap, t["medal"], kind)
            text(x0 + 14, y, str(t["year"]), 14, weight="bold")
            if kind == "pool":
                text(x0 + 62, y, t["race"], 13, weight="bold")
                text(x0 + 276, y, ", ".join(t["people"]), 13, ss.SLATE)
            else:
                text(x0 + 62, y - 9, t["race"], 13, weight="bold")
                text(x0 + 62, y + 9, ", ".join(t["people"]), 11.5, ss.SLATE)
            a, b = result(t)
            text(finish + 12, y - (8 if b else 0), a, 13, weight="bold")
            if b:
                text(finish + 12, y + 9, b, 12, ss.SLATE)
        line([(finish, top - 5), (finish, end + 5)], ss.INK, 5)

    p, r = f["pool"], f["track"]
    text(0, 14, "In the pool", 19, ss.BLUE, "bold")
    text(0, 40, f"{p['races_tied']} of {p['races_held']} individual races", 14, ss.SLATE)
    text(TRACK, 14, "On the running track", 19, weight="bold")
    text(TRACK, 40, f"{r['races_tied']} of {r['races_held']} individual races", 14, ss.SLATE)
    lanes(found["pool"], 0, WALL, "pool")
    lanes(found["track"], TRACK, LINE, "track")

    color = alt.Color("medal:N", scale=ss.fixed(ss.MEDAL), legend=None)
    b, m, h = pd.DataFrame(bodies), pd.DataFrame(limbs), pd.DataFrame(heads)
    layers += [
        alt.Chart(b)
        .mark_trail()
        .encode(
            **enc(
                detail="k:N",
                size=alt.Size("w:Q", scale=alt.Scale(domain=[0, 9], range=[0, 9]), legend=None),
                order="x:Q",
                color=color,
            )
        ),
        alt.Chart(m)
        .mark_line(strokeWidth=3, strokeCap="round", strokeJoin="round")
        .encode(**enc(detail="k:N", order="j:Q", color=color)),
        alt.Chart(h)
        .mark_circle(size=75, stroke=ss.WHITE, strokeWidth=1.5, opacity=1)
        .encode(**enc(color=color)),
    ]

    y = 236
    text(TRACK, y, "How often a medal was shared", 16, weight="bold")
    text(TRACK, y + 44, f"1 in {p['one_in']}", 34, ss.BLUE, "bold")
    text(TRACK, y + 76, "pool races", 14, ss.SLATE)
    text(TRACK + 200, y + 44, f"1 in {r['one_in']}", 34, ss.INK, "bold")
    text(TRACK + 200, y + 76, "track races", 14, ss.SLATE)
    y = 372
    text(TRACK, y, "Why the pool?", 16, weight="bold")
    for i, s in enumerate(
        [
            "Swimmers are timed to a hundredth of a second,",
            "and equal times share the medal. On the track, a photo",
            "finish can split runners a thousandth of a second apart.",
        ]
    ):
        text(TRACK, y + 26 + 21 * i, s, 14, ss.SLATE)
    y = 502
    text(TRACK, y, "Only in the short races", 16, weight="bold")
    for i, s in enumerate(
        [
            f"All {p['races_tied']} pool ties came over {p['shortest_tied_m']} to "
            f"{p['longest_tied_m']} metres, and",
            f"{f['pool_ties_2000_2016']} of them came in the five Games from 2000 to 2016.",
            f"Counting only shorter races, the pool still leads: {p['races_tied']} of "
            f"{p['short_races_held']}",
            f"at 50 to 200 metres, against {r['races_tied']} of {r['short_races_held']} on the "
            "track at 100 to 800.",
        ]
    ):
        text(TRACK, y + 26 + 21 * i, s, 14, ss.SLATE)

    p0, r0 = p["before_1972"], r["before_1972"]
    assert p0["races_tied"] == 0
    old_ties = " and ".join(f"{t['race'].lower()} of {t['year']}" for t in r0["ties"])
    chart = alt.layer(*layers).properties(width=W, height=height)
    chart = ss.finish(
        chart,
        title=f"Medals were shared in {p['races_tied']} Olympic pool races since {FIRST}, "
        f"but in only {r['races_tied']} on the running track",
        subtitle=[
            f"Every individual race with a tie for a medal, Summer Games {FIRST}-{LAST}. "
            "One lane is one race; the athletes shown at the finish shared the medal.",
        ],
        note=[
            f"Why {FIRST}: those were the first Games with official times to a hundredth of a second "
            f"in both sports. Before that ({r0['first_games']}-{r0['last_games']}) the pool had no "
            f"shared medal in {p0['races_held']} such races,",
            f"while the track had {r0['races_tied']} in {r0['races_held']}: the {old_ties}.",
            "Pool: individual races of 50 to 1,500 metres. Track: individual running and hurdles "
            "races of 100 to 10,000 metres. Relays, open water, marathons and walks are left out.",
            "Not counted as a tie: the women's 100 metres of 2000, where the data lists two "
            "silvers and no gold. The timing rules are the sports' own and are not in the data.",
            "Letters after each name are the national Olympic committee.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
