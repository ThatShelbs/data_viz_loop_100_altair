"""Every individual swimming and diving podium since 1948, and which were swept by one nation."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
KEYS = ["year", "sex", "row"]
STEPS = {"Silver": (0, 0.70), "Gold": (1, 1.0), "Bronze": (2, 0.45)}  # slot, height

# Label, then the words that identify the event in both naming schemes (before and after 2018)
ROWS = [
    ("50 m freestyle", "Swimming 50 metres Freestyle"),
    ("100 m freestyle", "Swimming 100 metres Freestyle"),
    ("200 m freestyle", "Swimming 200 metres Freestyle"),
    ("400 m freestyle", "Swimming 400 metres Freestyle"),
    ("800 m freestyle", "Swimming 800 metres Freestyle"),
    ("1,500 m freestyle", "Swimming 1,500 metres Freestyle"),
    ("100 m backstroke", "Swimming 100 metres Backstroke"),
    ("200 m backstroke", "Swimming 200 metres Backstroke"),
    ("100 m breaststroke", "Swimming 100 metres Breaststroke"),
    ("200 m breaststroke", "Swimming 200 metres Breaststroke"),
    ("100 m butterfly", "Swimming 100 metres Butterfly"),
    ("200 m butterfly", "Swimming 200 metres Butterfly"),
    ("200 m medley", "Swimming 200 metres Individual Medley"),
    ("400 m medley", "Swimming 400 metres Individual Medley"),
    ("10 km open water", "Swimming 10 kilometres"),
    ("Springboard diving", "Diving Springboard"),
    ("Platform diving", "Diving Platform"),
]
LABEL = {event: label for label, event in ROWS}

CELL_W, CELL_H, STEP_W, GLYPH_H = 53, 29, 14, 22
LEFT, TOP, GAP = 150, 160, 40


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    return o[(o.season == "Summer") & (o.year >= 1948) & (o.sport != "Art Competitions")]


def pool_entries(o):
    """Individual swimming and diving entries, with one event label across both naming schemes."""
    p = o[o.sport.isin(["Swimming", "Diving"])].copy()
    name = (
        p.event.str.replace(r" (Men|Women)'s", "", regex=True)
        .str.replace(r", (Men|Women)$", "", regex=True)
        .str.replace("Marathon Swimming", "Swimming")
        .str.replace(" Open Water", "")
    )
    p["row"] = name.map(LABEL)
    return p[p.row.notna()]


def podiums(p):
    """One row per podium step: does the nation with most steps on this podium hold it?"""
    out = []
    for key, d in p[p.medal.notna()].groupby(KEYS):
        nations = d.groupby("noc").size()
        top = nations.idxmax()
        swept = len(nations) == 1 and len(d) >= 3
        held = "sweep" if swept else "two" if nations.max() == 2 else "none"
        for medal, g in d.groupby("medal"):
            fill = held if held != "none" and top in set(g.noc) else "none"
            out.append((*key, medal, fill, held, top))
    return pd.DataFrame(out, columns=[*KEYS, "medal", "fill", "podium", "nation"])


def summer_sweeps(o):
    """Every event whose three or more medallists all came from one nation (team events out)."""
    m = o[o.medal.notna()]
    g = m.groupby(["year", "sport", "event"]).agg(
        n=("noc", "nunique"), known=("noc", "count"), rows=("id", "size"), most=("medal", "size")
    )
    per_medal = m.groupby(["year", "sport", "event", "medal"]).size().unstack(fill_value=0)
    # In a team event each medal goes to several people from every nation on the podium
    pair_or_team = (per_medal >= 2).all(axis=1)
    return g[(g.n == 1) & (g.known == g.rows) & (g.rows >= 3) & ~pair_or_team].reset_index()


def main():
    ss.enable()
    o = load()
    p = pool_entries(o)
    steps = podiums(p)
    pods = steps.drop_duplicates(KEYS)
    years = sorted(pods.year.unique())
    limit = p.groupby([*KEYS, "noc"]).id.nunique().groupby("year").max()
    three = pods[pods.year.map(limit) == 3]
    two = pods[pods.year.map(limit) == 2]
    swept = pods[pods.podium == "sweep"]
    allsw = summer_sweeps(o)
    ath = o[(o.sport == "Athletics") & (o.year >= 1984) & o.noc.notna()]
    n3, s3 = len(three), int((three.podium == "sweep").sum())
    n2, s2 = len(two), int((two.podium == "sweep").sum())
    no80 = three[three.year != 1980]
    early, late = three[three.year < 1960], three[three.year > 1960]
    facts = {
        "entry_limit_by_games": {int(y): int(v) for y, v in limit.items()},
        "sweeps_by_games": {
            int(y): int((pods[pods.year == y].podium == "sweep").sum()) for y in years
        },
        "podiums_three_entries": n3,
        "sweeps_three_entries": s3,
        "sweep_pct_three_entries": round(100 * s3 / n3, 1),
        "podiums_1948_1956": len(early),
        "sweeps_1948_1956": int((early.podium == "sweep").sum()),
        "podiums_1964_1980": len(late),
        "sweeps_1964_1980": int((late.podium == "sweep").sum()),
        "podiums_two_entries": n2,
        "sweeps_two_entries": s2,
        "podiums_1960": int((pods.year == 1960).sum()),
        "podiums_since_1984": int((pods.year >= 1984).sum()),
        "two_of_three_pct_two_entries": round(100 * (two.podium == "two").mean(), 1),
        "two_of_three_n_two_entries": int((two.podium == "two").sum()),
        "sweeps_by_nation": swept.nation.value_counts().to_dict(),
        "sweeps_without_1980": int((no80.podium == "sweep").sum()),
        "sweep_pct_without_1980": round(100 * (no80.podium == "sweep").mean(), 1),
        "all_summer_sweeps_1948_1980": int((allsw.year <= 1980).sum()),
        "athletics_events_with_three_from_one_nation_pct": round(
            100
            * (
                ath.groupby(["year", "event", "noc"]).id.nunique().groupby(["year", "event"]).max()
                >= 3
            ).mean(),
            1,
        ),
        "athletics_sweeps_since_1984": int(
            ((allsw.sport == "Athletics") & (allsw.year >= 1984)).sum()
        ),
        "sweeps_by_sex": swept.sex.value_counts().to_dict(),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    # Pixel layout: x to the right, y down
    col = {y: LEFT + i * CELL_W for i, y in enumerate(years)}
    block = {"M": TOP + 26, "F": TOP + 26 + len(ROWS) * CELL_H + GAP}
    row = {label: i for i, (label, _) in enumerate(ROWS)}
    width = LEFT + len(years) * CELL_W
    bottom = block["F"] + len(ROWS) * CELL_H
    height = bottom + 34
    sx = alt.Scale(domain=[0, width], nice=False)
    sy = alt.Scale(domain=[height, 0], nice=False)
    x = alt.X("x:Q", scale=sx, axis=None)
    y = alt.Y("y:Q", scale=sy, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=x, y=y, text="t:N")

    def rects(df, **mark):
        return alt.Chart(df).mark_rect(**mark).encode(x=x, x2="x2:Q", y=y, y2="y2:Q")

    def place(df, x0, base):
        slot, high = df.medal.map(lambda m: STEPS[m][0]), df.medal.map(lambda m: STEPS[m][1])
        left = x0 + slot * STEP_W
        return df.assign(x=left, x2=left + STEP_W - 1, y=base - GLYPH_H * high, y2=base)

    inset = (CELL_W - 3 * STEP_W) / 2
    glyphs = place(
        steps,
        steps.year.map(col) + inset,
        steps.sex.map(block) + (steps.row.map(row) + 1) * CELL_H - 3,
    )
    key_x = {"sweep": 0, "two": 330, "none": 640}
    key = pd.DataFrame(
        [(k, m, k if k != "two" or m != "Bronze" else "none") for k in key_x for m in STEPS],
        columns=["podium", "medal", "fill"],
    )
    key = place(key.assign(sex="K"), key.podium.map(key_x), 24)
    marks = pd.concat([glyphs, key])

    def draw(fill, sex, color, opacity):
        d = marks[(marks.fill == fill) & marks.sex.isin(list(sex))][["x", "x2", "y", "y2"]]
        return rects(d, color=color, opacity=opacity)

    bands = [(col[1960], col[1960] + CELL_W), (col[1984], width)]
    band = pd.DataFrame([(a, 44, b, bottom + 4) for a, b in bands], columns=["x", "y", "x2", "y2"])
    mid = {g: col[g] + CELL_W / 2 for g in years}
    n_sweeps = facts["sweeps_by_games"]
    head = {"fontSize": 17, "fontWeight": "bold"}
    small = {"fontSize": 13, "color": ss.SLATE}
    names = [(LEFT - 10, block[s] + (row[r] + 0.5) * CELL_H + 1, r) for s in block for r in row]
    heads = [
        (
            1948,
            "Three entries",
            f"{facts['sweeps_1948_1956']} of {facts['podiums_1948_1956']} swept",
        ),
        (
            1964,
            "Three entries",
            f"{facts['sweeps_1964_1980']} of {facts['podiums_1964_1980']} swept",
        ),
        (1984, "Two entries", f"0 of {facts['podiums_since_1984']} swept"),
    ]
    chart = alt.layer(
        rects(band, color=ss.MIST, opacity=0.55),
        draw("none", "MFK", ss.SLATE, 0.22),
        draw("two", "M", ss.BLUE, 0.4),
        draw("two", "F", ss.PINE, 0.4),
        draw("two", "K", ss.INK, 0.4),
        draw("sweep", "M", ss.BLUE, 1),
        draw("sweep", "F", ss.PINE, 1),
        draw("sweep", "K", ss.INK, 1),
        text(
            [
                (key_x["sweep"] + 52, 14, "One nation took all three medals"),
                (key_x["two"] + 52, 14, "One nation took two of the three"),
                (key_x["none"] + 52, 14, "No nation took more than one"),
            ],
            **small,
        ),
        text([(col[g] + 12, 62, t) for g, t, _ in heads], **head),
        text([(col[g] + 12, 83, t) for g, _, t in heads], **head),
        text(
            [(mid[g], 110, str(g)) for g in years], align="center", fontSize=13, fontWeight="bold"
        ),
        text([(0, 128, "Entries allowed per nation")], **small),
        text([(mid[g], 128, str(limit[g])) for g in years], align="center", **small),
        text([(0, 146, "Podiums swept")], fontSize=13, fontWeight="bold"),
        text(
            [(mid[g], 146, str(n_sweeps[g])) for g in years],
            align="center",
            fontSize=13,
            fontWeight="bold",
        ),
        text([(0, block["M"] - 6, "Men")], **head, color=ss.BLUE),
        text([(0, block["F"] - 6, "Women")], **head, color=ss.PINE),
        text(names, align="right", fontSize=12, color=ss.SLATE),
        text(
            [
                (
                    col[1960],
                    bottom + 20,
                    f"1960: cut to two for one Games, 0 of {facts['podiums_1960']} swept",
                )
            ],
            fontSize=14,
            fontWeight="bold",
        ),
    ).properties(width=width, height=height)
    nat = facts["sweeps_by_nation"]
    chart = ss.finish(
        chart,
        title=[
            f"Olympic pool sweeps ended by rule: {s3} when nations could enter three,",
            "none when limited to two",
        ],
        subtitle=[
            "Every individual swimming and diving podium at the Summer Games, 1948-2024. "
            "Each small podium is one event; a blank means it was not held.",
            "On every podium the centre step is gold, the left step silver and the right step bronze.",
            "White columns: a nation could enter three athletes per event, and "
            f"{s3} of {n3} podiums were swept ({facts['sweeps_1948_1956']} + {facts['sweeps_1964_1980']}). "
            "Grey columns: only two could enter, so a sweep is impossible.",
        ],
        note=[
            f"Sweeps: United States {nat['USA']}, East Germany {nat['GDR']}, "
            f"Soviet Union {nat['URS']}, Australia {nat['AUS']}. Of these, {n_sweeps[1980]} came at the boycotted 1980 Games; "
            f"without them the count is {facts['sweeps_without_1980']} of {len(no80)}.",
            "Track and field, where nations can still enter three, has had "
            f"{facts['athletics_sweeps_since_1984']} sweeps since 1984.",
            "Entry limits are read from the data: the most athletes any nation had in one event. "
            "Relays and synchronised diving are left out. In a tie, a step can be shared or missing.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
