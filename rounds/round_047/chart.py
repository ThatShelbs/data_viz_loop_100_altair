"""Pictogram queues: how many Olympic pairs you meet before two partners share a surname."""

import json
import re
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
WIDTH, X0, STEP, PER_LINE = 1370, 178, 14.6, 75
MIN_SHARED = 7
LABELS = {
    "Synchronized Swimming": "Artistic swimming",
    "Volleyball": "Beach volleyball",
    "Figure Skating": "Figure skating",
    "Table Tennis": "Table tennis",
}


def person(cx):
    """Head and round-shouldered body, drawn in the -1 to 1 box Vega uses for shapes."""
    head = f"M{cx},-0.98a0.22,0.22 0 1,1 0,0.44a0.22,0.22 0 1,1 0,-0.44Z"
    body = f"M{cx - 0.36:.2f},-0.08a0.36,0.36 0 0,1 0.72,0V0.95H{cx - 0.36:.2f}Z"
    return head + body


# The dataset drops accented letters; restore them in the names that are printed
SPELLING = {"Tnu": "Tõnu", "Tniste": "Tõniste", "Lszl": "László"}
PAIR = person(-0.42) + person(0.42)


def surname(name):
    name = re.sub(r'\(.*?\)|".*?"', "", name).replace(",", " ")
    words = [w for w in name.split() if w.lower().strip(".") not in ("jr", "sr", "ii", "iii", "iv")]
    return words[-1].lower().strip("-") if words else ""


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[o.year.between(1948, 2016) & (o.sport != "Art Competitions")].drop_duplicates()
    names = o.drop_duplicates("id").set_index("id").name
    o["surname"] = o.id.map(names.map(surname))
    # Chance that two random members of one national team at one Games share a surname
    pool = o[["games", "noc", "surname", "id"]].drop_duplicates()
    c = pool.groupby(["games", "noc", "surname"]).size().rename("c").reset_index()
    c["same"] = c.c * (c.c - 1)
    team = c.groupby(["games", "noc"]).agg(size=("c", "sum"), same=("same", "sum"))
    team["chance"] = team.same / (team["size"] * (team["size"] - 1))
    # Events for two: several gold medallists, and a typical entry of exactly two people
    golds = o[o.medal == "Gold"].groupby(["games", "event"]).id.nunique()
    keys = pd.MultiIndex.from_frame(o[["games", "event"]])
    e = o[keys.isin(golds[golds > 1].index)]
    e = e.groupby(["games", "year", "sport", "event", "noc", "team"]).agg(
        n=("id", "nunique"),
        surnames=("surname", "nunique"),
        a=("id", "min"),
        b=("id", "max"),
        medal=("medal", "count"),
    )
    e = e.reset_index()
    e["typical"] = e.groupby(["games", "event"]).n.transform("median")
    p = e[(e.typical == 2) & (e.n == 2)].copy()
    p["shared"] = p.surnames == 1
    p["medal"] = p.medal > 0
    p = p.merge(team[["chance"]].reset_index(), on=["games", "noc"])
    noc = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype=str).set_index("noc")
    p["asia"] = p.noc.map(noc.continent).eq("Asia")
    return p, names, noc.name


def first(name):
    return SPELLING.get(name.split()[0], name.split()[0])


def main():
    ss.enable()
    everyone, names, nations = load()
    p = everyone[~everyone.asia].copy()
    p["field"] = p.groupby(["games", "event"]).medal.transform("mean")
    by = p.groupby("sport").agg(pairs=("shared", "size"), shared=("shared", "sum")).reset_index()
    by["one_in"] = by.pairs / by.shared
    shown = by[by.shared >= MIN_SHARED].sort_values("one_in")
    left_out = by[by.shared < MIN_SHARED].sort_values("one_in")
    n, k = len(p), int(p.shared.sum())
    one_in, chance_in = n / k, 1 / p.chance.mean()
    times = chance_in / one_in
    fam = p[p.shared]
    couples = len(fam[["a", "b"]].drop_duplicates())

    won = fam[fam.medal].sort_values("year").groupby(["sport", "a", "b"])
    # A pair can win for more than one nation, so keep them all in order of first medal
    won = won.agg(medals=("medal", "size"), last=("year", "max"), nocs=("noc", "unique"))
    won = won.reset_index().sort_values(["medals", "last"], ascending=False)
    top = won[won.medals >= 2].drop_duplicates("sport").set_index("sport")

    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    glyphs, texts = [], []

    def say(x, y, s, color=ss.INK, size=14, weight="normal", align="left"):
        texts.append((x, y, s, color, size, weight, align))

    def queue(y, count, last, pitch=21):
        for i in range(count):
            glyphs.append(
                {
                    "x": X0 + (i % PER_LINE) * STEP + 7,
                    "y": y + i // PER_LINE * pitch,
                    "kind": last if i == count - 1 else "other",
                }
            )
        return X0 + ((count - 1) % PER_LINE + 1) * STEP + 8

    examples = {}
    end = queue(20, round(one_in), "key")
    say(0, 20, "All sports", size=16, weight="bold")
    say(end, 20, f"1 in {one_in:.0f}", ss.BLUE, 20, "bold")
    say(end + 74, 20, f"{k} of {n:,} pairs", ss.SLATE)
    y = 78
    for r in shown.itertuples():
        say(0, y, LABELS.get(r.sport, r.sport), size=15)
        end = queue(y, round(r.one_in), "key")
        say(end, y, f"1 in {r.one_in:.0f}", ss.BLUE, 16, "bold")
        if r.sport in top.index:
            t = top.loc[r.sport]
            a, b = names[t.a], names[t.b]
            sn = re.sub(r"\(.*?\)", "", a).split()[-1]
            sn = SPELLING.get(sn, sn)
            won_for = " and ".join(nations[c] for c in t.nocs)
            examples[r.sport] = f"{first(a)} and {first(b)} {sn}, {won_for}: {t.medals} medals"
            say(end + (62 if r.one_in >= 9.5 else 53), y, examples[r.sport], ss.SLATE, 13)
        y += 35
    rule_y = y - 4
    y += 26
    say(0, y, "By chance", size=16, weight="bold")
    say(0, y + 22, "Two random members", ss.SLATE, 13)
    say(0, y + 39, "of the same team", ss.SLATE, 13)
    end = queue(y, round(chance_in), "chance")
    lines = (round(chance_in) - 1) // PER_LINE
    say(end, y + lines * 21, f"1 in {chance_in:.0f}", ss.INK, 20, "bold")
    height = y + lines * 21 + 16

    medal_pct, field_pct = 100 * fam.medal.mean(), 100 * fam.field.mean()
    ax = 985
    say(ax, 84, "How to read a row", weight="bold", size=16)
    for i, s in enumerate(
        [
            "Each figure is a pair of Olympic partners.",
            "Walk along the row: on average, the blue pair",
            "is the first whose partners share a surname.",
            "A shorter row means it happens more often.",
        ]
    ):
        say(ax, 107 + i * 19, s, ss.SLATE)
    say(ax, 212, "Same-surname pairs win no more medals", weight="bold", size=16)
    for i, s in enumerate(
        [
            f"{medal_pct:.0f}% of same-surname pairs won a medal.",
            f"The average for all pairs in their events: {field_pct:.0f}%.",
        ]
    ):
        say(ax, 235 + i * 19, s, ss.SLATE)

    def px(frame, **mark):
        return frame.encode(
            x=alt.X("x:Q", scale=sx, axis=None),
            y=alt.Y("y:Q", scale=alt.Scale(domain=[height, 0], nice=False), axis=None),
        )

    g = pd.DataFrame(glyphs)
    layers = [
        alt.Chart(pd.DataFrame({"x": [0], "x2": [WIDTH], "y": [rule_y]}))
        .mark_rule(color=ss.MIST, strokeWidth=1.5)
        .encode(
            x=alt.X("x:Q", scale=sx, axis=None),
            x2="x2:Q",
            y=alt.Y("y:Q", scale=alt.Scale(domain=[height, 0], nice=False), axis=None),
        )
    ]
    for kind, color, opacity, size in [
        ("other", ss.SLATE, 0.32, 175),
        ("chance", ss.INK, 1, 215),
        ("key", ss.BLUE, 1, 215),
    ]:
        mark = alt.Chart(g[g.kind == kind]).mark_point(
            shape=PAIR, filled=True, color=color, opacity=opacity, size=size, strokeWidth=0
        )
        layers.append(px(mark))
    t = pd.DataFrame(texts, columns=["x", "y", "s", "color", "size", "weight", "align"])
    for (color, size, weight, align), d in t.groupby(["color", "size", "weight", "align"]):
        mark = alt.Chart(d[["x", "y", "s"]]).mark_text(
            color=color, fontSize=size, fontWeight=weight, align=align, baseline="middle"
        )
        layers.append(px(mark).encode(text="s:N"))

    asia = everyone[everyone.asia]
    omitted = ", ".join(
        f"{r.sport.lower()} ({r.shared} of {r.pairs})" for r in left_out.itertuples()
    )
    chart = ss.finish(
        alt.layer(*layers).properties(width=WIDTH, height=height),
        title=f"1 in {one_in:.0f} Olympic pairs share a surname, {times:.0f} times more often than chance",
        subtitle=[
            "Two-person teams in every Summer and Winter event for pairs, 1948-2016, such as doubles tennis, "
            "two-man bobsleigh and double sculls. Asian teams are left out.",
            "Named: the same-surname pair with the most Olympic medals won together in that sport (at least two; the most recent if tied).",
        ],
        note=[
            "A shared surname suggests siblings, spouses or cousins but does not prove it. Relatives with "
            "different surnames are missed, including Russian couples whose names end differently.",
            f"A pair counts once per event at each Games; the {k} entries are {couples} different pairs. "
            "Chance: two random members of the same national team at the same Games, averaged over all pairs.",
            f"Asian teams are left out of every figure because name order varies ({int(asia.shared.sum())} of {len(asia)} "
            f"pairs match). Counted in All sports but too few to show: {omitted}.",
            "Stops at 2016 because many later pairs have no team recorded. The data drops accented letters; they are restored in the names shown.",
        ],
    )
    ss.save(chart, HERE)
    w = everyone
    facts = {
        "pairs": n,
        "shared": k,
        "shared_pct": round(100 * k / n, 1),
        "one_in": round(one_in, 1),
        "chance_pct": round(100 / chance_in, 2),
        "chance_one_in": round(chance_in),
        "times_chance": round(times, 1),
        "different_pairs": couples,
        "shared_medal_pct": round(medal_pct, 1),
        "shared_medals": int(fam.medal.sum()),
        "same_events_medal_pct": round(field_pct, 1),
        "asia_pairs": len(asia),
        "asia_shared": int(asia.shared.sum()),
        "with_asia_one_in": round(len(w) / w.shared.sum(), 1),
        "with_asia_chance_one_in": round(1 / w.chance.mean()),
        "one_in_1948_1980": round(1 / p[p.year <= 1980].shared.mean(), 1),
        "one_in_1984_2016": round(1 / p[p.year > 1980].shared.mean(), 1),
        "sports": {
            r.sport: {"pairs": r.pairs, "shared": r.shared, "one_in": round(r.one_in, 1)}
            for r in pd.concat([shown, left_out]).itertuples()
        },
        "examples": examples,
    }
    text = json.dumps(facts, indent=2, ensure_ascii=False, default=int)
    (HERE / "facts.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
