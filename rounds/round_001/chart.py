"""Where Summer hosts win: events they already entered versus events added for the home Games."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
HOSTS = {
    1952: ("FIN", "Finland"),
    1956: ("AUS", "Australia"),
    1960: ("ITA", "Italy"),
    1964: ("JPN", "Japan"),
    1968: ("MEX", "Mexico"),
    1972: ("FRG", "West Germany"),
    1976: ("CAN", "Canada"),
    1988: ("KOR", "South Korea"),
    1992: ("ESP", "Spain"),
    1996: ("USA", "United States"),
    2000: ("AUS", "Australia"),
    2004: ("GRE", "Greece"),
    2008: ("CHN", "China"),
    2012: ("GBR", "Great Britain"),
    2016: ("BRA", "Brazil"),
}
HIGH = 5  # squares per column
CELL, INSET, GAP, SPINE = 12, 1.0, 13, 7
PITCH = HIGH * CELL + GAP
LEFT, RIGHT, TOP = -790, 420, -58


def load():
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.season == "Summer") & o.year.between(1948, 2016)]
    keep = ["year", "noc", "event", "medal"]
    return o.loc[o.city != "Stockholm", keep], o.groupby("event").year.min()


def split_entries(o, hosts):
    """Entries in events listed four years earlier, and those in events that were not."""
    rows, unlisted = [], []
    for year, (noc, name) in hosts.items():
        home = o[(o.year == year) & (o.noc == noc)]
        last = o[o.year == year - 4]
        before = last[last.noc == noc]
        won_home = set(home.dropna(subset=["medal"]).event)
        won_before = set(before.dropna(subset=["medal"]).event)
        existed, entered = set(last.event), set(before.event)
        for event in sorted(set(home.event)):
            if event not in existed:
                unlisted.append(dict(year=year, event=event, won=event in won_home))
                continue
            rows.append(
                dict(
                    year=year,
                    host=name,
                    side="regular" if event in entered else "added",
                    event=event,
                    won=event in won_home,
                    won_before=event in won_before,
                )
            )
    return pd.DataFrame(rows), pd.DataFrame(unlisted)


def layout(cells):
    """Pack squares outward from the spine, medal events first, five to a column."""
    cells = cells.sort_values(["year", "side", "won", "event"], ascending=[True, True, False, True])
    k = cells.groupby(["year", "side"]).cumcount()
    row = cells.year.map({y: i for i, y in enumerate(HOSTS)})
    col = k // HIGH
    x = (SPINE + col * CELL).where(cells.side == "added", -SPINE - (col + 1) * CELL)
    y = row * PITCH + (k % HIGH) * CELL
    return cells.assign(x=x + INSET, x2=x + CELL - INSET, y=y + INSET, y2=y + CELL - INSET, row=row)


def main():
    ss.enable()
    entries, first_held = load()
    raw, unlisted = split_entries(entries, HOSTS)
    with_1980 = split_entries(entries, HOSTS | {1980: ("URS", "Soviet Union")})[0]
    added_1980 = with_1980[with_1980.side == "added"].won
    cells = layout(raw)
    t = cells.groupby(["year", "host", "row", "side"]).won.agg(["size", "sum"]).unstack("side")
    t.columns = [f"{side}_{'n' if stat == 'size' else 'won'}" for stat, side in t.columns]
    t = t.reset_index()
    n = len(t)
    tot = t[["regular_n", "regular_won", "added_n", "added_won"]].sum()
    facts = {
        "hosts": n,
        **{k: int(v) for k, v in tot.items()},
        "added_per_host": round(tot.added_n / n, 1),
        "added_won_per_host": round(tot.added_won / n, 1),
        "added_win_pct": round(100 * tot.added_won / tot.added_n, 1),
        "regular_win_pct": round(100 * tot.regular_won / tot.regular_n, 1),
        "regular_won_previous_games": int(raw[raw.side == "regular"].won_before.sum()),
        "regular_win_pct_previous_games": round(
            100 * raw[raw.side == "regular"].won_before.mean(), 1
        ),
        "unlisted_n": len(unlisted),
        "unlisted_won": int(unlisted.won.sum()),
        "unlisted_win_pct": round(100 * unlisted.won.mean(), 1),
        "unlisted_held_earlier_since_1948": int(
            (unlisted.event.map(first_held) < unlisted.year).sum()
        ),
        "added_n_with_1980": len(added_1980),
        "added_won_with_1980": int(added_1980.sum()),
        "added_win_pct_with_1980": round(100 * added_1980.mean(), 1),
        "hosts_with_added_win_rate_below_regular": int(
            (t.added_won / t.added_n < t.regular_won / t.regular_n).sum()
        ),
        "by_host": t.drop(columns="row").to_dict("records"),
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print({k: v for k, v in facts.items() if k != "by_host"})
    print(t.to_string())

    height = n * PITCH - GAP
    sx = alt.Scale(domain=[LEFT, RIGHT], nice=False, zero=False)
    sy = alt.Scale(domain=[height, TOP], nice=False, zero=False)

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=None)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=None)

    def text(df, **mark):
        return alt.Chart(df).mark_text(**mark).encode(x=ex("x"), y=ey("y"), text="t:N")

    base = alt.Chart(cells).encode(x=ex("x"), x2="x2", y=ey("y"), y2="y2")
    empty = base.transform_filter("!datum.won").mark_rect(color=ss.SLATE, opacity=0.24)
    won = base.transform_filter("datum.won").mark_rect(color=ss.BLUE)
    spine = (
        alt.Chart(pd.DataFrame({"x": [0], "y": [TOP], "y2": [height]}))
        .mark_rule(color=ss.INK, strokeWidth=1.5)
        .encode(x=ex("x"), y=ey("y"), y2="y2")
    )

    mid = t.row * PITCH + HIGH * CELL / 2
    names = pd.DataFrame({"x": LEFT, "y": mid - 9, "t": t.host})
    years = pd.DataFrame({"x": LEFT, "y": mid + 10, "t": t.year.astype(str)})
    reg_x = -SPINE - ((t.regular_n + HIGH - 1) // HIGH) * CELL - 10
    add_x = SPINE + ((t.added_n + HIGH - 1) // HIGH) * CELL + 10
    reg = pd.DataFrame(
        {"x": reg_x, "y": mid, "t": [f"{a} of {b}" for a, b in zip(t.regular_won, t.regular_n)]}
    )
    add = pd.DataFrame(
        {"x": add_x, "y": mid, "t": [f"{a} of {b}" for a, b in zip(t.added_won, t.added_n)]}
    )
    f = facts
    heads = [
        (-14, -44, "Already entered at the previous Games", "right", 16, ss.INK, "bold"),
        (
            -14,
            -22,
            f"Medal in {f['regular_won']:,} of {f['regular_n']:,} events ({f['regular_win_pct']:.0f}%)",
            "right",
            14,
            ss.BLUE,
            "bold",
        ),
        (14, -44, "Added for the home Games", "left", 16, ss.INK, "bold"),
        (
            14,
            -22,
            f"Medal in {f['added_won']:,} of {f['added_n']:,} events ({f['added_win_pct']:.0f}%)",
            "left",
            14,
            ss.BLUE,
            "bold",
        ),
    ]
    head_layers = [
        text(
            pd.DataFrame({"x": [x], "y": [y], "t": [s]}),
            align=al,
            fontSize=size,
            color=c,
            fontWeight=w,
        )
        for x, y, s, al, size, c, w in heads
    ]
    chart = alt.layer(
        empty,
        won,
        spine,
        text(names, align="left", fontSize=14, fontWeight="bold"),
        text(years, align="left", fontSize=13, color=ss.SLATE),
        text(reg, align="right", fontSize=13, color=ss.SLATE),
        text(add, align="left", fontSize=13, fontWeight="bold"),
        *head_layers,
    ).properties(width=RIGHT - LEFT, height=height - TOP)
    chart = ss.finish(
        chart,
        title=(
            f"On average, Olympic hosts add {f['added_per_host']:.0f} events they skipped last time "
            f"and medal in just {f['added_won_per_host']:.0f}"
        ),
        subtitle=[
            f"Events entered by {n} Summer hosts, 1952-2016. One square is one event: "
            "blue if the host won at least one medal in it, grey if not.",
            "Left, events the host had also entered four years earlier. Right, events that were on "
            "the programme four years earlier but the host had skipped.",
        ],
        note=[
            f"Left out: {f['unlisted_n']} entries in events not listed under the same name four "
            f"years earlier. Hosts won a medal in {f['unlisted_won']} of them "
            f"({f['unlisted_win_pct']:.0f}%).",
            "1980 is omitted because the United States, West Germany and Japan boycotted, which "
            "eased the way to medals for the host, the Soviet Union.",
            "1984 is omitted because the host, the United States, did not compete in 1980, so there "
            "is nothing to compare. The 1956 equestrian events, held in Stockholm, are excluded.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
