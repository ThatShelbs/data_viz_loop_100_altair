"""European teams at two equally distant Games, 1956 and 2000: discs inside rings."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
GAMES = {1956: (1952, 1960, "Melbourne 1956"), 2000: (1996, 2004, "Sydney 2000")}
# Stayed away from Melbourne over the Soviet invasion of Hungary (history, not in the data).
BOYCOTT_1956 = ["Netherlands", "Spain", "Switzerland"]
STEP = 94  # px between nations
LEFT = 214  # px kept for the row labels
MAX_R = 46  # px radius of the largest circle
WIDTH, HEIGHT = 1530, 424
ROW_Y = {1956: 98, 2000: 316}


def team_sizes():
    """Athletes per nation per Games, without Art Competitions and equestrian sport."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    years = [y for g, (a, b, _) in GAMES.items() for y in (a, g, b)]
    o = o[(o.season == "Summer") & o.year.isin(years)]
    o = o[~o.sport.isin(["Art Competitions", "Equestrianism"])]
    t = o.groupby(["noc", "year"]).id.nunique().unstack(fill_value=0)
    places = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype={"iso_numeric": str})
    t = t.join(places.set_index("noc")[["name", "continent", "lat", "lon"]])
    return t[t.continent == "Europe"].copy(), years


def km(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2))
    return 6371 * np.arccos(np.sin(a) * np.sin(c) + np.cos(a) * np.cos(c) * np.cos(b - d))


def main():
    ss.enable()
    t, years = team_sizes()
    ed = pd.read_parquet(ROOT / "data" / "editions.parquet")
    facts = {}
    for g, (a, b, _) in GAMES.items():
        t[f"usual{g}"] = (t[a] + t[b]) / 2
        t[f"change{g}"] = 100 * (t[g] / t[f"usual{g}"] - 1)
        k = t[(t[a] > 0) & (t[g] > 0) & (t[b] > 0)]
        facts[str(g)] = {
            "nations": len(k),
            "sent": int(k[g].sum()),
            "usual": round(float(k[f"usual{g}"].sum())),
            "change_pct": round(100 * float(k[g].sum() / k[f"usual{g}"].sum() - 1)),
            "vs_next_games_only_pct": round(100 * float(k[g].sum() / k[b].sum() - 1)),
        }
    n = t[(t[years] > 0).all(axis=1) & (t.usual1956 >= 70)]
    n = n.sort_values("usual1956", ascending=False)
    for g in GAMES:
        host = ed[(ed.year == g) & (ed.season == "Summer")].sort_values("lat").iloc[0]
        facts[str(g)]["mean_km"] = int(
            round(km(n.lat.astype(float), n.lon.astype(float), host.lat, host.lon).mean(), -3)
        )
        facts[str(g)]["shown_smaller_than_usual"] = int((n[g] < n[f"usual{g}"]).sum())
        facts[str(g)]["shown_change_pct"] = round(
            100 * float(n[g].sum() / n[f"usual{g}"].sum() - 1)
        )
    facts["nations_shown"] = len(n)
    facts["soviet_1956"] = int(t.loc["URS", 1956])
    facts["soviet_usual"] = round(float(t.loc["URS", "usual1956"]))
    absent = t[(t[1952] > 0) & (t[1956] == 0) & (t[1960] > 0)]
    facts["europe_absent_1956"] = sorted(absent.name)
    assert set(BOYCOTT_1956) <= set(absent.name)
    other_absent = [x for x in facts["europe_absent_1956"] if x not in BOYCOTT_1956]
    facts["teams"] = {
        r["name"]: {
            str(g): {
                "sent": int(r[g]),
                "usual": float(r[f"usual{g}"]),
                "change_pct": round(float(r[f"change{g}"])),
            }
            for g in GAMES
        }
        for _, r in n.iterrows()
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(facts))

    biggest = max(n[[c for g in GAMES for c in (g, f"usual{g}")]].max())
    area = np.pi * (2 * MAX_R) ** 2 / 4  # Vega's size for a circle is its area in px
    recs = []
    for i, (_, r) in enumerate(n.iterrows()):
        for g in GAMES:
            c = round(float(r[f"change{g}"]))
            recs.append(
                {
                    "x": LEFT + STEP * (i + 0.5),
                    "y": ROW_Y[g],
                    "sent": area * r[g] / biggest,
                    "usual": area * r[f"usual{g}"] / biggest,
                    "label": f"{c:+d}%".replace("-", "\u2212"),
                    "counts": f"{r[g]:,.0f} vs {np.floor(r[f'usual{g}'] + 0.5):,.0f}",
                    "name": r["name"],
                    "row": g,
                }
            )
    d = pd.DataFrame(recs)
    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    sy = alt.Scale(domain=[0, HEIGHT], reverse=True, nice=False)

    def xy(data):
        return alt.Chart(data).encode(
            x=alt.X("x:Q", scale=sx, axis=None), y=alt.Y("y:Q", scale=sy, axis=None)
        )

    def text(items, **mark):
        df = pd.DataFrame(items, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "alphabetic", "lineBreak": "\n", **mark}
        return xy(df).mark_text(**mark).encode(text="t:N")

    def circles(field, **mark):
        return (
            xy(d).mark_point(shape="circle", **mark).encode(size=alt.Size(f"{field}:Q", scale=None))
        )

    names = d[d.row == 1956].assign(y=26)
    below = d.assign(y=d.y + 70)
    layers = [
        circles("usual", filled=True, color=ss.MIST, opacity=1),
        circles("sent", filled=True, color=ss.BLUE, opacity=1),
        circles("usual", filled=False, stroke=ss.INK, strokeWidth=1.4, opacity=1),
        text(
            names[["x", "y", "name"]].to_numpy().tolist(),
            align="center",
            fontSize=13,
            fontWeight="bold",
        ),
        text(
            below[["x", "y", "label"]].to_numpy().tolist(),
            align="center",
            fontSize=16,
            fontWeight="bold",
        ),
        text(
            below.assign(y=below.y + 19)[["x", "y", "counts"]].to_numpy().tolist(),
            align="center",
            fontSize=13,
            color=ss.SLATE,
        ),
        xy(pd.DataFrame({"x": [0], "x2": [WIDTH], "y": [218]}))
        .mark_rule(color=ss.MIST)
        .encode(x2="x2"),
    ]
    for g, (_, _, label) in GAMES.items():
        f, y = facts[str(g)], ROW_Y[g]
        big = "Full size" if f["change_pct"] == 0 else f"{-f['change_pct']}% smaller"
        layers += [
            text([(0, y - 28, label)], fontSize=17, fontWeight="bold"),
            text([(0, y + 4, big)], fontSize=25, fontWeight="bold", color=ss.BLUE),
            text(
                [
                    (
                        0,
                        y + 27,
                        f"All {f['nations']} nations: {f['sent']:,} sent,\n{f['usual']:,} usual",
                    )
                ],
                fontSize=13,
                color=ss.SLATE,
                lineHeight=17,
            ),
        ]
    chart = alt.layer(*layers).properties(width=WIDTH, height=HEIGHT)
    m, s = facts["1956"], facts["2000"]
    assert m["mean_km"] == s["mean_km"] and s["change_pct"] == 0
    chart = ss.finish(
        chart,
        title=f"Europe sent {-m['change_pct']}% smaller teams than usual to Melbourne in 1956, "
        "but full-size teams to Sydney in 2000",
        subtitle=[
            f"Athletes sent by European nations to two Games about {m['mean_km']:,} km away. "
            "Blue disc: the team sent. Black ring: the nation's usual team, the average of the "
            "Games before and after.",
            f"Circle area shows the number of athletes. Shown: the {len(n)} nations at all six "
            "Games whose usual team in the 1950s was at least 70 athletes. "
            "Below each: change, then sent vs usual.",
        ],
        note=[
            "Usual team: average of 1952 and 1960 for Melbourne, 1996 and 2004 for Sydney. "
            "The row totals cover every European nation present at all three Games of that set.",
            f"The Soviet Union, not shown because it had dissolved by 2000, sent "
            f"{facts['soviet_1956']} athletes in 1956 against a usual {facts['soviet_usual']}. "
            f"Left out: the {', '.join(BOYCOTT_1956[:-1])} and {BOYCOTT_1956[-1]}, which boycotted "
            "Melbourne over the Soviet invasion of Hungary, and "
            f"{' and '.join(other_absent)}, which sent nobody.",
            "Equestrian sport is excluded because its 1956 events were held in Stockholm; Art "
            "Competitions are excluded too. Germany was a joint East-West team in 1956 and 1960, "
            "and West Germany only in 1952.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
