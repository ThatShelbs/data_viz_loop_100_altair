"""Host medal gains as blocks: width is entries, height is medals per 100 entries, area is medals."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

OUT = Path(__file__).parent

# Host Games: year, NOC, name on the chart. West Germany and the Soviet Union keep their own codes.
HOSTS = [
    (1952, "FIN", "Finland"),
    (1956, "AUS", "Australia"),
    (1960, "ITA", "Italy"),
    (1964, "JPN", "Japan"),
    (1968, "MEX", "Mexico"),
    (1972, "FRG", "West Germany"),
    (1976, "CAN", "Canada"),
    (1980, "URS", "Soviet Union"),
    (1984, "USA", "United States"),
    (1988, "KOR", "South Korea"),
    (1992, "ESP", "Spain"),
    (1996, "USA", "United States"),
    (2000, "AUS", "Australia"),
    (2004, "GRE", "Greece"),
    (2008, "CHN", "China"),
    (2012, "GBR", "Great Britain"),
    (2016, "BRA", "Brazil"),
]
BASE = {1984: 1976}  # the United States skipped Moscow 1980
BOYCOTTED = (1980, 1984)

# ---------------------------------------------------------------- data
raw = pd.read_parquet("data/olympics.parquet").drop_duplicates()
art = raw[(raw.sport == "Art Competitions") & raw.medal.notna()]
raw = raw[(raw.season == "Summer") & (raw.sport != "Art Competitions") & (raw.year != 1906)]
table = pd.read_parquet("data/medal_table.parquet")
table = table[table.season == "Summer"].groupby(["year", "noc"]).total.sum()
# Entries leave out Art Competitions, so its medals come off the medal table too (one row each).
# Among the Games used here this changes only Finland 1948: 24 medals become 20.
table = table.sub(art.groupby(["year", "noc"]).size(), fill_value=0).astype(int)

# A team event is one whose gold medal usually goes to two or more people of one country.
gold = raw[raw.medal == "Gold"].groupby(["event", "year", "noc"]).size().groupby("event").median()
raw["is_team"] = raw.event.isin(gold[gold >= 2].index)


def entries_of(d: pd.DataFrame) -> pd.DataFrame:
    """One row per entry: an athlete in an individual event, or a team in a team event."""
    unit = d.team.fillna("unnamed").where(d.is_team, d.id.astype(str))
    return d.assign(unit=unit).drop_duplicates(["year", "event", "noc", "unit"])


entries = entries_of(raw.dropna(subset=["noc"]))
n_entries = entries.groupby(["year", "noc"]).size()


def split(e0, e1, m0, m1) -> dict:
    """Extra entries at the old hit rate, then the change in hit rate over all entries at home."""
    return {
        "e0": int(e0),
        "e1": int(e1),
        "m0": int(m0),
        "m1": int(m1),
        "r0": 100 * m0 / e0,
        "r1": 100 * m1 / e1,
        "from_entries": (e1 - e0) * m0 / e0,
        "from_rate": (m1 / e1 - m0 / e0) * e1,
    }


rows, both = [], []
for year, noc, name in HOSTS:
    prev = BASE.get(year, year - 4)
    counts = (n_entries[prev, noc], n_entries[year, noc], table[prev, noc], table[year, noc])
    rows.append({"year": year, "name": name} | split(*counts))
    a = entries[(entries.year == prev) & (entries.noc == noc)]
    b = entries[(entries.year == year) & (entries.noc == noc)]
    shared = set(a.event) & set(b.event)
    a, b_same = a[a.event.isin(shared)], b[b.event.isin(shared)]
    both.append(
        {
            "year": year,
            "e0": len(a),
            "m0": a.medal.count(),
            "e1": len(b_same),
            "m1": b_same.medal.count(),
            "new_e": len(b) - len(b_same),
            "new_m": b.medal.count() - b_same.medal.count(),
        }
    )
hosts = pd.DataFrame(rows)
core = hosts[~hosts.year.isin(BOYCOTTED)]
total = split(core.e0.sum(), core.e1.sum(), core.m0.sum(), core.m1.sum())
every = split(hosts.e0.sum(), hosts.e1.sum(), hosts.m0.sum(), hosts.m1.sum())
both = pd.DataFrame(both).set_index("year").drop(list(BOYCOTTED))

# Rough check on Tokyo 2020 and Paris 2024: fill a missing NOC from the same athlete's other rows,
# first at the same Games, then at the athlete's latest Games with a known NOC.
known = raw.dropna(subset=["noc"]).sort_values("year", kind="stable")
latest = known.groupby("id").noc.last()
same_games = known.drop_duplicates(["year", "id"]).set_index(["year", "id"]).noc.to_dict()
late = raw[raw.year >= 2016].copy()
late["noc"] = [
    noc if pd.notna(noc) else same_games.get((year, i), latest.get(i))
    for noc, year, i in zip(late.noc, late.year, late.id)
]
late_n = entries_of(late.dropna(subset=["noc"])).groupby(["year", "noc"]).size()
recent = {
    y: split(late_n[y - 4, n], late_n[y, n], table[y - 4, n], table[y, n])
    for y, n in ((2020, "JPN"), (2024, "FRA"))
}


def whole(s) -> tuple[int, int]:
    """Whole-number split that still adds up to the change in medals."""
    from_entries = round(s["from_entries"])
    return from_entries, s["m1"] - s["m0"] - from_entries


def signed(v: int) -> str:
    return f"+{v:,}" if v > 0 else f"\N{MINUS SIGN}{-v:,}" if v < 0 else "0"


def summary(s) -> dict:
    return {
        "entries": [s["e0"], s["e1"]],
        "medals": [s["m0"], s["m1"]],
        "hit_rate": [round(s["r0"], 1), round(s["r1"], 1)],
        "medals_from_entries": whole(s)[0],
        "medals_from_hit_rate": whole(s)[1],
    }


def rate(medals, n) -> float:
    return round(100 * medals.sum() / n.sum(), 1)


not_china = both.drop(2008)
facts = {
    "hosts_counted": len(core),
    "entries_before": total["e0"],
    "entries_home": total["e1"],
    "medals_before": total["m0"],
    "medals_home": total["m1"],
    "medals_gain": total["m1"] - total["m0"],
    "medals_gain_pct": round(100 * (total["m1"] / total["m0"] - 1)),
    "entries_gain_pct": round(100 * (total["e1"] / total["e0"] - 1)),
    "hit_rate_before": round(total["r0"], 1),
    "hit_rate_home": round(total["r1"], 1),
    "medals_from_entries": whole(total)[0],
    "medals_from_hit_rate": whole(total)[1],
    "host_by_host_from_entries": round(core.from_entries.sum()),
    "host_by_host_from_hit_rate": round(core.from_rate.sum()),
    "all_17_entries": [every["e0"], every["e1"]],
    "all_17_medals": [every["m0"], every["m1"]],
    "all_17_medals_gain_pct": round(100 * (every["m1"] / every["m0"] - 1)),
    "all_17_entries_gain_pct": round(100 * (every["e1"] / every["e0"] - 1)),
    "all_17_hit_rate": [round(every["r0"], 1), round(every["r1"], 1)],
    "finland_1948_medals_in_table": int(table[1948, "FIN"] + (art[art.year == 1948].noc == "FIN").sum()),
    "finland_1948_art_medals": int((art[art.year == 1948].noc == "FIN").sum()),
    "host_by_host_without_1988": [
        round(core[core.year != 1988][k].sum()) for k in ("from_entries", "from_rate")
    ],
    "hosts_gaining_more_from_hit_rate": int((core.from_rate > core.from_entries).sum()),
    "hosts_with_more_entries": int((core.e1 > core.e0).sum()),
    "hosts_with_lower_hit_rate": int((core.r1 < core.r0).sum()),
    "same_events_hit_rate_before": rate(both.m0, both.e0),
    "same_events_hit_rate_home": rate(both.m1, both.e1),
    "same_events_hit_rate_before_without_china": rate(not_china.m0, not_china.e0),
    "same_events_hit_rate_home_without_china": rate(not_china.m1, not_china.e1),
    "added_event_entries": int(both.new_e.sum()),
    "added_event_hit_rate": rate(both.new_m, both.new_e),
    "missing_noc_pct_2020_2024": round(100 * raw[raw.year >= 2020].noc.isna().mean()),
    "by_host": {f"{r['name']} {r['year']}": summary(r) for r in hosts.to_dict("records")},
    "rough_check": {str(y): summary(s) for y, s in recent.items()},
}
(OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- layout, in pixels, y downwards
WIDTH, HEIGHT = 1400, 905
PX_ENTRY, PX_RATE = 0.33, 6.0  # one scale for all 17 small blocks
BIG_ENTRY, BIG_RATE = 348 / total["e1"], 17.0
GRID_X, COL = 484, 188
boxes, lines, texts = [], [], []


def box(x0, x1, y0, y1, kind):
    boxes.append({"x": x0, "x2": x1, "y": y0, "y2": y1, "kind": kind})


def line(x0, y0, x1, y1, kind="grid"):
    lines.append({"x": x0, "x2": x1, "y": y0, "y2": y1, "kind": kind})


def say(x, y, text, size=12, color=ss.SLATE, bold=False, align="left"):
    texts.append(
        {"x": x, "y": y, "text": text, "size": size, "color": color, "bold": bold, "align": align}
    )


def block(s, x, base, px_entry, px_rate):
    """Previous Games in grey, extra entries in blue, higher rate in mint, lost rate dashed."""
    xe0, xe1 = x + s["e0"] * px_entry, x + s["e1"] * px_entry
    y0, y1 = base - s["r0"] * px_rate, base - s["r1"] * px_rate
    solid = max(y0, y1)  # the lower of the two heights
    box(x, xe1, base, min(y0, y1), "under")  # white, so no gridline shows through the block
    box(x, xe0, base, solid, "before")
    box(xe0, xe1, base, solid, "entries")
    box(x, xe1, y0, y1, "gain" if y1 < y0 else "loss")
    box(x, xe0, base, y0, "outline")


# Hero: all 15 hosts together
hx, hbase = 44, 332
hx0, hx1 = hx + total["e0"] * BIG_ENTRY, hx + total["e1"] * BIG_ENTRY
htop0, htop1 = hbase - total["r0"] * BIG_RATE, hbase - total["r1"] * BIG_RATE
from_entries, from_rate = whole(total)
say(0, 10, f"{len(core)} hosts, boycotted Games excluded", 18, ss.INK, True)
say(0, 32, f"{total['m0']} medals at the previous Games, {total['m1']} at home", 14)
say(0, 62, "Block area = medals", 13, ss.INK, True)
say(0, 80, "Height = hit rate, medals per 100 entries")
line(hx, hbase, hx1 + 6, hbase, "axis")
block(total, hx, hbase, BIG_ENTRY, BIG_RATE)
say((hx + hx0) / 2, 214, "Previous Games", 15, ss.INK, True, "center")
say((hx + hx0) / 2, 234, f"{total['m0']} medals", 14, ss.INK, False, "center")
say((hx0 + hx1) / 2, 206, signed(from_entries), 20, ss.WHITE, True, "center")
say((hx0 + hx1) / 2, 228, "medals from", 13, ss.WHITE, False, "center")
say((hx0 + hx1) / 2, 244, "more entries", 13, ss.WHITE, False, "center")
say(hx1, htop0 - 14, f"{signed(from_rate)} medals: lower hit rate", 13, ss.INK, True, "right")
say(hx - 7, htop0 + 1, f"{total['r0']:.1f}", 13, ss.INK, True, "right")
say(hx1 + 7, htop1 + 1, f"{total['r1']:.1f}", 13, ss.INK, True)
say(hx - 7, hbase - 1, "0", 12, ss.SLATE, False, "right")
for x, value in ((hx0, total["e0"]), (hx1, total["e1"])):
    line(x, hbase, x, hbase + 6, "axis")
    say(x, hbase + 16, f"{value:,}", 13, ss.INK, True, "center")
say(hx, hbase + 16, "0")
say(hx, hbase + 36, "Width = entries (athletes, or teams in team events)")


def small(s, x, base, top):
    say(x, top, f"{s['name']} {s['year']}", 14, ss.INK, True)
    say(x, top + 18, f"{s['m0']} \N{RIGHTWARDS ARROW} {s['m1']} medals", 13)
    say(x, top + 35, f"{s['e0']} \N{RIGHTWARDS ARROW} {s['e1']} entries", 13)
    block(s, x, base, PX_ENTRY, PX_RATE)
    gained, by_rate = whole(s)
    say(x, base + 15, f"{signed(gained)} from more entries", 12, ss.BLUE, True)
    say(x, base + 31, f"{signed(by_rate)} from hit rate", 12, ss.INK, True)


def rate_grid(x0, x1, base, ticks):
    for tick in ticks:
        y = base - tick * PX_RATE
        line(x0, y, x1, y, "axis" if tick == 0 else "grid")
        say(x0 - 7, y, str(tick), 11, ss.SLATE, False, "right")


# Where the hit rate moved, under the hero
say(0, 398, "Same events: better. Added events: weaker", 16, ss.INK, True)
say(
    0,
    420,
    "In events entered at both Games, the hit rate rose from "
    f"{facts['same_events_hit_rate_before']} to {facts['same_events_hit_rate_home']}.",
    13,
)
say(
    0,
    439,
    f"The {facts['added_event_entries']:,} entries in other events at home won only "
    f"{facts['added_event_hit_rate']} per 100.",
    13,
)

# The two boycotted Games
say(0, 481, "Excluded: the two boycotted Games", 16, ss.INK, True)
say(0, 502, "With rivals absent, the hit rate itself jumped.", 13)
b_base = HEIGHT - 40
rate_grid(hx, hx + 348, b_base, (0, 10, 20, 30, 40))
for x, s in zip((hx, hx + 188), hosts[hosts.year.isin(BOYCOTTED)].to_dict("records")):
    small(s, x, b_base, 526)

# The other 15 hosts, in three rows by what the hit rate did
ranked = core.sort_values("from_rate").to_dict("records")
rows3 = [ranked[:5], ranked[5:10], ranked[10:]]
lost = [-whole(s)[1] for s in rows3[0]]
flat = [abs(whole(s)[1]) for s in rows3[1]]
rose = [whole(s)[1] for s in rows3[2]]
heads = [
    f"Hit rate fell, costing {min(lost)} to {max(lost)} medals",
    f"Hit rate barely moved, worth {max(flat)} medals or fewer either way",
    f"Hit rate rose, adding {min(rose)} to {max(rose)} medals",
]
for group, head, base in zip(rows3, heads, (223, 532, HEIGHT - 40)):
    tallest = max(21, *(max(s["r0"], s["r1"]) for s in group)) * PX_RATE
    top = base - tallest - 50
    say(GRID_X, top - 28, head, 16, ss.INK, True)
    rate_grid(GRID_X, WIDTH - 12, base, (0, 10, 20))
    for i, s in enumerate(group):
        small(s, GRID_X + COL * i, base, top)

# ---------------------------------------------------------------- chart
x_enc = alt.X("x:Q", scale=alt.Scale(domain=[0, WIDTH], nice=False), axis=None)
y_enc = alt.Y("y:Q", scale=alt.Scale(domain=[HEIGHT, 0], nice=False), axis=None)
blocks, rules, words = pd.DataFrame(boxes), pd.DataFrame(lines), pd.DataFrame(texts)


def rects(kind, **mark):
    return (
        alt.Chart(blocks[blocks.kind == kind])
        .mark_rect(**mark)
        .encode(x=x_enc, x2="x2:Q", y=y_enc, y2="y2:Q")
    )


def rule_layer(kind, color):
    return (
        alt.Chart(rules[rules.kind == kind])
        .mark_rule(color=color, strokeWidth=1)
        .encode(x=x_enc, x2="x2:Q", y=y_enc, y2="y2:Q")
    )


text_layers = [
    alt.Chart(g[["x", "y", "text"]])
    .mark_text(
        align=align,
        baseline="middle",
        fontSize=int(size),
        color=color,
        fontWeight="bold" if bold else "normal",
    )
    .encode(x=x_enc, y=y_enc, text="text:N")
    for (size, color, bold, align), g in words.groupby(["size", "color", "bold", "align"])
]
chart = alt.layer(
    rule_layer("grid", ss.MIST),
    rects("under", color=ss.WHITE),
    rects("before", color=ss.SLATE, opacity=0.35),
    rects("entries", color=ss.BLUE),
    rects("gain", color=ss.MINT),
    rects("loss", filled=False, stroke=ss.INK, strokeWidth=1.2, strokeDash=[3, 2]),
    rects("outline", filled=False, stroke=ss.SLATE, strokeWidth=1),
    rule_layer("axis", ss.SLATE),
    *text_layers,
).properties(width=WIDTH, height=HEIGHT)

f = facts
ss.enable()
chart = ss.finish(
    chart,
    title=(
        f"Summer Olympic hosts win {f['medals_gain_pct']}% more medals at home, "
        f"but they also make {f['entries_gain_pct']}% more entries"
    ),
    subtitle=[
        f"{f['hosts_counted']} Summer Games hosts from 1952 to 2016, at home and at the Games before. "
        "The boycotted Games of 1980 and 1984 are excluded from these totals and shown separately.",
        "Grey: the previous Games. Blue: medals from extra entries, had the hit rate held. "
        "Mint: added by a higher hit rate. Dashed: the part of the grey and blue lost to a lower one.",
    ],
    note=[
        f"With 1980 and 1984 included, medals rise {f['all_17_medals_gain_pct']}%, entries "
        f"{f['all_17_entries_gain_pct']}%, and the hit rate climbs from {f['all_17_hit_rate'][0]} to "
        f"{f['all_17_hit_rate'][1]}. Splitting each of the {f['hosts_counted']} hosts separately and "
        f"adding up gives {signed(f['host_by_host_from_entries'])} medals from entries and "
        f"{signed(f['host_by_host_from_hit_rate'])} from hit rate.",
        "An entry is one athlete in an individual event or one team in a team event. Medals count "
        "once per event; art competitions are left out. Events are matched by name, so a renamed "
        "event counts as another event. The small blocks share one scale.",
        f"United States 1984 is compared with 1976, because it boycotted 1980. Tokyo 2020 and Paris "
        f"2024 are left out because {f['missing_noc_pct_2020_2024']}% of their athlete rows have no "
        "country; a rough repair suggests the hit rate fell in Tokyo and rose in Paris.",
    ],
)
ss.save(chart, OUT)
