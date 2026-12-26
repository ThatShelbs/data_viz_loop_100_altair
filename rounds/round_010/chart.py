"""Concentration curves of athletes and medals across Olympic teams ordered by size."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
YEARS = (2000, 2016)
SMALL, LARGE = 10, 200

o = pd.read_parquet(DATA / "olympics.parquet", columns=["id", "noc", "year", "season"])
m = pd.read_parquet(DATA / "medal_table.parquet", columns=["noc", "year", "season", "total"])
o = o[(o.season == "Summer") & o.year.between(*YEARS)]
m = m[(m.season == "Summer") & m.year.between(*YEARS)]

# One row per team: a delegation at one Games, with its size and its medals
teams = o.groupby(["year", "noc"]).id.nunique().rename("athletes").reset_index()
teams = teams.merge(m[["year", "noc", "total"]], how="left", on=["year", "noc"])
teams["total"] = teams.total.fillna(0)

# Cumulate over distinct sizes, so equal-sized teams share one straight segment
by_size = teams.groupby("athletes").agg(
    teams=("noc", "size"), people=("athletes", "sum"), medals=("total", "sum")
)
cum = by_size.cumsum() / by_size.sum()
curve = pd.concat([pd.DataFrame([[0.0, 0.0, 0.0]], columns=cum.columns), cum], ignore_index=True)

s, big = teams[teams.athletes <= SMALL], teams[teams.athletes > LARGE]
n_t, n_a, n_m = len(teams), int(teams.athletes.sum()), int(teams.total.sum())
f = {
    "teams": n_t,
    "athletes": n_a,
    "medals": n_m,
    "small_teams": len(s),
    "small_team_share_pct": round(100 * len(s) / n_t, 1),
    "small_athletes": int(s.athletes.sum()),
    "small_athlete_share_pct": round(100 * s.athletes.sum() / n_a, 1),
    "small_medals": int(s.total.sum()),
    "small_medal_share_pct": round(100 * s.total.sum() / n_m, 1),
    "small_medals_if_proportional": round(n_m * s.athletes.sum() / n_a),
    "small_teams_with_a_medal": int((s.total > 0).sum()),
    "large_teams": len(big),
    "large_team_share_pct": round(100 * len(big) / n_t),
    "large_athlete_share_pct": round(100 * big.athletes.sum() / n_a),
    "large_medal_share_pct": round(100 * big.total.sum() / n_m),
    "small_medals_by_games": {str(k): int(v) for k, v in s.groupby("year").total.sum().items()},
}
(HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")

ss.enable()
SCALE = alt.Scale(domain=[0, 1], nice=False)
TICKS = [0, 0.25, 0.5, 0.75, 1]
X_TITLE = "Share of teams, counted from the smallest to the largest"
X = alt.X(
    "teams:Q", scale=SCALE, axis=alt.Axis(format="%", values=TICKS, grid=False, title=X_TITLE)
)


def y(field):
    axis = alt.Axis(format="%", values=TICKS, title="Share of all athletes, or of all medals")
    return alt.Y(f"{field}:Q", scale=SCALE, axis=axis)


def label(x, top, lines, color=ss.SLATE, size=14, weight="normal", align="left"):
    return (
        alt.Chart(pd.DataFrame({"teams": [x], "y": [top]}))
        .mark_text(
            text=lines,
            color=color,
            fontSize=size,
            fontWeight=weight,
            align=align,
            baseline="top",
            lineHeight=round(size * 1.4),
        )
        .encode(X, y("y"))
    )


base = alt.Chart(curve)
even = alt.Chart(pd.DataFrame({"teams": [0, 1], "even": [0, 1]}))
xs, xb = len(s) / n_t, 1 - len(big) / n_t
at = {x: cum.iloc[(cum.teams - x).abs().argmin()] for x in (xs, xb)}
dots = pd.DataFrame(
    [
        {"teams": x, "y": at[x][c], "c": col}
        for x in (xs, xb)
        for c, col in (("people", ss.SLATE), ("medals", ss.BLUE))
    ]
)
stems = pd.DataFrame(
    [
        {"teams": xs, "y": 0, "y2": xs},
        {"teams": xb, "y": 0, "y2": at[xb].people},
    ]
)

chart = alt.layer(
    base.mark_area(color=ss.BLUE, opacity=0.14).encode(X, y("people"), alt.Y2("medals:Q")),
    even.mark_line(color=ss.SLATE, strokeWidth=1.5, strokeDash=[5, 5]).encode(X, y("even")),
    alt.Chart(stems).mark_rule(color=ss.INK, strokeWidth=1.25).encode(X, y("y"), alt.Y2("y2:Q")),
    base.mark_line(color=ss.SLATE, strokeWidth=3).encode(X, y("people")),
    base.mark_line(color=ss.BLUE, strokeWidth=5).encode(X, y("medals")),
    alt.Chart(dots)
    .mark_point(size=130, stroke=ss.WHITE, strokeWidth=1.5, opacity=1)
    .encode(X, y("y"), color=alt.Color("c:N", scale=None)),
    # The key reading: the smaller half
    label(0.03, 0.95, f"{f['small_teams']} teams of ten athletes or fewer", ss.INK, 20, "bold"),
    label(0.03, 0.89, f"{f['small_team_share_pct']}% of all teams", ss.INK, 16, "bold"),
    label(0.03, 0.85, f"{f['small_athlete_share_pct']}% of all athletes", ss.SLATE, 16, "bold"),
    label(0.03, 0.81, f"{f['small_medal_share_pct']}% of all medals", ss.BLUE, 16, "bold"),
    label(
        0.03,
        0.73,
        [
            "Medals in line with their athletes would",
            f"have meant about {f['small_medals_if_proportional']}. They won {f['small_medals']}.",
        ],
    ),
    label(xs - 0.012, 0.15, "Teams of ten or fewer", ss.INK, 14, "bold", "right"),
    label(xs - 0.012, 0.12, "end here", ss.INK, 14, "bold", "right"),
    # The other end
    label(
        xb,
        0.665,
        [
            f"{f['large_teams']} teams of more than 200 athletes",
            "run from this line to the right edge",
        ],
        ss.INK,
        14,
        "bold",
        "right",
    ),
    label(
        xb,
        0.605,
        [
            f"{f['large_team_share_pct']}% of all teams. Their share is the climb",
            "from each dot up to 100%:",
            f"{f['large_athlete_share_pct']}% of athletes, {f['large_medal_share_pct']}% of medals",
        ],
        align="right",
    ),
    # Line names
    label(0.655, 0.72, "If every team were equal", align="right"),
    label(0.70, 0.225, "Athletes", ss.SLATE, 17, "bold", "right"),
    label(0.80, 0.105, "Medals", ss.BLUE, 17, "bold"),
).properties(width=980, height=720)

chart = ss.finish(
    chart,
    title=[
        "Half of Summer Olympic teams brought ten athletes or fewer,",
        f"and together they won {f['small_medals']} of {n_m:,} medals",
    ],
    subtitle=[
        "Running share of athletes and medals as teams are added from smallest to largest. "
        f"Five Summer Games, {YEARS[0]}-{YEARS[1]}.",
        f"A team is one delegation at one Games: {n_t:,} teams, {n_a:,} athletes.",
    ],
    note=[
        "A team-sport medal counts once, however many athletes share it. "
        "Teams of equal size are added together.",
        "Athletes are counted once per Games. Stops at 2016 because many later entries "
        "have no country recorded. Includes independent and refugee teams.",
    ],
)
if __name__ == "__main__":
    ss.save(chart, HERE)
