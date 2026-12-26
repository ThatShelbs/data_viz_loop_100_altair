"""Which sport delivered each late-arriving nation's first Olympic medal: a column of names per sport."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
START = 1948
# Codes that are not newcomers: successor or merged teams whose athletes had won under an earlier
# flag, neutral and refugee teams, and a second code for Lebanon.
NOT_NEW = (
    "URS EUN RUS ROC AIN FRG GDR IOA EOR ROT SCG SRB MNE CRO SLO BIH MKD KOS CZE SVK "
    "UKR BLR KAZ UZB GEO ARM AZE KGZ TJK TKM MDA LTU LAT EST UAR WIF LBN"
).split()
SHORT = {
    "Dominican Republic": "Dominican Rep.",
    "United Arab Emirates": "UAE",
    "Netherlands Antilles": "Neth. Antilles",
    "US Virgin Islands": "US Virgin Is.",
    "Trinidad and Tobago": "Trinidad & Tob.",
}
SEVERAL, SINGLES = "Several at once", "One nation each"
GAP, ROW = 6, 24
WIDTHS = {SINGLES: 190, SEVERAL: 160}  # every other column is 124 px
HEROES = ["Athletics", "Boxing"]
PLAIN = {"Athletics": "Track and field", "Hockey": "Field hockey"}


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[d.sport != "Art Competitions"]
    # Colombia's only 1900 entry is one man in a French club's tug-of-war team. The medal table
    # dates Colombia's first medal to 1972, so that row does not start its history.
    d = d[~((d.noc == "COL") & (d.year == 1900))]
    # One medal per event, nation and colour, so a team counts once.
    medals = d[d.medal.notna()].drop_duplicates(["games", "event", "noc", "medal"])
    first = medals.groupby("noc").year.min().rename("first_year")
    m = medals.merge(first, on="noc")
    m = m[(m.year == m.first_year) & (m.first_year >= START) & ~m.noc.isin(NOT_NEW)]
    names = pd.read_csv("data/reference/noc.csv", dtype=str).set_index("noc").name
    n = m.groupby("noc").agg(
        year=("first_year", "first"), sports=("sport", lambda s: sorted(set(s)))
    )
    n["name"] = names.reindex(n.index).replace(SHORT)

    # Check against the medal table: same first years, and list any newcomer with no athlete medal.
    table = pd.read_parquet("data/medal_table.parquet")
    table = table.assign(noc=table.noc.replace("LBN", "LIB")).groupby("noc").year.min()
    late = table[(table >= START) & ~table.index.isin(NOT_NEW)]
    assert (late.reindex(n.index) == n.year).all()
    gaps = {names[c]: int(y) for c, y in late.items() if c not in n.index}
    assert list(gaps) == ["Samoa"]
    return n.reset_index(), medals[medals.year >= START], d, gaps


def main() -> None:
    ss.enable()
    n, medals, entries, gaps = load()
    n["sport"] = [s[0] if len(s) == 1 else SEVERAL for s in n.sports]
    count = n.sport.value_counts()
    lone = [s for s in count.index if count[s] == 1]
    n["column"] = n.sport.where(~n.sport.isin(lone), SINGLES)
    count = n.column.value_counts()
    share = medals.sport.value_counts(normalize=True)
    tail = [SINGLES, SEVERAL]
    order = sorted(set(count.index) - set(tail), key=lambda s: (-count[s], -share[s])) + tail

    def detail(r) -> str:
        if r.column == SINGLES:
            return f"{r['name']}, {r.sport.lower()}"
        if r.column == SEVERAL:
            return f"{r['name']}, {len(r.sports)} sports"
        return r["name"]

    n["label"] = n.apply(detail, axis=1)
    n["year_text"] = n.year.astype(str)
    n = n.sort_values(["column", "year", "name"]).reset_index(drop=True)
    n["slot"] = n.groupby("column").cumcount()

    left, cols = 0, []
    for c in order:
        w = WIDTHS.get(c, 124)
        cols.append(dict(column=c, x0=left, x1=left + w, mid=left + w / 2, n=int(count[c])))
        left += w + GAP
    cols = pd.DataFrame(cols)
    width = left - GAP
    cols["head"] = cols.column.replace(PLAIN)
    group_share = {
        SINGLES: share[lone].sum(),
        **{c: share[c] for c in order if c not in tail},
    }
    cols["pct"] = [f"{group_share[c]:.0%} of all medals" if c in group_share else "" for c in order]
    n = n.merge(cols[["column", "x0", "x1"]], on="column")
    n["y0"], n["y1"] = n.slot * ROW + 1, (n.slot + 1) * ROW - 1
    n["ym"] = (n.y0 + n.y1) / 2
    n["tx"], n["yx"] = n.x0 + 7, n.x1 - 7
    n["kind"] = [c if c in [*HEROES, "Swimming"] else "Other" for c in n.column]
    # A nation whose first Games brought medals in both blue sports, and no other, counts with them.
    both = n[(n.column == SEVERAL) & n.sports.map(lambda s: set(s) <= set(HEROES))]
    n.loc[both.index, "kind"] = HEROES[0]
    fills = {"Athletics": ss.BLUE, "Boxing": ss.BLUE, "Swimming": ss.PINE, "Other": ss.MIST}
    cols.loc[cols.column == SINGLES, "pct"] += ", combined"
    cols.loc[cols.column == SEVERAL, "pct"] = "in the same Games"
    cols["top"] = cols.n * ROW
    cols["ink"] = [
        ss.BLUE if c in HEROES else ss.PINE if c == "Swimming" else ss.INK for c in order
    ]

    height = int(count.max() * ROW + 46)
    sx = alt.Scale(domain=[0, width], nice=False)
    sy = alt.Scale(domain=[-58, height - 58], nice=False)

    def X(f):
        return alt.X(f"{f}:Q", scale=sx, axis=None)

    def Y(f):
        return alt.Y(f"{f}:Q", scale=sy, axis=None)

    def text(data, x, y, field, color, **mark):
        return alt.Chart(data).mark_text(color=color, **mark).encode(x=X(x), y=Y(y), text=field)

    layers = [
        alt.Chart(n)
        .mark_rect(cornerRadius=2)
        .encode(
            x=X("x0"),
            x2="x1",
            y=Y("y0"),
            y2="y1",
            color=alt.Color("kind:N", scale=ss.fixed(fills), legend=None),
        )
    ]
    for dark in (True, False):
        part = n[(n.kind != "Other") == dark]
        c = ss.WHITE if dark else ss.INK
        layers += [
            text(part, "tx", "ym", "label", c, align="left", fontSize=11.5, fontWeight=600),
            text(part, "yx", "ym", "year_text", c, align="right", fontSize=11, opacity=0.85),
        ]
    cols["foot1"], cols["foot2"] = -20, -40
    for c, part in cols.groupby("ink"):
        layers += [
            text(part, "x0", "top", "n", c, align="left", fontSize=26, fontWeight="bold", dy=-15),
            text(part, "x0", "foot1", "head", c, align="left", fontSize=14, fontWeight="bold"),
        ]
    layers.append(text(cols, "x0", "foot2", "pct", ss.SLATE, align="left", fontSize=12))
    base = pd.DataFrame({"x0": [0], "x1": [width], "y": [-2]})
    layers.append(alt.Chart(base).mark_rule(color=ss.INK).encode(x=X("x0"), x2="x1", y=Y("y")))

    # Where the newcomers' athletes competed, up to and including the first medal.
    e = entries[entries.noc.isin(n.noc)].merge(n[["noc", "year"]], on="noc", suffixes=("", "_1"))
    e = e[e.year <= e.year_1].drop_duplicates(["id", "games", "sport"])
    effort = e.sport.value_counts(normalize=True)

    many = n[n.column == SEVERAL].set_index("name").sports
    china = many["China"]
    pairs = "; ".join(
        f"{k}, {' and '.join(PLAIN.get(s, s) for s in v).lower()}"
        for k, v in many.items()
        if k != "China"
    )
    alone = int(count[HEROES].sum())
    total, hero = len(n), alone + len(both)
    assert list(both.name) == ["Tunisia"]
    hero_share = share[HEROES].sum()
    swim = cols[cols.column == "Swimming"].iloc[0]
    notes = pd.DataFrame(
        [
            (22.2, f"{hero} of {total} first medals ({hero / total:.0%}) came from these two sports,", ss.BLUE, "bold"),
            (21.2, f"which award {hero_share:.0%} of all medals.", ss.BLUE, "bold"),
            (20.2, f"That is {count['Athletics']} + {count['Boxing']}, plus Tunisia, which won in both at once.", ss.BLUE, "bold"),
            (12.2, f"Swimming drew {effort['Swimming']:.0%} of these nations' athletes and boxing {effort['Boxing']:.0%},", ss.PINE, "bold"),
            (11.2, f"yet swimming alone opened the door for {swim.n}, boxing alone for {count['Boxing']}.", ss.PINE, "bold"),
        ],
        columns=["row", "t", "c", "w"],
    )  # fmt: skip
    notes["x"] = [cols.x0[2]] * 3 + [cols.x0[5]] * 2
    notes["y"] = notes.row * ROW
    for c, part in notes.groupby("c"):
        layers.append(text(part, "x", "y", "t", c, align="left", fontSize=18, fontWeight="bold"))
    drop = pd.DataFrame({"x": [swim.x0 + 7], "y": [10.4 * ROW], "y2": [swim.top + 40]})
    layers.append(
        alt.Chart(drop)
        .mark_rule(color=ss.PINE, strokeWidth=1.5)
        .encode(x=X("x"), y=Y("y"), y2="y2")
    )

    chart = ss.finish(
        alt.layer(*layers).properties(width=width, height=height),
        title=f"Track and field or boxing gave {hero} of {total} newcomers their first Olympic medal; swimming gave {swim.n}",
        subtitle=[
            f"Each tile is a nation that won its first medal in {START} or later, stacked above the sport that delivered it, with the year. Earliest at the bottom.",
            f"Below each sport: its share of all medals awarded at Summer and Winter Games, {START}-2026.",
        ],
        note=[
            "Newcomers exclude successor and merged teams (former Soviet, Yugoslav, Czechoslovak and German teams, United Arab Republic, West Indies Federation), and neutral and refugee teams.",
            f"Several at once: medals in more than one sport at the nation's first medal-winning Games ({pairs}; China, {len(china)} sports).",
            "Colombia's first medal is dated 1972: a 1900 tug-of-war silver credited to it went to a Colombian in a French club team. "
            f"Samoa (first medal in {gaps['Samoa']}) is not shown: the athlete data does not record the medal, so its sport is unknown here.",
            "Shares of athletes count each newcomer's entrants up to and including the Games of its first medal, once per sport and Games. "
            "A team medal counts once. Art competitions are left out.",
        ],
    )
    ss.save(chart, HERE)

    facts = {
        "newcomers": total,
        "athletics_or_boxing": hero,
        "athletics_alone_or_boxing_alone": alone,
        "athletics_and_boxing_at_once": list(both.name),
        "athletics_or_boxing_share_of_newcomers": round(hero / total, 4),
        "athletics_boxing_share_of_all_medals": round(hero_share, 4),
        "first_medal_counts": {c: int(count[c]) for c in order},
        "share_of_all_medals": {k: round(v, 4) for k, v in share.items()},
        "share_of_all_medals_one_nation_each": round(group_share[SINGLES], 4),
        "share_of_newcomer_athletes_up_to_first_medal": {k: round(v, 4) for k, v in effort.items()},
        "newcomer_athlete_entries": len(e),
        "newcomer_athletes_athletics_boxing": round(effort[HEROES].sum(), 4),
        "all_medals": len(medals),
        "several_at_once": {r["name"]: list(r.sports) for _, r in n[n.column == SEVERAL].iterrows()},
        "nations": {r["name"]: [int(r.year), r.sport] for _, r in n.iterrows()},
        "newcomers_not_shown": gaps,
        "newcomers_including_not_shown": total + len(gaps),
        "no_first_medal_top_sports": [s for s in share.index[:20] if s not in {q for l in n.sports for q in l}],
    }  # fmt: skip
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
