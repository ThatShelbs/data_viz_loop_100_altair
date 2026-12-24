"""World tile grid map: who won each nation's first Olympic gold, women or men."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
CUT = 1980
TILE, GAP = 44, 3

# Hand-placed layout: (row, first column, codes left to right; "." = empty cell)
LAYOUT = [
    (1, 0, ". CAN"),
    (2, 0, ". USA . . . BER"),
    (3, 0, "MEX . . CUB BAH"),
    (4, 0, "GUA BIZ . JAM HAI DOM PUR ISV IVB"),
    (5, 0, "ESA HON . CAY . . SKN ANT"),
    (6, 0, ". NCA . . . . DMA"),
    (7, 0, ". CRC PAN . ARU VIN LCA BAR"),
    (8, 0, ". . COL VEN TTO GRN"),
    (9, 0, ". . ECU GUY SUR"),
    (10, 0, ". . PER BRA"),
    (11, 0, ". . BOL PAR"),
    (12, 0, ". . CHI ARG URU"),
    (0, 10, "ISL . . NOR SWE FIN"),
    (1, 10, ". . . . . EST RUS"),
    (2, 10, "IRL GBR . DEN . LAT BLR"),
    (3, 10, ". . NED GER POL LTU UKR"),
    (4, 10, ". BEL LUX CZE SVK MDA . . GEO"),
    (5, 10, ". FRA SUI AUT HUN ROU . . ARM AZE"),
    (6, 10, ". MON LIE SLO CRO SRB BUL . TUR"),
    (7, 10, "POR AND ITA SMR BIH KOS MKD"),
    (8, 10, "ESP . MLT . MNE ALB GRE . CYP"),
    (10, 10, "MAR ALG TUN LBA EGY"),
    (11, 9, "CPV MTN MLI BUR NIG CHA SUD ERI DJI"),
    (12, 9, "SEN GAM GUI TOG BEN NGR CAF SSD ETH SOM"),
    (13, 9, "GBS SLE LBR CIV GHA GEQ CMR UGA KEN"),
    (14, 13, "STP GAB CGO COD RWA TAN SEY"),
    (15, 14, "ANG ZAM BDI MAW COM"),
    (16, 14, "NAM BOT ZIM MOZ MAD MRI"),
    (17, 15, "RSA LES SWZ"),
    (4, 22, "KAZ . . MGL . PRK"),
    (5, 20, "TKM UZB KGZ . CHN . . KOR JPN"),
    (6, 19, "SYR IRQ IRI AFG TJK NEP BHU . HKG TPE"),
    (7, 19, "LBN JOR KUW PAK IND BAN MYA LAO VIE"),
    (8, 19, "ISR PLE KSA BRN QAT . . THA CAM . PHI"),
    (9, 19, ". . YEM OMA UAE . SRI . MAS BRU"),
    (10, 19, ". . . . . MDV . . SGP INA TLS"),
    (11, 25, "PLW GUM FSM MHL"),
    (12, 25, ". PNG NRU KIR"),
    (13, 25, ". SOL TUV SAM ASA"),
    (14, 25, "AUS VAN FIJ TGA COK"),
    (15, 25, ". . NZL"),
]
# Codes that are not one of today's national committees
NOT_TODAY = (
    "AHO AIN ANZ BOH COR CRT EOR EUN FRG GDR IOA LIB MAL MIX NBO NFL RHO ROC ROT SAA SCG "
    "TCH UAR UNK URS VNM WIF YAR YMD YUG"
).split()


def tiles():
    noc = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", keep_default_na=False)
    rows = [
        (code, col + i, row)
        for row, col, line in LAYOUT
        for i, code in enumerate(line.split())
        if code != "."
    ]
    t = pd.DataFrame(rows, columns=["noc", "col", "row"])
    today = set(noc.noc) - set(NOT_TODAY)
    assert not t.noc.duplicated().any(), t.noc[t.noc.duplicated()].tolist()
    assert not t.duplicated(["col", "row"]).any(), t[t.duplicated(["col", "row"], keep=False)]
    assert set(t.noc) == today, (set(t.noc) - today, today - set(t.noc))
    return t


def first_golds():
    """Sexes of the gold medallists at the first Games where each nation won gold."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.sport != "Art Competitions") & (o.year != 1906)]
    # Winter Games came before Summer Games when they shared a year
    o = o.assign(when=o.year + (o.season == "Summer").astype(int) * 0.5)
    # Only Games where the medal table credits the nation with a gold. In 1900-1924 this drops
    # members of mixed-nation teams and some individual champions (Canada, Luxembourg, Norway)
    m = pd.read_parquet(ROOT / "data" / "medal_table.parquet")
    credited = set(zip(m[m.gold > 0].games, m[m.gold > 0].noc))
    g = o[o.medal == "Gold"]
    recorded = g.groupby("noc").year.min()
    dropped = g[[key not in credited for key in zip(g.games, g.noc)]]
    g = g[[key in credited for key in zip(g.games, g.noc)]]
    g = g[g.when == g.groupby("noc").when.transform("min")]
    first = g.groupby("noc").agg(
        year=("year", "min"), who=("sex", lambda s: "Both" if s.nunique() > 1 else s.iloc[0])
    )
    # Nations whose earliest gold in the athlete records is not credited by the medal table
    shown = first.year.to_dict()
    moved = {
        noc: {
            "athlete_records": int(year),
            "shown": int(shown[noc]) if noc in shown else None,
            "events": sorted(set(dropped[(dropped.noc == noc) & (dropped.year == year)].event)),
        }
        for noc, year in recorded.items()
        if shown.get(noc) != year
    }
    return o, first.reset_index(), moved


def main():
    ss.enable()
    t = tiles()
    o, first, moved = first_golds()
    t = t.merge(first, on="noc", how="left")
    t["who"] = t.who.fillna("None")
    t["recent"] = t.year >= CUT

    def count(d):
        return {k: int((d.who == k).sum()) for k in ("F", "M", "Both")} | {"n": len(d)}

    won = t[t.who != "None"]
    old, new = count(won[~won.recent]), count(won[won.recent])
    people = o.drop_duplicates(["id", "when"])
    share = {
        "before": 100 * (people[people.year < CUT].sex == "F").mean(),
        "since": 100 * (people[people.year >= CUT].sex == "F").mean(),
    }
    # Golds won by women only or men only, an event counted once per Games
    ev = o[o.medal == "Gold"].groupby(["when", "event"]).sex.agg(["nunique", "first"])
    ev = ev[ev["nunique"] == 1].reset_index()
    recent = ev.when >= CUT
    women_golds = {
        k: round(100 * (ev[side]["first"] == "F").mean())
        for k, side in (("before", ~recent), ("since", recent))
    }
    facts = {
        "before_1980": old,
        "since_1980": new,
        "since_1980_women_pct_of_single_sex_firsts": round(100 * new["F"] / (new["F"] + new["M"])),
        "since_1980_women_pct_of_all_firsts": round(100 * new["F"] / new["n"]),
        "women_pct_of_athletes_before_1980": round(share["before"]),
        "women_pct_of_athletes_since_1980": round(share["since"]),
        "women_pct_of_single_sex_golds_before_1980": women_golds["before"],
        "women_pct_of_single_sex_golds_since_1980": women_golds["since"],
        "before_1980_women_pct_of_single_sex_firsts": round(100 * old["F"] / (old["F"] + old["M"])),
        "nations_on_map": len(t),
        "nations_with_gold": len(won),
        "nations_without_gold": int((t.who == "None").sum()),
        "women_first": {r.noc: int(r.year) for r in won[won.who == "F"].itertuples()},
        "men_first_since_1980": {
            r.noc: int(r.year) for r in won[(won.who == "M") & won.recent].itertuples()
        },
        "both_first": {r.noc: int(r.year) for r in won[won.who == "Both"].itertuples()},
        "earlier_golds_not_credited": moved,
        "by_cut_year": {
            c: {"before": count(won[won.year < c]), "since": count(won[won.year >= c])}
            for c in (1972, 1976, 1984, 1992)
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    parts = []
    for r in t.itertuples():
        x, y = r.col * TILE, r.row * TILE
        w = TILE - GAP
        op = 1 if r.recent or r.who in ("None", "F") else 0.28
        if r.who == "Both":
            parts.append((x, x + w / 2, y, y + w, ss.PINE, op))
            parts.append((x + w / 2, x + w, y, y + w, ss.BLUE, op))
        else:
            fill = {"F": ss.PINE, "M": ss.BLUE, "None": ss.MIST}[r.who]
            parts.append((x, x + w, y, y + w, fill, op))
    cells = pd.DataFrame(parts, columns=["x", "x2", "y", "y2", "fill", "op"])
    width, height = 30 * TILE, 18 * TILE
    sx, sy = alt.Scale(domain=[0, width], nice=False), alt.Scale(domain=[height, 0], nice=False)

    def ex(f="x"):
        return alt.X(f, type="quantitative", scale=sx, axis=None)

    def ey(f="y"):
        return alt.Y(f, type="quantitative", scale=sy, axis=None)

    def rects(d):
        return (
            alt.Chart(d)
            .mark_rect()
            .encode(
                x=ex(), x2="x2", y=ey(), y2="y2",
                color=alt.Color("fill:N", scale=None), opacity=alt.Opacity("op:Q", scale=None),
            )
        )  # fmt: skip

    def text(rows, size=13, weight="normal", color=ss.SLATE, align="left"):
        d = pd.DataFrame(rows, columns=["x", "y", "t"])
        return (
            alt.Chart(d)
            .mark_text(
                align=align, baseline="middle", fontSize=size, fontWeight=weight, color=color
            )
            .encode(x=ex(), y=ey(), text="t:N")
        )

    layers = [rects(cells)]
    mid = (TILE - GAP) / 2
    dark = t.recent | (t.who == "F")
    for d, color in ((t[dark], ss.WHITE), (t[~dark & (t.who != "None")], ss.INK)):
        px, py = d.col * TILE + mid, d.row * TILE
        layers += [
            text(list(zip(px, py + 14, d.noc)), 13, "bold", color, "center"),
            text(list(zip(px, py + 30, d.year.astype(int).astype(str))), 11, "normal", color, "center"),
        ]  # fmt: skip
    d = t[t.who == "None"]
    layers.append(
        text(list(zip(d.col * TILE + mid, d.row * TILE + mid, d.noc)), 12, color=ss.SLATE, align="center")
    )  # fmt: skip

    # Scoreboard, top right
    x0 = 19 * TILE
    layers += [
        text([(x0, 10, "First golds won since 1980")], 15, "bold", ss.INK),
        text([(x0, 50, str(new["F"]))], 34, "bold", ss.PINE),
        text([(x0 + 50, 50, "by women")], 15, "bold", ss.PINE),
        text([(x0 + 165, 50, str(new["M"]))], 34, "bold", ss.BLUE),
        text([(x0 + 215, 50, "by men")], 15, "bold", ss.BLUE),
        text([(x0 + 310, 50, str(new["Both"]))], 34, "bold", ss.INK),
        text([(x0 + 340, 50, "by both at once")], 15, "bold", ss.INK),
        text(
            [
                (x0, 86, f"Before 1980: {old['F']} by women, {old['M']} by men, {old['Both']} by both."),
                (x0, 112, f"Since 1980 women won {facts['since_1980_women_pct_of_single_sex_firsts']}% of the first golds won by one sex alone,"),
                (x0, 131, f"in line with their {women_golds['since']}% share of all such golds."),
            ]
        ),
    ]  # fmt: skip

    # Key, bottom left
    ky, step = 13.6 * TILE, 30
    key = [
        ("Women won the first gold", [(0, 22, ss.PINE, 1)]),
        ("Men won it, 1980 or later", [(0, 22, ss.BLUE, 1)]),
        ("Men won it, before 1980", [(0, 22, ss.BLUE, 0.28)]),
        ("Both, at the same Games", [(0, 11, ss.PINE, 1), (11, 22, ss.BLUE, 1)]),
        ("No gold yet", [(0, 22, ss.MIST, 1)]),
    ]
    k = [(a, b, ky + i * step, ky + i * step + 22, c, op)
         for i, (_, bits) in enumerate(key) for a, b, c, op in bits]  # fmt: skip
    layers.append(rects(pd.DataFrame(k, columns=cells.columns)))
    layers.append(
        text([(32, ky + i * step + 11, s) for i, (s, _) in enumerate(key)], 14, color=ss.INK)
    )

    # Names behind some green tiles, bottom right
    nx, ny = 21 * TILE, 16 * TILE
    layers += [
        text([(nx, ny, "Behind the green tiles")], 14, "bold", ss.PINE),
        text(
            [
                (nx, ny + 21, "Algeria: Hassiba Boulmerka, 1,500 metres"),
                (nx, ny + 40, "Philippines: Hidilyn Diaz, weightlifting"),
                (nx, ny + 59, "Zimbabwe: the women's hockey team"),
            ]
        ),
    ]
    chart = alt.layer(*layers).properties(width=width, height=height)
    chart = ss.finish(
        chart,
        title=f"Since 1980, women have won the first Olympic gold for {new['F']} nations; before that, for {old['F']}",
        subtitle=[
            "Who won each nation's first Olympic gold medal, Summer or Winter, 1896-2026. One tile per national Olympic committee, placed",
            "roughly where it lies on the map. The year is the Games of that first gold.",
        ],
        note=[
            "First gold under the nation's own flag: golds for the Soviet Union, Czechoslovakia, Yugoslavia, Serbia and Montenegro, East and West Germany or neutral teams are not passed on to today's nations.",
            "A gold counts only where the medal table credits the nation. It does not credit individual wins that the athlete records list for Canada in 1900, Luxembourg in 1900 and Norway in 1904, so later years are shown.",
            "Both: women and men each won gold, or a mixed team did, at that first Games. Mixed-nation teams, the 1906 Games and Art Competitions are left out. Letters are Olympic country codes.",
            "Bahrain: the medal table also lists a 2012 gold, but the athlete records name no winner, so 2016 is shown. Some nations here are territories, such as Bermuda and Puerto Rico.",
        ],
    )  # fmt: skip
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
