"""Which Summer Olympic sports are won by the same nations? A dendrogram of the sports, 1960-2016."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import hypergeom

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MIN_TEAM, MIN_SPORT, MIN_GAMES = 30, 100, 9
RIDE, LIFT = "Equestrianism", "Weightlifting"
LABEL = {
    RIDE: "Riding (equestrian)",
    "Athletics": "Track and field",
}
# Teams run on, or descended from, a Communist-era state sport system; used for one check only
BLOC = (
    "URS EUN RUS GDR POL HUN ROU BUL TCH CZE SVK YUG SRB SCG CRO SLO UKR BLR KAZ GEO ARM "
    "AZE UZB KGZ LTU LAT EST MDA CUB CHN PRK MGL VIE"
).split()
W, ROW, GAP = 1240, 32, 34
NOTE = 1000  # x pixel of the two notes
X1, XPER = 520, 420  # x pixel of correlation 1, and pixels per 1.0 of correlation


def minus(v):
    return f"{v:.2f}".replace("-", "\u2212")


def table_gap(m):
    """Medals in medal_table minus medals counted here, by Games."""
    mt = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    mt = mt[(mt.season == "Summer") & mt.year.between(1960, 2016)].groupby("year").total.sum()
    return (mt - m.groupby("year").size()).astype(int)


def medals():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[
        (o.season == "Summer") & o.year.between(1960, 2016) & o.medal.notna()
    ]  # later Games lack many team medals
    assert o.noc.notna().all()
    return o.drop_duplicates(["games", "event", "medal", "noc"])


def profile(m, sports, floor=MIN_TEAM, drop=()):
    m = m[m.sport.isin(sports) & ~m.noc.isin(drop)]
    t = m.pivot_table(index="noc", columns="sport", values="games", aggfunc="size", fill_value=0)
    t = t[t.sum(axis=1) >= floor]
    expected = np.outer(t.sum(axis=1), t.sum(axis=0)) / t.to_numpy().sum()
    surplus = (t - expected) / np.sqrt(expected)
    return t, t > expected, surplus, surplus.corr(method="spearman")


def cluster(corr, method="average"):
    z = linkage(squareform((1 - corr).to_numpy(), checks=False), method)
    f = fcluster(z, 2, "maxclust")
    first = f == f[list(corr.columns).index(RIDE)]
    return z, set(corr.columns[first])


def main():
    ss.enable()
    m = medals()
    by = m.groupby("sport").agg(k=("noc", "size"), g=("games", "nunique"))
    sports = by[(by.k >= MIN_SPORT) & (by.g >= MIN_GAMES)].index
    t, over, surplus, corr = profile(m, sports)
    z, riding_family = cluster(corr)
    gap = table_gap(m)
    fair = {c: float(t.loc[c].sum() * t[RIDE].sum() / t.to_numpy().sum()) for c in ("BRA", "USA")}
    names = pd.read_csv(ROOT / "data" / "reference" / "noc.csv").set_index("noc").name.to_dict()

    # Walk the tree: at every join, the branch closer to riding than to lifting goes on top
    cols, n = list(corr.columns), len(corr)
    lean = (corr[RIDE] - corr[LIFT]).to_numpy()
    kids = {n + i: (int(a), int(b)) for i, (a, b, *_) in enumerate(z)}

    def leaves(k):
        if k < n:
            return [k]
        return sum(sorted(map(leaves, kids[k]), key=lambda v: -lean[v].mean()), [])

    order = [cols[i] for i in leaves(2 * n - 2)]
    y = {s: i * ROW + (0 if s in riding_family else GAP) + 40 for i, s in enumerate(order)}
    r2x = lambda r: X1 - (1 - r) * XPER  # noqa: E731
    pos = {i: (X1, y[s]) for i, s in enumerate(cols)}
    seg = []
    for k, (a, b) in kids.items():
        x = r2x(1 - z[k - n, 2])
        pos[k] = (x, (pos[a][1] + pos[b][1]) / 2)
        inside = {cols[i] in riding_family for i in leaves(k)}
        fam = "root" if len(inside) == 2 else ("ride" if inside == {True} else "lift")
        seg += [(pos[c][0], pos[c][1], x, pos[c][1], fam) for c in (a, b)]
        seg.append((x, pos[a][1], x, pos[b][1], fam))
    seg = pd.DataFrame(seg, columns=["x", "y", "x2", "y2", "fam"])

    riders, lifters = over[RIDE], over[LIFT]
    both_none = [
        [a, b]
        for i, a in enumerate(cols)
        for b in cols[i + 1 :]
        if over[a].sum() >= 10 and over[b].sum() >= 10 and not (over[a] & over[b]).any()
    ]

    def r(c, a=RIDE, b=LIFT):
        return round(float(c.loc[a, b]), 2)

    early, late = (profile(m[c], sports, 20)[3] for c in (m.year <= 1988, m.year >= 1992))
    nobloc = profile(m, sports, MIN_TEAM, BLOC)
    f = {
        "sports": n,
        "teams": len(t),
        "medals": int(t.to_numpy().sum()),
        "riding_over": [names[c] for c in t.index[riders]],
        "riding_over_n": int(riders.sum()),
        "riding_over_and_lifting_over": int((riders & lifters).sum()),
        "lifting_over": [names[c] for c in t.index[lifters]],
        "lifting_over_n": int(lifters.sum()),
        "chance_of_no_overlap": float(
            hypergeom.pmf(0, len(t), int(riders.sum()), int(lifters.sum()))
        ),
        "pairs_with_no_shared_overperformer": both_none,
        "riding_teams_medals": {s: int(t.loc[riders, s].sum()) for s in (RIDE, LIFT)},
        "lifting_teams_medals": {s: int(t.loc[lifters, s].sum()) for s in (RIDE, LIFT)},
        "all_teams_medals": {s: int(t[s].sum()) for s in (RIDE, LIFT)},
        "corr_riding_lifting": r(corr),
        "corr_riding_sailing": r(corr, RIDE, "Sailing"),
        "corr_riding_cycling": r(corr, RIDE, "Cycling"),
        "corr_lifting_wrestling": r(corr, LIFT, "Wrestling"),
        "family_join": round(1 - float(z[-1, 2]), 2),
        "riding_family": [s for s in order if s in riding_family],
        "lifting_family": [s for s in order if s not in riding_family],
        "same_families_complete_linkage": cluster(corr, "complete")[1] == riding_family,
        "corr_riding_lifting_1960_1988": r(early),
        "corr_riding_lifting_1992_2016": r(late),
        "corr_riding_lifting_without_bloc": r(nobloc[3]),
        "corr_lifting_wrestling_without_bloc": r(nobloc[3], LIFT, "Wrestling"),
        "teams_without_bloc": len(nobloc[0]),
        "overlap_without_bloc": [
            names[c] for c in nobloc[0].index[nobloc[1][RIDE] & nobloc[1][LIFT]]
        ],
        "largest_gap_to_medal_table_in_any_games": int(gap.abs().max()),
        "riding_won_and_expected": {
            names[c]: [int(t.loc[c, RIDE]), round(v, 1)] for c, v in fair.items()
        },
        "join_correlations": [round(1 - float(v), 2) for v in z[:, 2]],
        "strongest_teams": {
            s: [names[c] for c in surplus[s].sort_values(ascending=False).index[:3]] for s in order
        },
        "ratio_to_share": {
            names[c]: {
                s: round(float(t.loc[c, s] / t.loc[c].sum() / (t[s].sum() / t.to_numpy().sum())), 2)
                for s in (RIDE, LIFT)
            }
            for c in t.index
        },
    }
    (HERE / "facts.json").write_text(
        json.dumps(f, indent=2, ensure_ascii=False, default=int), encoding="utf-8"
    )
    print({k: v for k, v in f.items() if k not in ("strongest_teams", "ratio_to_share")})

    height = max(y.values()) + 24
    ex = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, W], nice=False))
    ey = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[height + 68, 0], nice=False))

    def rules(df, **mark):
        return alt.Chart(df).mark_rule(**mark).encode(x=ex, y=ey, x2="x2", y2="y2")

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=ex, y=ey, text="t:N")

    ticks = [1, 0.5, 0]
    grid = pd.DataFrame(
        [(r2x(v), 20, r2x(v), height) for v in ticks], columns=["x", "y", "x2", "y2"]
    )
    layers = [rules(grid, color=ss.MIST, strokeWidth=1)]
    color = {"root": ss.SLATE, "ride": ss.BLUE, "lift": ss.INK}
    for fam, c in color.items():
        layers.append(rules(seg[seg.fam == fam], color=c, strokeWidth=2.5, strokeCap="square"))
    key = {RIDE: ss.BLUE, LIFT: ss.INK}
    band = pd.DataFrame(
        [(X1 + 6, y[s] - 15, W, y[s] + 15) for s in key], columns=["x", "y", "x2", "y2"]
    )
    layers.insert(0, alt.Chart(band).mark_rect(color=ss.MIST).encode(x=ex, y=ey, x2="x2", y2="y2"))
    lab = [(X1 + 16, y[s], LABEL.get(s, s)) for s in order]
    top = [(X1 + 186, y[s], ", ".join(f["strongest_teams"][s])) for s in order]
    is_key = [s in key for s in order]
    layers += [
        text([v for v, k in zip(lab, is_key) if not k], fontSize=15),
        text([v for v, k in zip(top, is_key) if not k], fontSize=13, color=ss.SLATE),
        text([v for v, k in zip(top, is_key) if k], fontSize=13, fontWeight="bold"),
    ]
    for s, c in key.items():
        layers.append(
            text([(X1 + 16, y[s], LABEL.get(s, s))], fontSize=15, fontWeight="bold", color=c)
        )
    layers.append(text([(X1 + 186, 8, "Leading specialists")], fontSize=13, fontWeight="bold"))
    layers.append(
        text(
            [(X1 + 318, 8, "three teams furthest above expected medals, adjusted for size")],
            fontSize=12,
            color=ss.SLATE,
        )
    )
    layers.append(
        text(
            [(r2x(v), height + 14, s) for v, s in zip(ticks, ("1", "0.5", "0"))],
            align="center",
            fontSize=12,
            color=ss.SLATE,
        )
    )
    layers += [
        text([(X1, height + 34, "Same teams excel")], align="right", fontSize=12, color=ss.SLATE),
        text([(r2x(0), height + 34, "No link")], align="center", fontSize=12, color=ss.SLATE),
        text(
            [(r2x(0.5), height + 58, "Average correlation between sports, across teams")],
            align="center",
            fontSize=13,
            fontWeight="bold",
        ),
    ]
    ride, lift, every = (
        f[k] for k in ("riding_teams_medals", "lifting_teams_medals", "all_teams_medals")
    )
    y1, y2 = y[RIDE] + 42, y[LIFT] - 116
    body = {"fontSize": 13, "color": ss.SLATE, "lineHeight": 18, "baseline": "top"}
    layers += [
        text(
            [(NOTE, y1, "Good at riding, not at lifting")],
            fontSize=15,
            fontWeight="bold",
            color=ss.BLUE,
        ),
        text([(NOTE, y2, "Good at lifting, not at riding")], fontSize=15, fontWeight="bold"),
        text(
            [
                (
                    NOTE,
                    y1 + 16,
                    f"The {f['riding_over_n']} teams that overperform at\nriding won {ride[RIDE]} of the {every[RIDE]} riding\n"
                    f"medals, but only {ride[LIFT]} of the {every[LIFT]}\nin weightlifting",
                ),
                (
                    NOTE,
                    y2 + 16,
                    f"The {f['lifting_over_n']} teams that overperform at\nlifting won {lift[LIFT]} of the {every[LIFT]} lifting\n"
                    f"medals, but only {lift[RIDE]} of the {every[RIDE]}\nin riding",
                ),
            ],
            **body,
        ),
    ]
    won, exp = f["riding_won_and_expected"]["Brazil"]
    *first, last = f["overlap_without_bloc"]
    both = f"{', '.join(first)} and {last}"
    chart = alt.layer(*layers).properties(width=W, height=height + 68)
    chart = ss.finish(
        chart,
        title=[
            f"Olympic sports form two families: all {f['riding_over_n']} teams that",
            "overperform at riding underperform at weightlifting",
        ],
        subtitle=[
            f"{n} Summer sports, 1960-2016, joined by who wins them. The further right two branches "
            "meet, the more the same teams excel at both.",
            "Overperform: a sport supplies a bigger share of a team's medals than of all medals.",
        ],
        note=[
            "Stops at 2016: the athlete data for 2020 and 2024 has no relay, pair, crew or doubles medals, nor team medals in sports such as riding. "
            f"Sports with at least {MIN_SPORT} medals and {MIN_GAMES} Games.",
            f"The {f['teams']} teams with at least {MIN_TEAM} medals in these sports; every count and share covers only their "
            f"{f['medals']:,} medals. Brazil only just overperforms at riding ({won} medals, {exp} expected).",
            "Teams are as recorded, so West Germany, East Germany and Germany are separate, as are the "
            "Soviet Union and Russia. A team medal counts once, as do two medals of one colour in one event.",
            "Expected medals follow from team and sport size. Leading specialists rank by medals above expected, "
            "divided by the square root of expected; correlations are Spearman, on the same measure.",
            "Cold War sport systems are part of the story: without teams from Communist or formerly Communist states, the riding-lifting",
            f"correlation weakens from {minus(f['corr_riding_lifting'])} to "
            f"{minus(f['corr_riding_lifting_without_bloc'])}, and {both} overperform at both.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
