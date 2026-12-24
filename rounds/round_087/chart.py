"""Horizon chart: how the average age in each Summer Olympic sport moved from its 1976-80 level."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
THEN, NOW = [1976, 1980], [2012, 2016]
GAMES = list(range(1960, 2017, 4))
STEP = 2.0  # years of age per band
NAMES = {
    "Athletics": "Track and field",
    "Equestrianism": "Equestrian",
    "Hockey": "Field hockey",
    "Modern Pentathlon": "Modern pentathlon",
    "Water Polo": "Water polo",
}

# --- Data -------------------------------------------------------------------------------------
raw = pd.read_parquet(
    "data/olympics.parquet", columns=["id", "sex", "age", "year", "season", "sport"]
)
raw = raw[(raw["sport"] != "Art Competitions") & (raw["year"] <= 2016)]
raw["returning"] = raw["id"].map(raw.groupby("id")["year"].min()) < raw["year"]
people = raw[raw["season"] == "Summer"].drop_duplicates(["id", "year", "sport"])
held = people[people["year"].between(1972, 2016)].groupby("sport")["year"].nunique()
people = people[people["sport"].isin(held[held == 12].index)]
window = people[people["year"].isin(GAMES)]
aged = window.dropna(subset=["age"]).astype({"age": float})

then, now = aged[aged["year"].isin(THEN)], aged[aged["year"].isin(NOW)]
rows = []
for sport in sorted(aged["sport"].unique()):
    a, b = then[then["sport"] == sport], now[now["sport"] == sport]
    ra, rb = a["returning"].mean(), b["returning"].mean()
    new_a, new_b = a.loc[~a["returning"], "age"].mean(), b.loc[~b["returning"], "age"].mean()
    ret_a, ret_b = a.loc[a["returning"], "age"].mean(), b.loc[b["returning"], "age"].mean()
    mid = (ra + rb) / 2
    rows.append(
        {
            "sport": sport,
            "n": len(a) + len(b),
            "then": a["age"].mean(),
            "now": b["age"].mean(),
            "new_change": new_b - new_a,
            "from_newcomers": (new_b - new_a) * (1 - mid),
            "from_returners": (ret_b - ret_a) * mid,
            "from_more_returners": (rb - ra) * ((ret_a - new_a) + (ret_b - new_b)) / 2,
            "returning_then": ra,
            "returning_now": rb,
        }
    )
table = pd.DataFrame(rows)
table["change"] = table["now"] - table["then"]
table = table.sort_values("change", ascending=False).reset_index(drop=True)


def pooled(col):
    return float(np.average(table[col], weights=table["n"]))


def change_for(sex):
    """The same weighted within-sport change for one sex, where both periods have 30 or more."""
    a, b = (d[d["sex"] == sex].groupby("sport")["age"].agg(["mean", "size"]) for d in (then, now))
    both = a.add_suffix("_a").join(b.add_suffix("_b"), how="inner")
    both = both[(both["size_a"] >= 30) & (both["size_b"] >= 30)]
    gap = both["mean_b"] - both["mean_a"]
    average = np.average(gap, weights=both["size_a"] + both["size_b"])
    return {"sports": len(both), "older": int((gap > 0).sum()), "change": round(float(average), 2)}


n_older = int((table["change"] > 0).sum())
facts = {
    "sports": len(table),
    "sports_older": n_older,
    "sports_younger": int((table["change"] < 0).sum()),
    "average_change_years": round(pooled("change"), 2),
    "first_timers_change_years": round(pooled("new_change"), 2),
    "sports_with_older_first_timers": int((table["new_change"] > 0).sum()),
    "from_older_first_timers": round(pooled("from_newcomers"), 2),
    "from_older_returners": round(pooled("from_returners"), 2),
    "from_more_returners": round(pooled("from_more_returners"), 2),
    "share_from_older_first_timers_pct": round(
        100 * pooled("from_newcomers") / pooled("change"), 1
    ),
    "returning_share_then_pct": round(100 * float(then["returning"].mean()), 1),
    "returning_share_now_pct": round(100 * float(now["returning"].mean()), 1),
    "athletes_then": len(then),
    "athletes_now": len(now),
    "age_known_pct": round(100 * float(window["age"].notna().mean()), 1),
    "age_known_then_pct": round(
        100 * float(window.loc[window["year"].isin(THEN), "age"].notna().mean()), 1
    ),
    "men": change_for("M"),
    "women": change_for("F"),
    "by_sport": {
        r.sport: {"then": round(r.then, 1), "now": round(r.now, 1), "change": round(r.change, 1)}
        for r in table.itertuples()
    },
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

# --- Layout, in pixels ------------------------------------------------------------------------
X0, X1 = 150, 830
ROW, BAND, TOP, GAP = 34, 28, 70, 34
W, PANEL = 1400, 1110
table["base"] = [TOP + ROW * (i + 1) + (GAP if i >= n_older else 0) for i in range(len(table))]
H = int(table["base"].max()) + 12


def px(year):
    return X0 + (X1 - X0) * (year - GAMES[0]) / (GAMES[-1] - GAMES[0])


def with_breaks(xs, vs):
    """Add the points where a straight segment crosses a band edge, so folding is exact."""
    out = [(xs[0], vs[0])]
    for x0, x1, v0, v1 in zip(xs, xs[1:], vs, vs[1:]):
        cuts = [k * STEP for k in range(-4, 5) if min(v0, v1) < k * STEP < max(v0, v1)]
        out += [(x0 + (x1 - x0) * (c - v0) / (v1 - v0), c) for c in sorted(cuts, reverse=v1 < v0)]
        out.append((x1, v1))
    return out


def fold(points, key, base, height, unfold=False):
    """One record per point and band. Younger bands are mirrored upwards."""
    recs = []
    for side, sign in (("older", 1), ("younger", -1)):
        for b in range(3):
            part = [(x, min(max(sign * v - b * STEP, 0), STEP)) for x, v in points]
            if max(d for _, d in part) <= 0:
                continue
            floor = base - (b * height if unfold else 0)
            recs += [
                {"id": f"{key}-{side}{b}", "tone": f"{side}{b}", "band": b, "x": x}
                | {"y": floor - d / STEP * height, "y2": floor}
                for x, d in part
            ]
    return recs


means = aged.groupby(["sport", "year"])["age"].mean()
recs, swim, first = [], None, []
for r in table.itertuples():
    s = means[r.sport]
    start = GAMES[-1]
    while start - 4 in s.index:
        start -= 4
    s = s[s.index >= start]
    first.append(px(start))
    pts = with_breaks([px(y) for y in s.index], list(s.to_numpy() - r.then))
    recs += fold(pts, r.sport, r.base, BAND)
    if r.sport == "Swimming":
        swim = pts
bands = pd.DataFrame(recs)

SX, SY = alt.Scale(domain=[0, W], nice=False), alt.Scale(domain=[H, 0], nice=False)
X, Y = alt.X("x:Q", scale=SX, axis=None), alt.Y("y:Q", scale=SY, axis=None)
TONES = {
    "older0": (ss.SKY, 0.55),
    "older1": (ss.BLUE, 1),
    "older2": (ss.INK, 1),
    "younger0": (ss.SLATE, 0.3),
    "younger1": (ss.SLATE, 0.85),
}


def area(df):
    layers = []
    for tone, (color, opacity) in TONES.items():
        d = df[df["tone"] == tone]
        if d.empty:
            continue
        under = alt.Chart(d).mark_area(color=ss.WHITE, opacity=1, line=False)
        fill = alt.Chart(d).mark_area(color=color, opacity=opacity, line=False)
        layers += [
            m.encode(x=X, y=Y, y2="y2:Q", detail="id:N")
            for m in ([fill] if tone.endswith("0") else [under, fill])
        ]
    return layers


def text(items, size=12, color=ss.SLATE, weight="normal", align="left", **kw):
    d = pd.DataFrame(items, columns=["x", "y", "t"])
    mark = alt.Chart(d).mark_text(
        fontSize=size, color=color, fontWeight=weight, align=align, baseline="alphabetic", **kw
    )
    return mark.encode(x=X, y=Y, text="t:N")


def rules(items, color=ss.MIST, width=1, dash=(1, 0)):
    d = pd.DataFrame(items, columns=["x", "y", "x2", "y2"])
    mark = alt.Chart(d).mark_rule(color=color, strokeWidth=width, strokeDash=list(dash))
    return mark.encode(x=X, y=Y, x2="x2:Q", y2="y2:Q")


last_old, last = table["base"].iloc[n_older - 1], table["base"].iloc[-1]
C1, C2, C3 = 920, 992, 1062
base = table["base"]
ref0, ref1 = px(1976), px(1980)
layers = [
    alt.Chart(pd.DataFrame([{"x": ref0 - 8, "x2": ref1 + 8, "y": 40, "y2": last}]))
    .mark_rect(color=ss.CLOUD)
    .encode(x=X, x2="x2:Q", y=Y, y2="y2:Q"),
    *area(bands),
    rules([(x, b, X1, b) for x, b in zip(first, base)], color=ss.SLATE, width=0.6),
    text(
        [(X0 - 14, b - 8, NAMES.get(s, s)) for b, s in zip(base, table["sport"])],
        13,
        ss.INK,
        600,
        "right",
    ),
    text([(px(y), 60, str(y)) for y in GAMES if y not in THEN], align="center"),
    text([(px(y), 60, str(y)) for y in THEN], color=ss.INK, weight="bold", align="center"),
    text([((ref0 + ref1) / 2, 32, "Starting level")], color=ss.INK, weight="bold", align="center"),
    text([(C2, 32, "Average age")], align="right"),
    text([(C1, 60, "1976-80"), (C2, 60, "2012-16"), (C3, 60, "Change")], align="right"),
    text([(C1, b - 8, f"{v:.1f}") for b, v in zip(base, table["then"])], 13, align="right"),
    text([(C2, b - 8, f"{v:.1f}") for b, v in zip(base, table["now"])], 13, align="right"),
    text(
        [(C3, b - 8, f"{v:+.1f}".replace("-", "\u2212")) for b, v in zip(base, table["change"])],
        13,
        ss.INK,
        "bold",
        "right",
    ),
    text(
        [(X0, last_old + 25, f"Younger than in 1976-80: {len(table) - n_older} sports")],
        13,
        ss.INK,
        "bold",
    ),
    text([(X0, 32, f"Older: {n_older} sports")], 13, ss.BLUE, "bold"),
]

# Side panel: swimming unfolded, the colour key, and where the rise comes from
KW, KH, KY = 230, 34, 250
key_pts = [(PANEL + 30 + (x - X0) / (X1 - X0) * KW, v) for x, v in swim]
key = pd.DataFrame(fold(key_pts, "key", KY, KH, unfold=True))
folded = pd.DataFrame(fold(key_pts, "folded", KY + 84, BAND))
kx = PANEL + 30
swatches = [
    ("younger1", "2 to 4 years younger"),
    ("younger0", "up to 2 years younger"),
    ("older0", "up to 2 years older"),
    ("older1", "2 to 4 years older"),
    ("older2", "more than 4 years older"),
]
layers += [
    text([(PANEL, 60, "How to read a strip")], 14, ss.INK, "bold"),
    text(
        [
            (PANEL, 82, "Swimming as an ordinary area chart,"),
            (PANEL, 99, "years older than in 1976-80:"),
        ]
    ),
    rules([(kx, KY - k * KH, kx + KW, KY - k * KH) for k in range(4)]),
    *area(key),
    text([(kx - 8, KY - k * KH + 4, f"+{2 * k}" if k else "0") for k in range(4)], align="right"),
    text(
        [
            (PANEL, KY + 26, "Cut it every 2 years and drop the slices"),
            (PANEL, KY + 43, "onto one line. Darker means further away:"),
        ]
    ),
    *area(folded),
    rules([(kx, KY + 84, kx + KW, KY + 84)], color=ss.SLATE, width=0.6),
]
for i, (tone, label) in enumerate(swatches):
    y = KY + 108 + 23 * i
    color, opacity = TONES[tone]
    box = pd.DataFrame([{"x": kx, "x2": kx + 26, "y": y, "y2": y + 15}])
    layers += [
        alt.Chart(box)
        .mark_rect(color=color, opacity=opacity)
        .encode(x=X, x2="x2:Q", y=Y, y2="y2:Q"),
        text([(kx + 36, y + 12, label)]),
    ]
WY = 545
parts = [
    ("from_older_first_timers", "First-timers are older"),
    ("from_older_returners", "Returning athletes are older"),
    ("from_more_returners", "More athletes are returning"),
]
layers += [
    text(
        [(PANEL, WY, f"Why the average rose {facts['average_change_years']:.1f} years")],
        14,
        ss.INK,
        "bold",
    ),
    text([(PANEL, WY + 21, "Average within the 23 sports")]),
]
for i, (k, label) in enumerate(parts):
    y = WY + 56 + 36 * i
    color = ss.BLUE if i == 0 else ss.SLATE
    layers += [
        text([(PANEL, y, f"+{facts[k]:.1f}")], 22, color, "bold"),
        text(
            [(PANEL + 56, y - 2, label)],
            13,
            ss.INK if i == 0 else ss.SLATE,
            "bold" if i == 0 else "normal",
        ),
    ]
layers.append(
    text(
        [
            (
                PANEL,
                WY + 162,
                f"First-timers' average age rose {facts['first_timers_change_years']:.1f} years.",
            ),
            (
                PANEL,
                WY + 179,
                f"They were {100 - facts['returning_share_now_pct']:.0f}% of the field in 2012-16,",
            ),
            (
                PANEL,
                WY + 196,
                f"down from {100 - facts['returning_share_then_pct']:.0f}% in 1976-80.",
            ),
        ]
    )
)

ss.enable()
chart = alt.layer(*layers).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=[
        f"By 2016, athletes were older than around 1980 in {n_older} of {len(table)} Olympic sports.",
        f"Even first-timers were {facts['first_timers_change_years']:.1f} years older",
    ],
    subtitle="Average age of competitors in each sport at the Summer Games, 1960-2016, compared with the same sport in 1976-80. Blue and black: older. Grey: younger.",
    note=[
        f"Sports held at every Summer Games from 1972 to 2016. Each athlete counts once per sport and Games. Age is known for {facts['age_known_pct']:.0f}% of them. Averages weight sports by their athletes in the two periods.",
        "Men's football has had an age limit since 1992 (under 23, with up to three older players from 1996). The lines between Games are straight. Strips start when a sport began its unbroken run; judo in 1964 is not shown.",
        "Stops at 2016 because later ages are approximate and many returning athletes have a new id, so first-timers cannot be told apart reliably.",
    ],
)
ss.save(chart, HERE)
