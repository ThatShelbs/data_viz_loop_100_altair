"""Chain-link diagram: the fewest overlapping careers that join the 1912 and 2016 Olympics."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
START, END = 1912, 2016
PX = 9.4  # pixels per year
X0, X1 = 1898, 2018.5
PAD, PAD_TOP = 1.4, 2.4  # years added at each end of a link so that neighbours can hook
SHOWN = {
    "Athletics": "Track and field",
    "Equestrianism": "Equestrian",
    "Water Polo": "Water polo",
    "Modern Pentathlon": "Modern pentathlon",
}
SAILORS = ["Magnus Konow, Norway", "Paul Elvstrøm, Denmark", "Santiago Lange, Argentina"]


def shortest_chain(rows, forward=True):
    """Fewest athletes joining START to END, neighbours sharing a Games; ties: most Games attended.

    forward=True only lets a career follow one that both began and ended earlier.
    """
    games = rows.groupby("id").year.agg(lambda s: tuple(sorted(set(s))))
    games = games[games.map(len) > 1]
    reached = {START: (0, 0, ())}
    step = 0
    while END not in reached:
        step += 1
        new = {}
        for i, years in games.items():
            for y in years:
                if y not in reached or reached[y][0] != step - 1:
                    continue
                before = games[reached[y][2][-1]] if reached[y][2] else (0,)
                if forward and (years[0] <= before[0] or years[-1] <= before[-1]):
                    continue
                total, chain = reached[y][1] + len(years), (*reached[y][2], i)
                for z in years:
                    if z in reached:
                        continue
                    if z not in new or (-total, chain) < (-new[z][1], new[z][2]):
                        new[z] = (step, total, chain)
        if not new:
            return None
        reached.update(new)
    return [(i, games[i]) for i in reached[END][2]]


df = pd.read_parquet("data/olympics.parquet")
df = df[(df.season == "Summer") & (df.year <= END) & (df.year != 1906)]
df = df[df.sport != "Art Competitions"]
in_both = sorted(set(df[df.year == START].sport) & set(df[df.year == END].sport))
chains, stats, no_chain = {}, [], []
for sport in in_both:
    d = df[df.sport == sport]
    chain = shortest_chain(d)
    if chain is None:
        no_chain.append(sport)
        continue
    assert len(chain) == len(shortest_chain(d, forward=False)), sport
    chains[sport] = chain
    span = d.groupby("id").year.agg(lambda s: s.max() - s.min())
    stats.append(
        {
            "sport": sport,
            "links": len(chain),
            "athletes": len(span),
            "careers_20_plus": int((span >= 20).sum()),
            "per_1000": round(float((span >= 20).mean() * 1000), 1),
        }
    )
stats = pd.DataFrame(stats).sort_values(["links", "per_1000"], ascending=[True, False])
stats["y"] = [92] + [252 + 45 * k for k in range(len(stats) - 1)]
stats["label"] = stats.sport.replace(SHOWN)
last = stats.sport.iloc[-1]


def oval(a, b, y, r):
    """Outline of a link from year a to year b, half-height r pixels."""
    t = np.linspace(-np.pi / 2, np.pi / 2, 25)
    xs = np.r_[b + (r * np.cos(t) - r) / PX, a + (r - r * np.cos(t)) / PX]
    return xs, np.r_[y + r * np.sin(t), y - r * np.sin(t)]


tall, small, casing, patch, dots = [], [], [], [], []
for s in stats.itertuples():
    hero = s.sport == "Sailing"
    big, little = (36, 21) if hero else (15, 8.5)
    pad = PAD_TOP if hero else PAD
    colour = "hero" if hero else "last" if s.sport == last else "rest"
    links = chains[s.sport]
    for k, (_, years) in enumerate(links):
        a, b = years[0] - pad, years[-1] + pad
        key = f"{s.sport}{k}"
        xs, ys = oval(a, b, s.y, little if k % 2 else big)
        out = small if k % 2 else tall
        out += [
            {"key": key, "o": o, "x": x, "y": y, "c": colour}
            for o, (x, y) in enumerate(zip(xs, ys))
        ]
        if hero:
            dots += [{"x": y, "y": s.y, "c": colour} for y in years]
        if k % 2:
            continue
        # Where a neighbour passes through a tall link, bring the upper part of its end forward.
        mid = np.arcsin(little / big)
        for side, exists in ((1, k < len(links) - 1), (-1, k > 0)):
            if not exists:
                continue
            for out, lo, hi in ((casing, 0.24, 0.62), (patch, 0.40, 0.80)):
                t = np.linspace(mid - lo, min(mid + hi, np.pi / 2), 13)
                edge = b if side == 1 else a
                for o, v in enumerate(t):
                    out.append(
                        {
                            "key": f"{key}{side}",
                            "o": o,
                            "x": edge + side * big * (np.cos(v) - 1) / PX,
                            "y": s.y - big * np.sin(v),
                            "c": colour,
                        }
                    )

H = int(stats.y.max() + 30)
xscale = alt.Scale(domain=[X0, X1], zero=False, nice=False)
yscale = alt.Scale(domain=[H, 0], nice=False)
X = alt.X("x:Q", scale=xscale, axis=None)
Y = alt.Y("y:Q", scale=yscale, axis=None)
colours = alt.Color(
    "c:N",
    scale=alt.Scale(domain=["hero", "last", "rest"], range=[ss.BLUE, ss.INK, ss.SLATE]),
    legend=None,
)


def lines(data, hero, width, white=False, closed=True):
    d = pd.DataFrame(data)
    d = d[(d.c == "hero") == hero]
    m = alt.Chart(d).mark_line(
        strokeWidth=width,
        interpolate="linear-closed" if closed else "linear",
        strokeCap="butt",
        strokeJoin="round",
        **({"color": ss.WHITE} if white else {}),
    )
    enc = {"x": X, "y": Y, "order": "o:Q", "detail": "key:N"}
    return m.encode(**enc) if white else m.encode(**enc, color=colours)


def text(rows, size=13, colour=ss.SLATE, weight="normal", align="left"):
    return (
        alt.Chart(pd.DataFrame(rows, columns=["x", "y", "t"]))
        .mark_text(
            align=align,
            baseline="middle",
            fontSize=size,
            color=colour,
            fontWeight=weight,
            clip=False,
        )
        .encode(x=X, y=Y, text="t:N")
    )


layers = []
grid_years = [1912, 1936, 1948, 1964, 1988, 2016]
grid = pd.DataFrame({"x": grid_years, "y": 212, "y2": H - 6})
layers.append(alt.Chart(grid).mark_rule(color=ss.MIST).encode(x=X, y=Y, y2="y2:Q"))
layers.append(text([(y, 200, str(y)) for y in grid_years], 12, align="center"))
for hero, w, gap in ((True, 9, 15), (False, 4, 7)):
    layers += [
        lines(tall, hero, w),
        lines(small, hero, gap, white=True),
        lines(small, hero, w),
        lines(casing, hero, gap, white=True, closed=False),
        lines(patch, hero, w, closed=False),
    ]
layers.append(
    alt.Chart(pd.DataFrame(dots).drop_duplicates())
    .mark_circle(size=46, color=ss.INK)
    .encode(x=X, y=Y)
)

sail = [years for _, years in chains["Sailing"]]
ids = [i for i, _ in chains["Sailing"]]
ages = df[df.id.isin(ids)].groupby(["id", "year"]).age.first()
names, spans = [], []
for name, i, years in zip(SAILORS, ids, sail):
    centre = (years[0] + years[-1]) / 2
    names.append((centre, 18, name))
    spans.append(
        (
            centre,
            38,
            f"{years[0]} to {years[-1]}, aged {ages[i, years[0]]:.0f} to {ages[i, years[-1]]:.0f}",
        )
    )
shared = [(sail[0][-1], "London 1948"), (sail[1][-1], "Seoul 1988")]
layers += [
    text(names, 15, ss.INK, "bold", "center"),
    text(spans, 13, align="center"),
    text([(x, 146, t) for x, t in shared], 13, ss.BLUE, "bold", "center"),
    text([(x, 163, "both sailed here") for x, _ in shared], 12, align="center"),
]

LEFT, NUM, RATE = X0 - 15.5, X1 + 5, X1 + 17
top, rest = stats.iloc[:1], stats.iloc[1:]
layers += [
    text([(LEFT, r.y, r.label) for r in top.itertuples()], 20, ss.BLUE, "bold"),
    text([(NUM, r.y, str(r.links)) for r in top.itertuples()], 40, ss.BLUE, "bold", "center"),
    text([(LEFT, r.y, r.label) for r in rest.itertuples() if r.sport != last], 14, ss.INK),
    text([(LEFT, r.y, r.label) for r in rest.itertuples() if r.sport == last], 14, ss.INK, "bold"),
    text([(NUM, r.y, str(r.links)) for r in rest.itertuples()], 18, ss.INK, "bold", "center"),
    text([(RATE, r.y, f"{r.per_1000:.1f}") for r in stats.itertuples()], 14, align="center"),
    text([(NUM, 2, "Athletes"), (NUM, 18, "needed")], 12, ss.INK, "bold", "center"),
    text(
        [(RATE, 2, "Careers of 20+"), (RATE, 18, "years, per"), (RATE, 34, "1,000 athletes")],
        12,
        align="center",
    ),
]

facts = {
    "sailors_needed": int(top.links.iloc[0]),
    "pentathletes_needed": int(stats.links.iloc[-1]),
    "start_year": START,
    "end_year": END,
    "years_bridged": END - START,
    "handovers": {s.label: s.links - 1 for s in stats.itertuples()},
    "years_per_handover": {
        s.label: round((END - START) / (s.links - 1), 1) for s in stats.itertuples()
    },
    "sailing_first_year": int(sail[0][0]),
    "sailing_span_years": int(sail[-1][-1] - sail[0][0]),
    "sailor_careers": {n: [int(y) for y in g] for n, g in zip(SAILORS, sail)},
    "sailor_ages": {
        n: [int(ages[i, g[0]]), int(ages[i, g[-1]])] for n, i, g in zip(SAILORS, ids, sail)
    },
    "sports": stats.drop(columns=["y", "label"]).to_dict("records"),
    "no_chain_possible": no_chain,
    "min_rate_sports_up_to_5": float(stats[stats.links <= 5].per_1000.min()),
    "max_rate_sports_6_plus": float(stats[stats.links >= 6].per_1000.max()),
    "sailors_needed_without_each": [
        len(shortest_chain(df[(df.sport == "Sailing") & (df.id != i)])) for i in ids
    ],
    "chain_first_last": {
        s: [[int(i), int(g[0]), int(g[-1])] for i, g in chains[s]] for s in stats.sport
    },
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False), encoding="utf-8")

ss.enable()
chart = alt.layer(*layers).properties(width=int((X1 - X0) * PX), height=H)
chart = ss.finish(
    chart,
    title=[
        f"Three sailors link the Olympics of {START} to {END};",
        f"modern pentathlon needs {facts['pentathletes_needed']} athletes",
    ],
    subtitle=[
        "Each link is one athlete's Olympic career, from first Games to last. Two links hook together where both athletes competed at the same Games.",
        "Each chain uses the fewest athletes who can join 1912 to 2016 in that sport. Dots mark the Games each sailor competed in.",
        "Chains are short where long careers are common: the four shortest are in the four sports where careers of 20 years or more are most common.",
    ],
    note=[
        "Sports on the programme in both 1912 and 2016. Tennis is left out: it was dropped from 1928 to 1984, too long for any career to bridge.",
        "Links are drawn slightly past the first and last Games so they can hook. Where several shortest chains exist, the one with the most Games attended is shown.",
        "Careers of 20+ years: first to last Games in that sport, all Summer athletes 1896-2016. The 1906 Games are excluded.",
    ],
)
ss.save(chart, HERE)
