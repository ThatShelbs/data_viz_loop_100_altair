"""Kaplan-Meier curves of the wait from a nation's Olympic debut to its first medal."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
START, END, SHOWN = 1948, 2024, 60
SMALL, LARGE = 5, 20

# One country under several codes
MERGE = {"LIB": "LBN", "YAR": "YEM", "YMD": "YEM", "VNM": "VIE", "MAL": "MAS", "NBO": "MAS"}
# Teams that continued, split from or combined earlier Olympic teams, and non-national teams
SOVIET = "URS EUN RUS ROC KGZ TKM UZB AZE ARM GEO MDA KAZ BLR TJK UKR LTU LAT EST".split()
YUGOSLAV_CZECH = "SCG SLO BIH CRO MKD MNE KOS CZE SVK".split()
OTHER = "FRG GDR SAA WIF UAR RHO IOA AIN ROT EOR".split()

o = pd.read_parquet(DATA / "olympics.parquet", columns=["id", "noc", "year", "season", "sport"])
m = pd.read_parquet(DATA / "medal_table.parquet", columns=["noc", "year", "season"])
names = pd.read_csv(DATA / "reference" / "noc.csv").set_index("noc").name
for t in (o, m):
    t["noc"] = t.noc.replace(MERGE)
o = o[(o.season == "Summer") & (o.year != 1906) & (o.sport != "Art Competitions")]
m = m[(m.season == "Summer") & (m.year != 1906)]

size = o.dropna(subset="noc").groupby(["noc", "year"]).id.nunique().rename("team").reset_index()
d = size.groupby("noc").agg(debut=("year", "first"), team=("team", "first"))
d["first_medal"] = m.groupby("noc").year.min()
d = d[(d.debut >= START) & ~d.index.isin(SOVIET + YUGOSLAV_CZECH + OTHER)]
d["won"] = d.first_medal.notna()
d["wait"] = (d.first_medal.fillna(END) - d.debut).astype(int)


def survival(x):
    """Product-limit estimate at each four-year step: share still without a medal."""
    wait, won = x.wait.to_numpy(), x.won.to_numpy()
    s, rows = 1.0, [{"years": 0, "share": 1.0}]
    for t in range(0, END - START + 1, 4):
        followed = int((wait >= t).sum())
        if followed == 0:
            break
        s *= 1 - ((wait == t) & won).sum() / followed
        rows.append({"years": t, "share": s, "followed": followed})
    return pd.DataFrame(rows)


def median(x):
    c = survival(x)
    hit = c[c.share <= 0.5]
    return int(hit.years.iloc[0]) if len(hit) else None


groups = {"all": d, "small": d[d.team <= SMALL], "large": d[d.team >= LARGE]}
curves = {k: survival(x) for k, x in groups.items()}
medians = {k: median(x) for k, x in groups.items()}

rng = np.random.default_rng(18)
boot = [median(d.iloc[rng.integers(0, len(d), len(d))]) or np.inf for _ in range(1000)]
lo, hi = np.quantile(boot, [0.025, 0.975], method="nearest")
waiting = d[~d.won].sort_values("debut")
longest = waiting.index[0]
large_waiting = groups["large"][~groups["large"].won]
assert len(large_waiting) == 1
mid = d[(d.team > SMALL) & (d.team < LARGE)]

f = {
    "nations": len(d),
    "still_without_medal": len(waiting),
    "nations_by_group": {k: len(x) for k, x in groups.items()},
    "still_without_medal_by_group": {k: int((~x.won).sum()) for k, x in groups.items()},
    "median_wait_years": medians,
    "median_wait_all_ci95": [int(lo), int(hi) if np.isfinite(hi) else None],
    "median_wait_6_to_19": median(mid),
    "nations_6_to_19": len(mid),
    "medal_at_debut": int(((d.wait == 0) & d.won).sum()),
    "large_team_nations": {
        names[k]: [int(r.debut), int(r.team), int(r.wait), bool(r.won)]
        for k, r in groups["large"].iterrows()
    },
    "large_team_won": int(groups["large"].won.sum()),
    "large_team_still_waiting": names[large_waiting.index[0]],
    "large_team_still_waiting_years": int(large_waiting.wait.iloc[0]),
    "longest_waiting": names[longest],
    "longest_waiting_debut": int(waiting.debut.iloc[0]),
    "longest_waiting_years": int(waiting.wait.iloc[0]),
    "share_waiting_at_60": {
        k: round(100 * float(c[c.years == 60].share.iloc[0]), 1) for k, c in curves.items()
    },
    "followed_60_years": {k: int(c[c.years == 60].followed.iloc[0]) for k, c in curves.items()},
}
(HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")

ss.enable()
STYLE = {"small": (ss.SLATE, 3), "all": (ss.INK, 5), "large": (ss.BLUE, 4)}
XS = alt.Scale(domain=[0, SHOWN], nice=False)
X = alt.X(
    "years:Q",
    scale=XS,
    axis=alt.Axis(
        values=list(range(0, SHOWN + 1, 10)),
        grid=False,
        labelFlush=False,
        title="Years since the nation's first Summer Games",
    ),
)
Y = alt.Y(
    "share:Q",
    scale=alt.Scale(domain=[0, 1], nice=False),
    axis=alt.Axis(
        format="%", values=[0, 0.25, 0.5, 0.75, 1], title="Nations still without a medal"
    ),
)


def label(x, y, lines, color=ss.SLATE, size=14, weight="normal", align="left"):
    return (
        alt.Chart(pd.DataFrame({"years": [x], "share": [y]}))
        .mark_text(
            text=lines,
            color=color,
            fontSize=size,
            fontWeight=weight,
            align=align,
            baseline="top",
            lineHeight=round(size * 1.35),
        )
        .encode(X, Y)
    )


layers = [
    alt.Chart(pd.DataFrame({"years": [0], "x2": [SHOWN], "share": [0.5]}))
    .mark_rule(color=ss.SLATE, strokeDash=[5, 5], strokeWidth=1.25)
    .encode(X, Y, x2="x2:Q")
]
for k, (color, width) in STYLE.items():
    c = curves[k][curves[k].years <= SHOWN]
    at = pd.DataFrame({"years": [medians[k]], "share": [0.5], "end": [0]})
    layers += [
        alt.Chart(at)
        .mark_rule(color=color, strokeWidth=1.25, strokeDash=[2, 3])
        .encode(X, Y, y2="end:Q"),
        alt.Chart(c)
        .mark_line(interpolate="step-after", color=color, strokeWidth=width)
        .encode(X, Y),
        alt.Chart(at)
        .mark_point(color=color, size=170, stroke=ss.WHITE, strokeWidth=2, opacity=1)
        .encode(X, Y),
    ]
    big = 24 if k == "all" else 17
    layers.append(
        label(medians[k] - 0.7, 0.475, f"{medians[k]} years", color, big, "bold", "right")
    )

n = f["nations_by_group"]
share60 = {k: v / 100 for k, v in f["share_waiting_at_60"].items()}
layers += [
    label(9.3, 0.54, "Half of the nations have won a medal", ss.SLATE, 12),
    label(61, share60["small"] + 0.03, "Five athletes or fewer", ss.SLATE, 15, "bold"),
    label(61, share60["small"] - 0.01, f"at the first Games ({n['small']} nations)"),
    label(61, share60["all"] + 0.03, "All new nations", ss.INK, 17, "bold"),
    label(61, share60["all"] - 0.015, f"{n['all']} nations"),
    label(8.8, 0.295, "20 athletes or more", ss.BLUE, 15, "bold"),
    label(8.8, 0.24, f"at the first Games ({n['large']} nations)"),
    label(41, 0.125, f"{f['large_team_won']} of the {n['large']} have won", ss.BLUE, 15, "bold"),
    label(
        41,
        0.08,
        [
            f"{f['large_team_still_waiting']} is still waiting, but has been",
            f"followed for {f['large_team_still_waiting_years']} years, not {SHOWN}.",
        ],
    ),
    label(37, 0.95, f"{len(waiting)} of the {len(d)} are still waiting", ss.INK, 17, "bold"),
    label(
        37,
        0.90,
        [
            f"{names[longest]} has waited longest: {f['longest_waiting_years']} years,",
            f"since its debut in {f['longest_waiting_debut']}.",
        ],
    ),
]
main = alt.layer(*layers).properties(width=980, height=560)

# Nations still being followed under each point of the axis
rows = pd.DataFrame(
    [
        {"years": t, "row": name, "n": int(((x := groups[k]).wait >= t).sum()), "c": STYLE[k][0]}
        for k, name in (("small", "5 or fewer"), ("all", "All nations"), ("large", "20 or more"))
        for t in range(0, SHOWN + 1, 10)
    ]
)
table = (
    alt.Chart(
        rows,
        title=alt.TitleParams(
            "Nations followed that long with no medal before then",
            fontSize=12,
            color=ss.SLATE,
            fontWeight="normal",
            anchor="start",
            frame="group",
            offset=6,
        ),
    )
    .mark_text(fontSize=13, fontWeight="bold")
    .encode(
        alt.X("years:Q", scale=XS, axis=None),
        alt.Y(
            "row:N",
            sort=None,
            title=None,
            axis=alt.Axis(domain=False, ticks=False, labelPadding=26),
        ),
        text="n:Q",
        color=alt.Color("c:N", scale=None),
    )
    .properties(width=980, height=66)
)

chart = ss.finish(
    alt.vconcat(main, table, spacing=14),
    title=[
        f"Half of new Olympic nations wait {medians['all']} years or more for a first medal;",
        f"those that arrive with 20 or more athletes typically wait {medians['large']}",
    ],
    subtitle=[
        f"Estimated share of nations still without a Summer Games medal, by years since their "
        f"debut. {len(d)} nations that debuted from {START}, followed to {END}.",
        "Each step down is nations winning their first medal. Dots mark the median wait.",
    ],
    note=[
        "Kaplan-Meier estimate: nations with no medal yet count for as long as they have been "
        "followed. "
        f"95% interval for the overall median: {f['median_wait_all_ci95'][0]} to "
        f"{f['median_wait_all_ci95'][1]} years.",
        f"The {n['large']}-nation group is small, and few nations can be followed for 60 years. "
        f"Not drawn: {len(mid)} nations with 6 to 19 athletes, median {f['median_wait_6_to_19']} years.",
        "Left out: the Soviet Union and the states formed from it, Yugoslavia or Czechoslovakia; "
        "East and West Germany, Saar, two short-lived federations, Rhodesia, neutral and refugee teams.",
        "Merged: Malaya and North Borneo with Malaysia, North and South Yemen with Yemen, "
        "South Vietnam with Vietnam, and the two codes for Lebanon (LIB and LBN).",
    ],
)
if __name__ == "__main__":
    ss.save(chart, HERE)
