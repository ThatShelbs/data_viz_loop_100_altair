"""Radar chart: weight of single-event specialists around the decathlete and the heptathlete."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
FIRST, LAST = 1984, 2016
W, H, CY, PX = 1310, 690, 252, 2.35  # PX: pixels per kilogram, shared by both radars
SIDES = {
    "decathlon": dict(
        prefix="Athletics Men's ",
        combined="Decathlon",
        cx=345,
        color=ss.BLUE,
        events={
            "100 metres": "100 m",
            "Long Jump": "Long jump",
            "Shot Put": "Shot put",
            "High Jump": "High jump",
            "400 metres": "400 m",
            "110 metres Hurdles": "110 m hurdles",
            "Discus Throw": "Discus",
            "Pole Vault": "Pole vault",
            "Javelin Throw": "Javelin",
            "1,500 metres": "1,500 m",
        },
    ),
    "heptathlon": dict(
        prefix="Athletics Women's ",
        combined="Heptathlon",
        cx=990,
        color=ss.PINE,
        events={
            "100 metres Hurdles": "100 m hurdles",
            "High Jump": "High jump",
            "Shot Put": "Shot put",
            "200 metres": "200 m",
            "Long Jump": "Long jump",
            "Javelin Throw": "Javelin",
            "800 metres": "800 m",
        },
    ),
}


def weights(ath, side):
    """One weight per athlete: the combined event, then each event without combined athletes."""
    both = ath[ath.event == side["prefix"] + side["combined"]]
    keys = set(zip(both.id, both.games))
    rest = ath[[k not in keys for k in zip(ath.id, ath.games)]]

    def pick(d, event):
        d = d[d.event == side["prefix"] + event]
        w = d.dropna(subset=["weight"]).drop_duplicates("id").weight.to_numpy()
        return w, d.id.nunique()

    return pick(both, side["combined"]), {e: pick(rest, e) for e in side["events"]}


def compute():
    o = pd.read_parquet("data/olympics.parquet")
    a = o[(o.sport == "Athletics") & (o.season == "Summer") & o.year.between(FIRST, LAST)]
    a = a.sort_values(["year", "id"], kind="stable")
    rng = np.random.default_rng(56)
    facts, known, total = {}, 0, 0
    for name, side in SIDES.items():
        (cw, cn), spec = weights(a, side)
        mean = float(cw.mean())
        avg = float(np.mean([w.mean() for w, _ in spec.values()]))
        draws = [
            rng.choice(cw, len(cw)).mean()
            - np.mean([rng.choice(w, len(w)).mean() for w, _ in spec.values()])
            for _ in range(2000)
        ]
        by_games, near_games = {}, {}
        for y, g in a.groupby("year"):
            (c, _), s = weights(g, side)
            means = {e: w.mean() for e, (w, _) in s.items()}
            by_games[int(y)] = round(float(c.mean() - np.mean(list(means.values()))), 1)
            close = min(means, key=lambda e: abs(means[e] - c.mean()))
            near_games[int(y)] = dict(
                event=side["events"][close], gap=round(float(means[close] - c.mean()), 1)
            )
        rows = [
            dict(
                event=side["events"][e],
                kg=round(float(w.mean()), 2),
                gap=round(float(w.mean() - mean), 2),
                athletes=len(w),
            )
            for e, (w, _) in spec.items()
        ]
        known += len(cw) + sum(len(w) for w, _ in spec.values())
        total += cn + sum(n for _, n in spec.values())
        near = min(rows, key=lambda r: abs(r["gap"]))
        heavier = [r["gap"] for r in rows if r["gap"] > 0]
        lighter = [-r["gap"] for r in rows if r["gap"] < 0]
        tight = min(near_games, key=lambda y: abs(near_games[y]["gap"]))
        facts[name] = dict(
            combined_kg=round(mean, 1),
            combined_athletes=len(cw),
            specialists_mean_kg=round(avg, 1),
            difference_kg=round(mean - avg, 1),
            difference_ci95=[round(float(v), 1) for v in np.percentile(draws, [2.5, 97.5])],
            difference_by_games=by_games,
            largest_gap_any_games=max(abs(v) for v in by_games.values()),
            nearest_event=near["event"],
            nearest_gap_kg=abs(near["gap"]),
            nearest_gap_rounded_kg=round(abs(near["gap"])),
            nearest_by_games=near_games,
            games=len(near_games),
            games_with_smaller_nearest_gap=sum(
                abs(v["gap"]) < abs(near["gap"]) for v in near_games.values()
            ),
            smallest_nearest_gap_kg=abs(near_games[tight]["gap"]),
            smallest_nearest_gap_games=tight,
            smallest_nearest_gap_event=near_games[tight]["event"],
            heavier_events=len(heavier),
            heavier_range_kg=[round(min(heavier)), round(max(heavier))],
            lighter_events=len(lighter),
            lighter_range_kg=[round(min(lighter)), round(max(lighter))],
            events=rows,
        )
    facts["weight_coverage_pct"] = round(100 * known / total, 1)
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    return facts


def at(d):
    return alt.Chart(d).encode(
        x=alt.X("x:Q", scale=alt.Scale(domain=[0, W], nice=False), axis=None),
        y=alt.Y("y:Q", scale=alt.Scale(domain=[H, 0], nice=False), axis=None),
    )


def polar(cx, deg, kg):
    t = np.radians(deg)
    return cx + PX * kg * np.sin(t), CY - PX * kg * np.cos(t)


def ring(cx, kg):
    x, y = polar(cx, np.linspace(0, 360, 181), kg)
    return pd.DataFrame(dict(x=x, y=y, i=range(181)))


def main():
    ss.enable()
    facts = compute()
    rings, layers, texts = [], [], []

    def put(x, y, t, px=13, weight="normal", color=ss.SLATE, align="left"):
        texts.append(dict(x=x, y=y, t=t, px=px, weight=weight, color=color, align=align))

    for name, side in SIDES.items():
        f, cx, color = facts[name], side["cx"], side["color"]
        ev, n = pd.DataFrame(f["events"]), len(f["events"])
        ev["deg"] = np.arange(n) * 360 / n
        ev["x"], ev["y"] = polar(cx, ev.deg, ev.kg)
        ev["x2"], ev["y2"] = polar(cx, ev.deg, f["combined_kg"])
        ev["x0"], ev["y0"] = cx, CY
        for kg in (50, 100):
            grid = at(ring(cx, kg)).mark_line(color=ss.MIST, strokeWidth=1.3)
            rings.append(grid.encode(order="i:Q"))
            x, y = polar(cx, 180 / n, kg + (6 if kg == 100 else -6))
            put(x, y, f"{kg} kg", 11, align="center")
        disc = ring(cx, f["combined_kg"])
        web = pd.concat([ev, ev.iloc[:1]])[["x", "y"]].assign(i=range(n + 1))
        layers += [
            at(disc)
            .mark_line(filled=True, color=color, fillOpacity=0.12, strokeWidth=0)
            .encode(order="i:Q"),
            at(ev).mark_rule(color=ss.SLATE, opacity=0.3).encode(x2="x0", y2="y0"),
            at(disc).mark_line(color=color, strokeWidth=4).encode(order="i:Q"),
            at(web)
            .mark_line(color=ss.INK, strokeWidth=2.2, strokeJoin="round")
            .encode(order="i:Q"),
            at(ev).mark_circle(color=ss.INK, size=75, opacity=1),
        ]
        put(cx + 22, CY - 1, "0", 11)
        for r in ev.itertuples():
            s, c = np.sin(np.radians(r.deg)), np.cos(np.radians(r.deg))
            x, y = polar(cx, r.deg, max(r.kg, f["combined_kg"]))
            align = "center" if abs(s) < 0.2 else "left" if s > 0 else "right"
            x, y = x + 14 * s, y - (28 if abs(s) < 0.5 else 14) * c
            sign = "+" if r.gap > 0 else "\u2212"
            put(x, y - 9, r.event, 14, "bold", ss.INK, align)
            put(x, y + 9, f"{r.kg:.0f} kg ({sign}{abs(r.gap):.0f})", 13, align=align)
        # Key and result under each radar
        word = {10: "ten", 7: "seven"}[n]
        who = "decathletes" if name == "decathlon" else "heptathletes"
        left, y = cx - 255, 555
        layers.append(
            at(pd.DataFrame([dict(x=left, y=y, x2=left + 26)]))
            .mark_rule(color=color, strokeWidth=4)
            .encode(x2="x2")
        )
        layers.append(
            at(pd.DataFrame([dict(x=left + 270, y=y, x2=left + 296)]))
            .mark_rule(color=ss.INK, strokeWidth=2.2)
            .encode(x2="x2")
        )
        layers.append(
            at(pd.DataFrame([dict(x=left + 283, y=y)])).mark_circle(
                color=ss.INK, size=75, opacity=1
            )
        )
        put(left + 34, y, who.capitalize(), 15, "bold", color)
        put(left + 304, y, "Specialists in each event", 15, "bold", ss.INK)
        put(left, y + 36, f"{f['combined_kg']} kg", 32, "bold", color)
        put(left + 270, y + 36, f"{f['specialists_mean_kg']} kg", 32, "bold", ss.INK)
        sex = "men" if name == "decathlon" else "women"
        for dx, lines in (
            (120, ("average of", f"{f['combined_athletes']} {sex}")),
            (390, (f"average of the {word}", "event averages")),
        ):
            for i, line in enumerate(lines):
                put(left + dx, y + 29 + 17 * i, line, 13)
        hv, lt = f["heavier_range_kg"], f["lighter_range_kg"]
        num = {2: "two", 3: "three", 5: "five", 7: "seven"}
        put(
            left,
            y + 78,
            f"The {num[f['heavier_events']]} throwers are {hv[0]} to {hv[1]} kg heavier than {who}.",
            14,
        )
        put(
            left,
            y + 98,
            f"The {num[f['lighter_events']]} runners and jumpers are {lt[0]} to {lt[1]} kg lighter."
            + (" The gaps cancel out." if name == "decathlon" else ""),
            14,
        )
    keys = ["px", "weight", "color", "align"]
    # White halo behind the labels, above the rings only, so no ring runs through text
    halo = [
        at(g)
        .mark_text(
            fontSize=px,
            fontWeight=weight,
            color=ss.WHITE,
            stroke=ss.WHITE,
            strokeWidth=8,
            align=align,
            baseline="middle",
        )
        .encode(text="t:N")
        for (px, weight, align), g in pd.DataFrame(texts).groupby(["px", "weight", "align"])
    ]
    layers = rings + halo + layers
    for (px, weight, color, align), g in pd.DataFrame(texts).groupby(keys):
        layers.append(
            at(g)
            .mark_text(fontSize=px, fontWeight=weight, color=color, align=align, baseline="middle")
            .encode(text="t:N")
        )
    d, h = facts["decathlon"], facts["heptathlon"]
    chart = ss.finish(
        alt.layer(*layers).properties(width=W, height=H),
        title=[
            f"Decathletes weigh {d['combined_kg']} kg, almost exactly the average of ten specialists ({d['specialists_mean_kg']} kg),",
            f"yet even the closest specialists average about {d['nearest_gap_rounded_kg']} kg lighter",
        ],
        subtitle=[
            f"Average body weight of Olympic track and field athletes, {FIRST}-{LAST}. Distance from the centre is weight in kilograms.",
            "Circle: athletes who do every event. Black web: specialists in each single event, clockwise in the order of competition. In brackets: gap to the circle.",
        ],
        note=[
            f"Decathlon: {d['combined_athletes']} men. Heptathlon: {h['combined_athletes']} women. Each specialist average rests on "
            f"{min(r['athletes'] for s in (d, h) for r in s['events'])} to {max(r['athletes'] for s in (d, h) for r in s['events'])} athletes. "
            f"Weight is known for {facts['weight_coverage_pct']:.0f}% of athletes.",
            "Each athlete counts once per event, and each event counts equally in the average. "
            "Anyone also entered in the decathlon or heptathlon at that Games is not a specialist.",
            f"The decathlon match held within {d['largest_gap_any_games']} kg at every Games. "
            f"The {d['nearest_gap_rounded_kg']} kg gap to the closest event is for all Games pooled; it was smaller at "
            f"{d['games_with_smaller_nearest_gap']} of the {d['games']} Games, "
            f"down to {d['smallest_nearest_gap_kg']} kg in {d['smallest_nearest_gap_games']}.",
            f"Starts in {FIRST}, the first Olympic heptathlon. "
            f"Stops at {LAST} because few weights are recorded after that.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
