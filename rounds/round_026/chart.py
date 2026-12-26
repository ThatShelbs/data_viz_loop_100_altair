"""Which sports supply the extra medals that Summer hosts win at home, as a bullet chart."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
HOSTS = {
    1952: "FIN",
    1956: "AUS",
    1960: "ITA",
    1964: "JPN",
    1968: "MEX",
    1972: "FRG",
    1976: "CAN",
    1988: "KOR",
    1992: "ESP",
    1996: "USA",
    2000: "AUS",
    2004: "GRE",
    2008: "CHN",
    2012: "GBR",
    2016: "BRA",
}
NO_AFTER = {1976, 2016}  # Canada boycotted 1980; event data stops being comparable after 2016
NAMES = {"Athletics": "Track and field", "Hockey": "Field hockey"}
NAMED = 12
WIDTH, ROW = 900, 42
XMAX = 30


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(1948, 2016)]
    return o[(o.sport != "Art Competitions") & (o.city != "Stockholm")]


def host_table(medals):
    """One row per host and sport: medals won at home, and the haul normal for that nation."""
    rows = []
    for sport, q in medals.groupby("sport"):
        for year, noc in HOSTS.items():
            home, before, after = (q[q.year == year + d] for d in (0, -4, 4))
            if home.empty or before.empty:
                continue
            shares = [(before.noc == noc).mean()]
            if len(after) and year not in NO_AFTER:
                shares.append((after.noc == noc).mean())
            rows.append(
                dict(
                    sport=sport,
                    year=year,
                    medals=len(home),
                    home=(home.noc == noc).sum(),
                    normal=np.mean(shares) * len(home),
                    before=shares[0] * len(home),
                )
            )
    return pd.DataFrame(rows)


def boxing_entries(o):
    b = o[o.sport == "Boxing"].drop_duplicates(["id", "year", "event"])
    out = {}
    for label, shift in (("before", -4), ("home", 0), ("after", 4)):
        parts = [b[(b.year == y + shift) & (b.noc == n)] for y, n in HOSTS.items()]
        won = pd.concat(parts).medal.notna()
        out[f"boxers_{label}"] = int(len(won))
        out[f"boxers_{label}_medals"] = int(won.sum())
        out[f"boxers_{label}_pct"] = round(100 * won.mean(), 1)
        out[f"boxers_{label}_hosts"] = sum(len(p) > 0 for p in parts)
        if label == "before":
            out["boxers_before_from_1984"] = len(parts[list(HOSTS).index(1988)])
    return out


def bootstrap(d):
    """Resample the 15 hosts: boxing's gain, and its share of the gain against its medal share."""
    gain = d.assign(g=d.home - d.normal).pivot_table(index="year", columns="sport", values="g")
    medals = d.pivot_table(index="year", columns="sport", values="medals")
    gain, medals = gain.fillna(0), medals.fillna(0)
    draw = np.random.default_rng(26).integers(0, len(gain), (10_000, len(gain)))
    g, m = gain.to_numpy()[draw].sum(1), medals.to_numpy()[draw].sum(1)
    k = gain.columns.get_loc("Boxing")
    lo, hi = np.percentile(g[:, k], [2.5, 97.5])
    above = g[:, k] / g.sum(1) > m[:, k] / m.sum(1)
    return {
        "boxing_gain_ci95": [round(lo, 1), round(hi, 1)],
        "boxing_share_of_gain_above_medal_share_pct_of_draws": round(100 * above.mean(), 1),
        "boxing_largest_gain_pct_of_draws": round(100 * (g.argmax(1) == k).mean(), 1),
    }


def main():
    ss.enable()
    o = load()
    won = o[o.medal.notna()].drop_duplicates(["year", "noc", "event", "medal"])
    d = host_table(won)
    t = d.groupby("sport")[["medals", "home", "normal", "before"]].sum()
    t["gain"] = t.home - t.normal
    t = t.sort_values("gain", ascending=False)
    total = t.sum()
    t["share_medals"] = 100 * t.medals / total.medals
    t["share_gain"] = 100 * t.gain / total.gain

    top, rest = t.iloc[:NAMED], t.iloc[NAMED:]
    rows = top.rename(index=NAMES).reset_index()
    other = rest.sum().to_frame().T.assign(sport=f"{len(rest)} other sports")
    rows = pd.concat([rows, other], ignore_index=True)
    rows["gap"] = rows.share_gain - rows.share_medals
    rows["row"] = np.arange(len(rows)) + 0.5
    rows["kind"] = np.where(rows.sport == "Boxing", "key", np.where(rows.gap > 0, "up", "down"))
    rows["zero"] = 0
    rows["inside"] = rows[["share_medals", "share_gain"]].min(axis=1)
    rows["y"], rows["y2"] = rows.row - 0.3, rows.row + 0.3
    rows["t"], rows["t2"] = rows.row - 0.42, rows.row + 0.42
    rows["bar_label"] = [f"{v:.0f}%" for v in rows.share_gain]
    rows["tick_label"] = [f"{v:.0f}%" for v in rows.share_medals]
    rows["haul"] = [f"{n:.1f} → {h:.0f}" for n, h in zip(rows.normal, rows.home)]

    box, big = t.loc["Boxing"], t.loc[["Athletics", "Swimming"]].sum()
    no_korea = d[d.year != 1988]
    nk = no_korea.home - no_korea.normal
    facts = {
        "hosts": len(HOSTS),
        "sports": len(t),
        "sports_named": NAMED,
        "sports_other": len(rest),
        "sports_below_normal": int((t.gain < -0.05).sum()),
        "medals_available": int(total.medals),
        "home_medals": int(total.home),
        "normal_medals": round(total.normal, 1),
        "extra_medals": round(total.gain, 1),
        "boxing_home": int(box.home),
        "boxing_normal": round(box.normal, 1),
        "boxing_extra": round(box.gain, 1),
        "boxing_share_of_medals_pct": round(box.share_medals, 1),
        "boxing_share_of_extra_pct": round(box.share_gain, 1),
        "boxing_extra_if_proportional": round(total.gain * box.share_medals / 100, 1),
        "track_swimming_share_of_medals_pct": round(big.share_medals, 1),
        "track_swimming_share_of_extra_pct": round(big.share_gain, 1),
        "boxing_share_of_extra_pct_without_1988": round(
            100 * nk[no_korea.sport == "Boxing"].sum() / nk.sum(), 1
        ),
        "boxing_share_of_extra_pct_against_previous_games_only": round(
            100 * (box.home - box.before) / (total.home - total.before), 1
        ),
        **boxing_entries(o),
        **bootstrap(d),
        "rows": rows[["sport", "normal", "home", "gain", "share_medals", "share_gain", "gap"]]
        .round(1)
        .to_dict("records"),
    }
    (HERE / "facts.json").write_text(
        json.dumps(facts, indent=2, default=float, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(facts, default=float)[:4500])
    f = facts

    n = len(rows)
    height = n * ROW
    sx = alt.Scale(domain=[0, XMAX], nice=False)
    sy = alt.Scale(domain=[n, 0], nice=False)
    axis = alt.Axis(values=[0, 5, 10, 15, 20, 25, 30], labelExpr="datum.value + '%'")
    y = alt.Y("row:Q", scale=sy, axis=None)
    base = alt.Chart(rows).encode(y=y)

    def at(field):
        return alt.X(f"{field}:Q", scale=sx, axis=axis, title="Share of total")

    shade = alt.Color(
        "kind:N",
        scale=ss.fixed({"key": ss.BLUE, "up": ss.BLUE, "down": ss.SLATE}),
        legend=None,
    )
    ends = dict(y=alt.Y("y:Q", scale=sy, axis=None), y2="y2", color=shade)
    bars = base.mark_rect(opacity=0.3).encode(x=at("zero"), x2="inside", **ends)
    past = (
        base.transform_filter("datum.gap > 0")
        .mark_rect()
        .encode(
            x=at("share_medals"),
            x2="share_gain",
            opacity=alt.condition("datum.kind == 'key'", alt.value(1), alt.value(0.65)),
            **ends,
        )
    )
    ticks = base.mark_rule(color=ss.INK, strokeWidth=3.5).encode(
        x=at("share_medals"), y=alt.Y("t:Q", scale=sy, axis=None), y2="t2"
    )

    def words(df, field, xpos, **mark):
        return (
            alt.Chart(df)
            .mark_text(baseline="middle", fontSize=14, **mark)
            .encode(x=xpos, y=y, text=f"{field}:N")
        )

    layers = [bars, past, ticks]
    for part, weight, tone in (
        (rows[rows.kind != "key"], "normal", ss.SLATE),
        (rows[rows.kind == "key"], "bold", ss.INK),
    ):
        style = dict(fontWeight=weight)
        layers += [
            words(part, "sport", alt.value(-16), align="right", color=ss.INK, **style),
            words(part, "haul", alt.value(WIDTH + 130), align="right", color=tone, **style),
            words(part, "tick_label", alt.value(WIDTH + 250), align="right", color=tone, **style),
            words(part, "bar_label", alt.value(WIDTH + 350), align="right", color=tone, **style),
        ]

    def block(lines, xpos, ypos, color=ss.SLATE, size=14, weight="normal", align="left"):
        return (
            alt.Chart(pd.DataFrame({"k": [0]}))
            .mark_text(
                text=lines,
                align=align,
                baseline="top",
                fontSize=size,
                fontWeight=weight,
                color=color,
                lineHeight=20,
            )
            .encode(x=alt.value(xpos), y=alt.value(ypos))
        )

    unit = WIDTH / XMAX
    note_x = 19 * unit
    # White panel so gridlines do not run through the two notes
    layers.append(
        alt.Chart(pd.DataFrame({"k": [0]}))
        .mark_rect(color=ss.WHITE)
        .encode(
            x=alt.value(note_x - 8),
            x2=alt.value(WIDTH - 10),
            y=alt.value(0),
            y2=alt.value(5 * ROW),
        )
    )
    layers += [
        block(
            ["Tick: share of", "all medals"], box.share_medals * unit, -42, ss.INK, align="center"
        ),
        block(
            ["Bar: share of hosts'", "extra medals"],
            box.share_gain * unit,
            -42,
            ss.BLUE,
            14,
            "bold",
            "center",
        ),
        block(["Medals won:", "normal → home"], WIDTH + 130, -42, size=13, align="right"),
        block(["Share of", "all medals"], WIDTH + 250, -42, size=13, align="right"),
        block(["Share of", "extra medals"], WIDTH + 350, -42, size=13, align="right"),
        block("More boxers, winning more often", note_x, 8, ss.BLUE, 17, "bold"),
        block(
            [
                f"Hosts entered {f['boxers_home']} boxers at home, up from",
                f"{f['boxers_before']} four years earlier. {f['boxers_home_pct']:.0f}% won a medal,",
                f"against {f['boxers_before_pct']:.0f}% at the Games before",
                f"and {f['boxers_after_pct']:.0f}% at the Games after.",
            ],
            note_x,
            34,
        ),
        block("The two biggest sports lag", note_x, 3.3 * ROW, ss.INK, 15, "bold"),
        block(
            [
                "Track and field and swimming award",
                f"{f['track_swimming_share_of_medals_pct']:.0f}% of medals but supply "
                f"{f['track_swimming_share_of_extra_pct']:.0f}% of the extra.",
            ],
            note_x,
            3.3 * ROW + 24,
        ),
    ]
    chart = alt.layer(*layers).properties(width=WIDTH, height=height)
    lo, hi = f["boxing_gain_ci95"]
    chart = ss.finish(
        chart,
        title=(
            f"Boxing awards {f['boxing_share_of_medals_pct']:.0f}% of Olympic medals but supplies "
            f"{f['boxing_share_of_extra_pct']:.0f}% of the extra ones hosts win at home"
        ),
        subtitle=[
            f"Extra medals won by {f['hosts']} Summer hosts at their home Games, 1952-2016, "
            "by sport. Blue sports supply more than their share of all medals.",
            "Extra means above normal: the share of each sport's medals the same nation won at the "
            "Games before and after.",
        ],
        note=[
            "A team medal counts once. Normal uses only the Games before for Canada 1976, which "
            "boycotted in 1980, and Brazil 2016, and for sports not held at the Games after.",
            "1980 and 1984 are left out as host Games because of the boycotts, but 1984 still "
            "serves as the Games before for South Korea 1988.",
            "Also left out: sports not held at the Games before, Art Competitions and the 1956 "
            "equestrian events in Stockholm.",
            f"Fifteen hosts is a small sample: the 95% interval for boxing's {f['boxing_extra']} "
            f"extra medals is {lo:.0f} to {hi:.0f}. Its {f['boxing_share_of_medals_pct']:.0f}% "
            f"share of all medals would give about {f['boxing_extra_if_proportional']:.0f}, "
            "which is inside that range,",
            f"so the gap between {f['boxing_share_of_medals_pct']:.0f}% and "
            f"{f['boxing_share_of_extra_pct']:.0f}% is borderline. Boxing's lead over track and "
            "field could also be chance.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
