"""Paired word clouds: surnames sized by the share of a country's Olympic medals they had a hand in."""

import json
import math
import re
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

OUT = Path(__file__).parent
MEDAL = ["year", "event", "noc", "medal"]
SUFFIX = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv", "v"}
PARTICLE = {"van", "von", "de", "la", "der", "du", "del", "st."}
W, H = 1280, 750
SCALE = 310  # font size in px for a surname with a hand in 100% of the medals
MIN_FONT = 13


def western(name):
    """Last word of the name, without married names, nicknames or suffixes; keeps 'Van', 'De La'."""
    words = re.sub(r'\([^)]*\)|"[^"]*"', "", name).replace(",", " ").split()
    words = [w for w in words if w.lower() not in SUFFIX]
    out = [words.pop()]
    while len(words) > 1 and words[-1].lower() in PARTICLE:
        out.insert(0, words.pop())
    return " ".join(out)


def korean(name):
    """First word of the name; two entries in the data are written the Western way round."""
    words = name.split()
    return words[-1] if words[0] in ("Viktor", "Yu-Na") else words[0]


def tally(o, nocs, surname):
    d = o[o.noc.isin(nocs)].copy()
    d["surname"] = d.name.map(surname)
    medals = len(d.drop_duplicates(MEDAL))
    t = d.drop_duplicates([*MEDAL, "surname"]).groupby("surname").size().rename("medals").to_frame()
    t["athletes"] = d.groupby("surname").id.nunique()
    t = t.reset_index().sort_values(["medals", "surname"], ascending=[False, True])
    t["share"] = t.medals / medals
    return d, medals, t.reset_index(drop=True)


def width_em(text):
    """Approximate width of a bold word, in multiples of the font size."""
    narrow = {"i": 0.31, "l": 0.31, "j": 0.33, "r": 0.42, "t": 0.41, "f": 0.38, "I": 0.34}
    wide = {"m": 0.93, "w": 0.83, "M": 0.95, "W": 1.02, "O": 0.79, "G": 0.74, "H": 0.79, "N": 0.80}
    size = {**narrow, **wide, " ": 0.3, "'": 0.3, "-": 0.42, "J": 0.46}
    return sum(size.get(c, 0.70 if c.isupper() else 0.62) for c in text)


def pack(t, cx, cy, radius):
    """Put each word, largest first, at the free spot nearest the centre."""
    step = 2
    gx, gy = np.meshgrid(np.arange(-radius, radius + 1, step), np.arange(-radius, radius + 1, step))
    gx, gy = gx.ravel(), gy.ravel()
    order = np.lexsort((np.arctan2(gy, gx), gx**2 + gy**2))
    gx, gy = gx[order].astype(float), gy[order].astype(float)
    free_boxes, out = [], []
    for r in t.itertuples():
        font = SCALE * math.sqrt(r.share)
        pad = 1.5 + 0.03 * font
        hw = width_em(r.surname) * font / 2 + pad
        up = 0.74 * font
        down = (0.22 if set(r.surname) & set("gjpqy") else 0.02) * font
        hh = (up + down) / 2 + pad
        ok = np.ones(len(gx), dtype=bool)
        for bx, by, bw, bh in free_boxes:
            ok &= (np.abs(gx - bx) >= hw + bw) | (np.abs(gy - by) >= hh + bh)
        i = int(np.argmax(ok))
        if not ok[i]:
            raise ValueError(f"no room for {r.surname}")
        free_boxes.append((gx[i], gy[i], hw, hh))
        out.append((cx + gx[i], cy + gy[i] + (up - down) / 2, font))
    return t.assign(**dict(zip(["x", "y", "font"], map(list, zip(*out)))))


o = pd.read_parquet("data/olympics.parquet")
o = o[(o.sport != "Art Competitions") & (o.year != 1906) & (o.year <= 2016) & o.medal.notna()]
o = o.drop_duplicates()
kd, k_medals, k = tally(o, ["KOR", "PRK"], korean)
ud, u_medals, u = tally(o, ["USA"], western)
kim = kd[kd.surname == "Kim"]
kim_medals = kim.drop_duplicates(MEDAL)
mt = pd.read_parquet("data/medal_table.parquet")
mt = mt[(mt.year != 1906) & (mt.year <= 2016)]
official = mt.groupby("noc").total.sum()
big3 = kd[kd.surname.isin(k.surname[:3])].drop_duplicates(MEDAL)
top = u.iloc[0]


def names_needed(d, t, target, orders=300):
    """How many top names together reach the target share, over random orders of tied names."""
    medal = d.groupby(MEDAL).ngroup()
    held = {s: set(g) for s, g in medal.groupby(d.surname)}
    goal = target * medal.nunique()
    rng = np.random.default_rng(96)
    counts = []
    for _ in range(orders):
        order = np.lexsort((rng.random(len(t)), -t.medals.to_numpy()))
        seen, n = set(), 0
        while len(seen) < goal:
            seen |= held[t.surname.iloc[order[n]]]
            n += 1
        counts.append(n)
    return counts


def pct(v):
    return round(100 * float(v), 1)


needed = names_needed(ud, u, len(kim_medals) / k_medals)
facts = {
    "korea_medals": k_medals,
    "korea_medals_official": int(official[["KOR", "PRK"]].sum()),
    "korea_south_north": [int((kd.drop_duplicates(MEDAL).noc == n).sum()) for n in ("KOR", "PRK")],
    "korea_medallists": int(kd.id.nunique()),
    "korea_surnames": len(k),
    "korea_top5": k.head(5)[["surname", "medals", "athletes"]].to_dict("records"),
    "kim_medals": len(kim_medals),
    "kim_golds": int((kim_medals.medal == "Gold").sum()),
    "kim_athletes": int(kim.id.nunique()),
    "kim_medal_share_pct": pct(len(kim_medals) / k_medals),
    "kim_athlete_share_pct": pct(kim.id.nunique() / kd.id.nunique()),
    "kim_lee_park_medals": len(big3),
    "kim_lee_park_share_pct": pct(len(big3) / k_medals),
    "kenya_medals_official": int(official["KEN"]),
    "usa_medals": u_medals,
    "usa_medals_official": int(official["USA"]),
    "usa_medallists": int(ud.id.nunique()),
    "usa_surnames": len(u),
    "usa_top5": u.head(5)[["surname", "medals", "athletes"]].to_dict("records"),
    "usa_top_share_pct": pct(top.share),
    "usa_surnames_to_reach_kim_share_about": int(round(np.median(needed), -1)),
    "usa_surnames_to_reach_kim_share_range": [min(needed), max(needed)],
    "korea_medal_years": [int(kd.year.min()), int(kd.year.max())],
    "usa_medal_years": [int(ud.year.min()), int(ud.year.max())],
}
drawn = u[SCALE * np.sqrt(u.share) >= MIN_FONT]
facts["usa_surnames_drawn"] = len(drawn)
facts["usa_min_medals_drawn"] = int(drawn.medals.min())
(OUT / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

cloud = pd.concat([pack(k, 300, 366, 300), pack(drawn, 970, 366, 300)], ignore_index=True)
cloud["color"] = np.where(cloud.index.isin([0, len(k)]), ss.BLUE, ss.SLATE)

ss.enable()
X = alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None)
Y = alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None)
COLOR = alt.Color("color:N", scale=None)
words = (
    alt.Chart(cloud)
    .mark_text(baseline="alphabetic", fontWeight="bold")
    .encode(x=X, y=Y, text="surname:N", color=COLOR, size=alt.Size("font:Q", scale=None))
)


def line(y, size, weight, left, right, color=ss.SLATE):
    d = pd.DataFrame({"x": [300, 970], "y": y, "text": [left, right]})
    return (
        alt.Chart(d)
        .mark_text(fontSize=size, fontWeight=weight, color=color, baseline="middle")
        .encode(x=X, y=Y, text="text:N")
    )


f = facts
captions = [
    line(12, 20, "bold", "South and North Korea", "United States", ss.INK),
    line(
        36,
        13,
        "normal",
        f"{k_medals:,} medals, {f['korea_medal_years'][0]}-{f['korea_medal_years'][1]}",
        f"{u_medals:,} medals, {f['usa_medal_years'][0]}-{f['usa_medal_years'][1]}",
    ),
    line(
        698,
        17,
        "bold",
        f"Kim: {f['kim_medals']} medals ({f['kim_medal_share_pct']:.0f}%), {f['kim_golds']} gold",
        f"{top.surname}: {top.medals} medals ({f['usa_top_share_pct']:.1f}%)",
        ss.BLUE,
    ),
    line(
        723,
        13,
        "normal",
        f"More than Kenya had won by 2016 ({f['kenya_medals_official']}), shared by "
        f"{f['kim_athletes']} athletes named Kim",
        f"It takes about {f['usa_surnames_to_reach_kim_share_about']} of the most successful American "
        "names together to match Kim's share",
    ),
]
chart = alt.layer(words, *captions).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=[
        f"Athletes named Kim shared in {f['kim_medal_share_pct']:.0f}% of the two Koreas' Olympic medals;",
        f"America's top surname, {top.surname}, reached {f['usa_top_share_pct']:.1f}%",
    ],
    subtitle=[
        "Surnames of Olympic medallists, Summer and Winter Games to 2016. The bigger the letters, "
        "the larger the share of the country's medals",
        "won by an athlete or a team with that name in it. Both clouds use the same scale.",
    ],
    note=[
        "A medal counts once per name, however many teammates share it, so a team medal can count "
        "for several names. Letter area is proportional to share; long names look bigger.",
        f"Korea: all {len(k)} surnames, spelled as in the data (Lee, Li and Ri are kept apart). "
        f"United States: the {len(drawn)} of {len(u):,} surnames with "
        f"{f['usa_min_medals_drawn']} or more medals; the rest are too small to print.",
        "Leaves out the 1906 Games and Art Competitions. Kenya's total is its official medal "
        "count to 2016.",
    ],
)
ss.save(chart, OUT)
