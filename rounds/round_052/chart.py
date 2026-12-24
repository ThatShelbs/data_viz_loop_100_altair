"""Decision tree: yes/no questions that sort Rio 2016 athletes by medal rate."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "data"
SAME = {"SCG": "SRB", "YUG": "SRB"}
HOST = {2000: "AUS", 2004: "GRE", 2008: "CHN", 2012: "GBR", 2016: "BRA"}
ASK = ["past", "been", "sport_medal", "country20", "age30", "under20", "woman", "multi", "host"]
MIN_SPLIT, MIN_SIDE, MAX_DEPTH = 2500, 300, 3


def athletes():
    """One row per athlete per Summer Games, 2000-2016, with the answer to every question."""
    o = pd.read_parquet(DATA / "olympics.parquet")
    o = o[(o.season == "Summer") & (o.sport != "Art Competitions") & o.year.between(1948, 2016)]
    o = o.assign(noc=o.noc.replace(SAME), won=o.medal.notna())
    table = pd.read_parquet(DATA / "medal_table.parquet")
    table = table[table.season == "Summer"].assign(noc=lambda d: d.noc.replace(SAME))
    total = table.groupby(["year", "noc"]).total.sum().to_dict()
    w = o[o.won]
    # The same totals counted from the athlete rows, one medal per event, as a check
    recount = w.drop_duplicates(["year", "noc", "event", "medal"]).groupby(["year", "noc"])
    recount = recount.size().to_dict()
    podium = set(zip(w.year, w.noc, w.sport))
    first_medal, first_games = w.groupby("id").year.min(), o.groupby("id").year.min()
    a = o.groupby(["year", "id"]).agg(
        noc=("noc", "first"),
        sport=("sport", "first"),
        sex=("sex", "first"),
        age=("age", "first"),
        events=("event", "nunique"),
        won=("won", "any"),
    )
    a = a.reset_index()
    a["past"] = a.id.map(first_medal).fillna(9999) < a.year
    a["been"] = a.id.map(first_games) < a.year
    a = a[a.year >= 2000].copy()
    a["sport_medal"] = [(y - 4, n, s) in podium for y, n, s in zip(a.year, a.noc, a.sport)]
    a["table_total"] = [total.get((y - 4, n), 0) for y, n in zip(a.year, a.noc)]
    a["row_total"] = [recount.get((y - 4, n), 0) for y, n in zip(a.year, a.noc)]
    a["country20"] = a.table_total >= 20
    a["age30"] = a.age.fillna(25) >= 30
    a["under20"] = a.age.fillna(25) < 20
    a["woman"] = a.sex == "F"
    a["multi"] = a.events > 1
    a["host"] = a.noc == a.year.map(HOST)
    return a


def grow(train, rio, path="", nodes=None):
    """Pick the question that best separates medallists in 2000-2012; read the rates in Rio."""
    nodes = {} if nodes is None else nodes
    node = {
        "path": path,
        "n": len(rio),
        "won": int(rio.won.sum()),
        "rate": 100 * rio.won.mean(),
        "train_n": len(train),
        "train_rate": 100 * train.won.mean(),
        "question": None,
    }
    nodes[path] = node
    if len(path) == MAX_DEPTH or len(train) < MIN_SPLIT:
        return nodes
    base, best = train.won.mean(), (0, None)
    for q in ASK:
        yes, no = train[train[q]], train[~train[q]]
        if min(len(yes), len(no)) < MIN_SIDE:
            continue
        gain = len(yes) * (yes.won.mean() - base) ** 2 + len(no) * (no.won.mean() - base) ** 2
        best = max(best, (gain, q))
    q = node["question"] = best[1]
    grow(train[~train[q]], rio[~rio[q]], path + "N", nodes)
    grow(train[train[q]], rio[rio[q]], path + "Y", nodes)
    return nodes


def main():
    ss.enable()
    a = athletes()
    train, rio = a[a.year < 2016], a[a.year == 2016]
    nodes = grow(train, rio)
    leaves = [v for v in nodes.values() if v["question"] is None]
    fresh = rio[~rio.past]
    low, high = nodes["NNN"], nodes["YN"]
    b = a.assign(country20=a.row_total >= 20)
    check = grow(b[b.year < 2016], b[b.year == 2016])
    flips = a[(a.row_total >= 20) != a.country20]
    flips = flips.groupby(["year", "noc"]).agg(
        table=("table_total", "first"), rows=("row_total", "first"), athletes=("id", "size")
    )
    spain = flips.loc[(2016, "ESP")]
    facts = {
        "nodes": nodes,
        "low_pct": round(low["rate"], 1),
        "high_pct": round(high["rate"], 1),
        "low_share_of_athletes_pct": round(100 * low["n"] / len(rio), 1),
        "low_share_of_medallists_pct": round(100 * low["won"] / rio.won.sum(), 1),
        "max_miss_points": round(max(abs(v["rate"] - v["train_rate"]) for v in leaves), 1),
        "been_no_medal_n": int(fresh.been.sum()),
        "been_no_medal_pct": round(100 * fresh[fresh.been].won.mean(), 1),
        "debut_n": int((~fresh.been).sum()),
        "debut_pct": round(100 * fresh[~fresh.been].won.mean(), 1),
        "past_medallists_never_been": int((~a[a.past].been).sum()),
        "cutoff_flips": flips.reset_index().to_dict("records"),
        "rio_athletes_flipped": int(flips.loc[2016].athletes.sum()),
        "recount_same_questions": {k: v["question"] for k, v in nodes.items()}
        == {k: v["question"] for k, v in check.items()},
        "recount_final_rates": {
            k: round(v["rate"], 1) for k, v in check.items() if v["question"] is None
        },
        "questions_offered": ASK,
        "train_athletes": len(train),
        "rio_age_missing": int(rio.age.isna().sum()),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    # Horizontal position is the medal rate; vertical position only separates the questions
    level = {"": 50, "N": 195, "Y": 195, "NN": 350, "NY": 350, "YN": 350, "YY": 350}
    level |= {"NNN": 500, "NNY": 500, "NYN": 625, "NYY": 625}
    d = pd.DataFrame(nodes.values())
    d["y"] = d.path.map(level)
    d["leaf"] = d.question.isna()
    d["r"] = 46 * np.sqrt(d.n / d.n.max())
    d["size"] = np.pi * d.r**2
    d["pct"] = d.rate.map(lambda v: f"{v:.0f}%")
    at = d.set_index("path")
    sx = alt.Scale(domain=[0, 57], nice=False)
    axis = alt.Axis(
        values=list(range(0, 51, 10)),
        labelExpr="datum.value + '%'",
        labelFontSize=14,
        titleFontSize=14,
        title="Share of the group that won at least one medal in Rio",
    )
    x = alt.X("rate:Q", scale=sx, axis=axis)
    sy = alt.Scale(domain=[0, 740], reverse=True, nice=False)
    y = alt.Y("y:Q", scale=sy, axis=None)

    kids = d[d.path != ""].copy()
    kids["x0"] = [at.rate[p[:-1]] for p in kids.path]
    kids["y0"] = [at.y[p[:-1]] for p in kids.path]
    links = (
        alt.Chart(kids)
        .mark_rule(color=ss.SLATE, strokeWidth=2, opacity=0.5)
        .encode(
            x=alt.X("x0:Q", scale=sx, axis=axis),
            y=alt.Y("y0:Q", scale=sy, axis=None),
            x2="rate",
            y2="y",
        )
    )
    kids = kids.copy()  # the links keep the full-length rows
    kids["rate"], kids["y"] = (
        kids.x0 + 0.56 * (kids.rate - kids.x0),
        kids.y0 + 0.56 * (kids.y - kids.y0),
    )
    kids["t"] = np.where(kids.path.str.endswith("Y"), "Yes", "No")
    chip = alt.Chart(kids).encode(x=x, y=y)
    chips = chip.mark_point(shape="circle", size=900, color=ss.WHITE, opacity=1) + chip.mark_text(
        fontSize=14, fontWeight="bold", color=ss.SLATE, baseline="middle"
    ).encode(text="t:N")

    def dots(rows, color):
        size = alt.Size("size:Q", scale=None)
        return alt.Chart(rows).mark_circle(color=color, opacity=1).encode(x=x, y=y, size=size)

    def text(px, py, lines, **mark):
        mark = {"align": "left", "baseline": "top", "fontSize": 14, "lineHeight": 18, **mark}
        row = pd.DataFrame({"rate": [px], "y": [py], "t": ["\n".join(lines)]})
        base = alt.Chart(row).encode(x=x, y=y, text="t:N")
        halo = {**mark, "color": ss.WHITE, "stroke": ss.WHITE, "strokeWidth": 6}
        return base.mark_text(lineBreak="\n", **halo) + base.mark_text(lineBreak="\n", **mark)

    inside = d[d.r > 26]
    rates = (
        alt.Chart(inside)
        .mark_text(color=ss.WHITE, fontSize=18, fontWeight="bold", baseline="middle")
        .encode(x=x, y=y, text="pct:N")
    )
    notes = []
    ask = {"fontWeight": "bold", "fontSize": 16, "lineHeight": 20}
    quiet = {"color": ss.SLATE}

    def count(p):
        return f"{at.n[p]:,} athletes"

    u = 1200 / 57  # pixels per percentage point
    notes += [
        text(at.rate[""] + 56 / u, 12, ["Won a Summer Olympic medal before?"], **ask),
        text(at.rate[""] + 56 / u, 34, [f"All {count('')} in Rio"], **quiet),
        text(
            at.rate["N"] + 52 / u,
            148,
            ["Did their country win a medal", "in the sport at London 2012?"],
            **ask,
        ),
        text(at.rate["N"] - 52 / u, 187, [count("N")], align="right", **quiet),
        text(at.rate["Y"] + 24 / u, 134, ["Aged 30 or older?"], **ask),
        text(
            at.rate["Y"] + 24 / u,
            156,
            [f"{at.pct['Y']} won a medal in Rio", count("Y")],
            **quiet,
        ),
        text(
            at.rate["NN"] - 44 / u,
            306,
            ["Did the country", "win 20 or more", "medals in all", "in London?"],
            align="right",
            **ask,
        ),
        text(at.rate["NN"] + 42 / u, 334, [count("NN")], **quiet),
        text(
            at.rate["NY"] + 40 / u,
            306,
            ["Did the country win 20 or", "more medals in all in London?"],
            **ask,
        ),
        text(at.rate["NY"] + 40 / u, 349, [count("NY")], **quiet),
    ]
    for v in leaves:
        p = v["path"]
        r, big = at.r[p], at.r[p] > 26
        right = p == "NNY"
        px = v["rate"] + (0.6 if right else 0)
        mark = {"align": "right" if right else "center"}
        top = at.y[p] + r + 6
        if not big:
            notes.append(
                text(px, top, [at.pct[p]], fontSize=22, fontWeight="bold", color=ss.BLUE, **mark)
            )
            top += 27
        lines = [count(p), f"2000-2012: {v['train_rate']:.0f}%"]
        notes.append(text(px, top, lines, **mark, **quiet))
    head = {"fontSize": 17, "fontWeight": "bold"}
    notes += [
        text(32.5, 500, ["The questions had never seen Rio"], **head),
        text(
            32.5,
            525,
            [
                "They were picked for how well they separated medallists from",
                "the rest at the four Games of 2000-2012. In Rio, every final group",
                f"came within {np.ceil(facts['max_miss_points']):.0f} points of its earlier rate.",
            ],
            **quiet,
        ),
        text(32.5, 604, ["Experience alone did not make the tree"], **head),
        text(
            32.5,
            629,
            [
                "“Been to the Games before?” was tried on all athletes, then on",
                "those with no past medal, and was never picked. In Rio, returners",
                f"with no past medal won one {facts['been_no_medal_pct']:.0f}% of the time, newcomers "
                f"{facts['debut_pct']:.0f}%.",
            ],
            **quiet,
        ),
    ]
    chart = alt.layer(
        links, chips, dots(d[~d.leaf], ss.SLATE), dots(d[d.leaf], ss.BLUE), rates, *notes
    ).properties(width=1200, height=740)
    chart = ss.finish(
        chart,
        title=[
            "Up to three yes-or-no questions sorted Rio’s Olympians",
            f"from a {low['rate']:.0f}% medal rate to {high['rate']:.0f}%",
        ],
        subtitle=[
            "Every athlete at the 2016 Summer Games, split by age and past results. "
            "Further right means more of the group won a medal.",
            "Circle area shows the number of athletes; blue circles are the final groups. "
            "“2000-2012” is the rate of the same group at those four Games.",
        ],
        note=[
            "At each step the tree takes the question that best separates medallists in 2000-2012, "
            "stopping after three questions or when a group has fewer than 2,500 athletes in "
            "those years.",
            "Nine questions were offered: past medal, past Games, country medal in the sport last "
            "time, country with 20 or more medals last time, 30 or older, under 20, woman, more "
            "than one event, host nation.",
            "Every member of a medal-winning team counts as a medallist. Past medals and Games are "
            "Summer only, since 1948. Yugoslavia, Serbia and Montenegro, and Serbia count as one "
            "country.",
            "Country totals come from the dataset’s medal table, which can differ from the medals "
            f"recorded at the time: Spain has {spain.table} for London in the table but "
            f"{spain.rows} in the athlete rows.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
