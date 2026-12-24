"""Men's gymnastics apparatus medallists as flowers: one petal per apparatus they competed on."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PREFIX = "Gymnastics Men's "
# event name -> label, in petal order (clockwise from the top) and column order
APPARATUS = {
    "Floor Exercise": "Floor",
    "Pommelled Horse": "Pommel horse",
    "Rings": "Rings",
    "Parallel Bars": "Parallel bars",
    "Horizontal Bar": "Horizontal bar",
}
GAMES = [1936, *range(1948, 2017, 4)]  # no Games in 1940 and 1944
MEDALS = ["Gold", "Silver", "Bronze"]
PETAL = "M0,0C0.52,-0.42,0.42,-1,0,-1C-0.42,-1,-0.52,-0.42,0,0Z"

W, H = 1400, 1224
LEFT, CELL, PITCH, ROW, R = 96, 206, 40, 47, 19
MEDAL_X, FIELD_X = 1215, 1345
TOP, GAP = 262, 62  # first row centre; extra space between the two eras


def load():
    """Medals (one row each, with the set of apparatus entered) and one row per gymnast per Games."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet").drop_duplicates()
    o = o[(o.sport == "Gymnastics") & (o.sex == "M") & o.year.between(1932, 2016)]
    o = o.assign(app=o.event.str.removeprefix(PREFIX))
    vault = set(map(tuple, o[o.app == "Horse Vault"][["year", "id"]].to_numpy()))
    five = o[o.app.isin(APPARATUS)]
    field = five.groupby(["year", "id"]).app.agg(frozenset).rename("entered").reset_index()
    field["all_five"] = field.entered.map(len) == 5
    medals = five[five.medal.notna()].merge(field, on=["year", "id"])
    medals["vaulted"] = [t in vault for t in map(tuple, medals[["year", "id"]].to_numpy())]
    medals["app_no"] = medals.app.map(list(APPARATUS).index)
    medals["rank"] = medals.medal.map(MEDALS.index)
    medals = medals.sort_values(["year", "app_no", "rank", "id"])
    # 1932 is used only to explain the start of the window; it is not drawn or counted
    before = {
        "medals": int((medals.year == 1932).sum()),
        "all_rounder": int(medals[medals.year == 1932].all_five.sum()),
        "gymnasts": int((field.year == 1932).sum()),
        "all_rounders_in_field": int(field[field.year == 1932].all_five.sum()),
    }
    before["specialist"] = before["medals"] - before["all_rounder"]
    shown = [t[t.year >= GAMES[0]] for t in (medals, field, o)]
    assert sorted(shown[0].year.unique()) == GAMES
    return *shown, before


def compute_facts(medals, field, o, before):
    old, new = medals[medals.year <= 1992], medals[medals.year >= 1996]
    team = o[o.app == "Team All-Around"].groupby(["year", "noc"]).id.nunique()
    per_app = o[o.app.isin(APPARATUS)].groupby(["year", "noc", "app"]).id.nunique()
    # 1996: entries per apparatus in the nations that had a seven-man team
    sevens = team[1996][team[1996] == 7].index
    cells = per_app[1996].loc[list(sevens)]
    f = {
        "medals_1936_1992": len(old),
        "all_rounder_medals_1936_1992": int(old.all_five.sum()),
        "also_vaulted_1936_1992": int(old.vaulted.sum()),
        "medals_1996_2016": len(new),
        "all_rounder_medals_1996_2016": int(new.all_five.sum()),
        "all_rounder_medal_pct_1996_2016": round(100 * new.all_five.mean()),
        "field_pct_1936_1992": round(100 * field[field.year <= 1992].all_five.mean(), 1),
        "field_pct_1996_2016": round(100 * field[field.year >= 1996].all_five.mean()),
        "one_apparatus_medals_1996_2016": int((new.entered.map(len) == 1).sum()),
        "team_size": {str(y): int(team[y].max()) for y in (1992, 1996, 2000, 2012)},
        "most_per_apparatus": {str(y): int(per_app[y].max()) for y in (1992, 1996, 2000, 2012)},
        "teams_1996": {
            "teams": len(team[1996]),
            "teams_of_seven": len(sevens),
            "fewest_on_an_apparatus": int(cells.min()),
            "team_apparatus_pairs": len(cells),
            "pairs_with_six_entered": int((cells == 6).sum()),
            "pairs_with_seven_entered": int((cells == 7).sum()),
        },
        "games_1932": before,
        "by_games": [],
        "by_apparatus_1996_2016": {},
    }
    for y, g in medals.groupby("year"):
        r = field[field.year == y].all_five
        f["by_games"].append(
            {
                "year": int(y),
                "medals": len(g),
                "all_rounder": int(g.all_five.sum()),
                "gymnasts": len(r),
                "field_pct": round(100 * r.mean()),
            }
        )
    for a, g in new.groupby("app"):
        f["by_apparatus_1996_2016"][a] = [int(g.all_five.sum()), len(g)]
    return f


def row_y(year):
    return TOP + GAMES.index(year) * ROW + (GAP if year >= 1996 else 0)


def petals(flowers):
    """Five petals per flower: x, y, entered set, size -> one row per petal."""
    return pd.DataFrame(
        [
            {"x": x, "y": y, "angle": 72 * k, "on": a in entered, "size": (2 * r) ** 2}
            for x, y, entered, r in flowers
            for k, a in enumerate(APPARATUS)
        ]
    )


def main():
    ss.enable()
    medals, field, o, before = load()
    f = compute_facts(medals, field, o, before)

    # Flowers sit centred under their apparatus, gold to bronze from left to right.
    flowers = []
    for (y, k), g in medals.groupby(["year", "app_no"]):
        mid = LEFT + CELL * (k + 0.5)
        for j, entered in enumerate(g.entered):
            flowers.append((mid + (j - (len(g) - 1) / 2) * PITCH, row_y(y), entered, R))

    def pick(year, name, app):
        hit = medals[(medals.year == year) & (medals.app == app) & medals.name.str.contains(name)]
        assert len(hit) == 1
        return hit.iloc[0].entered

    uchimura = pick(2012, "Uchimura", "Floor Exercise")
    petrounias = pick(2016, "Petrounias", "Rings")
    assert len(uchimura) == 5 and petrounias == frozenset(["Rings"])
    f["example_petals"] = {"Uchimura 2012": len(uchimura), "Petrounias 2016": len(petrounias)}
    f["marks_drawn"] = len(flowers)
    (HERE / "facts.json").write_text(json.dumps(f, indent=2), encoding="utf-8")
    print(json.dumps(f))

    ky, kr = 86, 50  # the two large key flowers
    k1, k2 = 190, 690
    p = petals([*flowers, (k1, ky, uchimura, kr), (k2, ky, petrounias, kr)])

    def x(field_name="x"):
        return alt.X(
            field_name, type="quantitative", axis=None, scale=alt.Scale(domain=[0, W], nice=False)
        )

    def y(field_name="y"):
        return alt.Y(
            field_name, type="quantitative", axis=None, scale=alt.Scale(domain=[H, 0], nice=False)
        )

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "color": ss.INK, "fontSize": 13, **mark}
        return alt.Chart(df).mark_text(**mark).encode(x=x(), y=y(), text="t:N")

    def draw(data, color):
        return (
            alt.Chart(data)
            .mark_point(
                shape=PETAL, filled=True, color=color, opacity=1, stroke=ss.WHITE, strokeWidth=0.8
            )
            .encode(
                x=x(),
                y=y(),
                angle=alt.Angle("angle:Q", scale=None),
                size=alt.Size("size:Q", scale=None),
            )
        )

    old_label = f"1936-1992: all-rounders won all {f['medals_1936_1992']} medals"
    new_label = (
        f"1996-2016: all-rounders won {f['all_rounder_medals_1996_2016']} of "
        f"{f['medals_1996_2016']} medals"
    )
    old_y, new_y = row_y(GAMES[0]) - 43, row_y(1996) - 43
    bands = pd.DataFrame([{"x": 0, "x2": W, "y": v - 15, "y2": v + 15} for v in (old_y, new_y)])
    band = alt.Chart(bands).mark_rect(color=ss.CLOUD).encode(x=x(), x2="x2", y=y(), y2="y2")

    games = f["by_games"]
    mids = {a: LEFT + CELL * (k + 0.5) for k, a in enumerate(APPARATUS)}
    head_y = old_y - 36
    foot_y = row_y(2016) + 47
    foot = pd.DataFrame([{"x": 0, "x2": W, "y": foot_y - 18}])
    bold = {"fontWeight": "bold"}
    mid = {"align": "center"}
    size, most = f["team_size"], f["most_per_apparatus"]

    names = []
    for (dx, dy, align), label in zip(
        [
            (0, -62, "center"),
            (56, -18, "left"),
            (38, 48, "left"),
            (-38, 48, "right"),
            (-56, -18, "right"),
        ],
        APPARATUS.values(),
    ):
        names.append(text([(k1 + dx, ky + dy, label)], align=align, fontSize=12, color=ss.SLATE))

    layers = [
        band,
        draw(p[~p.on], ss.MIST),
        draw(p[p.on], ss.BLUE),
        *names,
        text([(k1 + 150, ky - 22, "An all-rounder: five petals")], fontSize=16, **bold),
        text(
            [
                (k1 + 150, ky + 2, "Kohei Uchimura, floor silver in 2012,"),
                (k1 + 150, ky + 21, "competed on all five apparatus"),
            ],
            color=ss.SLATE,
        ),
        text([(k2 + 72, ky - 22, "A specialist: petals missing")], fontSize=16, **bold),
        text(
            [
                (k2 + 72, ky + 2, "Eleftherios Petrounias, rings gold"),
                (k2 + 72, ky + 21, "in 2016, competed on rings only"),
            ],
            color=ss.SLATE,
        ),
        text([(mids[a], head_y, n) for a, n in APPARATUS.items()], fontSize=14, **bold, **mid),
        text(
            [(MEDAL_X, head_y - 9, "Medals won by"), (MEDAL_X, head_y + 8, "all-rounders")],
            **bold,
            **mid,
        ),
        text(
            [(FIELD_X, head_y - 9, "All-rounders"), (FIELD_X, head_y + 8, "in whole field")],
            color=ss.SLATE,
            **mid,
        ),
        text([(12, old_y, old_label), (12, new_y, new_label)], fontSize=16, color=ss.BLUE, **bold),
        text(
            [
                (
                    W - 12,
                    old_y,
                    f"In 1992, teams had {size['1992']} men and entered up to {most['1992']} on each apparatus",
                ),
                (
                    W - 12,
                    new_y,
                    f"In 2000, teams had {size['2000']} men but entered at most {most['2000']} on each; "
                    f"in 2012, {size['2012']} men and at most {most['2012']} on each",
                ),
            ],
            align="right",
            color=ss.SLATE,
        ),
        text([(12, row_y(g["year"]), str(g["year"])) for g in games], fontSize=14, **bold),
        text(
            [(MEDAL_X, row_y(g["year"]), f"{g['all_rounder']} of {g['medals']}") for g in games],
            fontSize=15,
            **bold,
            **mid,
        ),
        text(
            [(FIELD_X, row_y(g["year"]), f"{g['field_pct']}%") for g in games],
            fontSize=14,
            color=ss.SLATE,
            **mid,
        ),
        alt.Chart(foot).mark_rule(color=ss.SLATE, strokeWidth=1).encode(x=x(), x2="x2", y=y()),
        text(
            [(12, foot_y, "All-rounders"), (12, foot_y + 17, "1996-2016")],
            fontSize=13,
            color=ss.SLATE,
        ),
        text(
            [
                (mids[a], foot_y + 8, "{} of {}".format(*f["by_apparatus_1996_2016"][a]))
                for a in APPARATUS
            ]
            + [
                (
                    MEDAL_X,
                    foot_y + 8,
                    f"{f['all_rounder_medals_1996_2016']} of {f['medals_1996_2016']}",
                )
            ],
            fontSize=15,
            **bold,
            **mid,
        ),
        text(
            [(FIELD_X, foot_y + 8, f"{f['field_pct_1996_2016']}%")],
            fontSize=14,
            color=ss.SLATE,
            **mid,
        ),
    ]
    chart = ss.finish(
        alt.layer(*layers).properties(width=W, height=H),
        title=[
            f"All-rounders won all {f['medals_1936_1992']} medals on five men's Olympic gymnastics apparatus",
            "in 1936-1992, but only half in 1996-2016",
        ],
        subtitle=[
            "Each flower is one medal at the Summer Games of 1936-2016. Each blue petal is an apparatus "
            "the medallist competed on at those Games; a pale petal is one he did not.",
            "In each group, medals run from gold on the left to bronze on the right.",
        ],
        note=[
            "Medals on five single apparatus; ties add extra medals. An all-rounder competed on all five "
            "at that Games. Team and all-around medals are not shown.",
            "Vault is left out because the data stops listing everyone who vaulted in 2008. "
            "The count stops at 2016 because event names change in the data after that.",
            f"It starts in 1936, the first Games where nearly every gymnast did all five. Specialists "
            f"are not new: in 1932 they won {before['specialist']} of {before['medals']} medals. "
            "There were no Games in 1940 and 1944.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
