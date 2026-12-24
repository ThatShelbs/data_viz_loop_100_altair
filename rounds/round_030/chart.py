"""How long would each Summer Games have lasted at the 1932 pace of medal events per day?"""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
# Listed as events in the data, but judged awards rather than contests on the sports programme
AWARDS = ["Art Competitions", "Alpinism", "Aeronautics"]
CELL = 52  # one day, px
PAGE = 412  # left edge to left edge of two months, px
WIDTH, HEIGHT, TOP = 2 * PAGE + 7 * CELL, 520, 76


def games_table():
    """One row per Summer Games, 1932-2024: days, medal events, and days needed at the 1932 pace."""
    e = pd.read_parquet(ROOT / "data" / "editions.parquet")
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    e = e[(e.season == "Summer") & (e.year >= 1932) & e.opening_ceremony.notna()]
    e = e[e.city_english != "Stockholm"].sort_values("year")
    awards = o[o.sport.isin(AWARDS)].groupby("games").event.nunique()
    e = e.assign(
        days=(e.closing_ceremony - e.opening_ceremony).dt.days + 1,
        events=e.medal_events.astype(int) - e.games.map(awards).fillna(0).astype(int),
    )
    e["per_day"] = e.events / e.days
    e["needed"] = e.events / e.per_day.iloc[0]
    e["place"] = e.city_english + " " + e.year.astype(str)
    cols = ["year", "place", "days", "events", "per_day", "needed"]
    cols += ["opening_ceremony", "closing_ceremony"]
    return e[cols].reset_index(drop=True)


def main():
    ss.enable()
    g = games_table()
    a, z = g.iloc[0], g.iloc[-1]
    pace_1936 = g.per_day[g.year == 1936].iloc[0]
    by_year = g.set_index("year")
    listed = by_year.loc[[1968, 1988, 2000, 2020]]  # the Games named in the third text block
    peak = g.loc[g.needed.idxmax()]
    assert peak.year == 2020 and (g.needed - g.days).idxmax() == peak.name
    facts = {
        "games": g.drop(columns=["opening_ceremony", "closing_ceremony"])
        .round(1)
        .to_dict("records"),
        "n_games": len(g),
        "days_1932": a.days,
        "days_2024": z.days,
        "events_1932": a.events,
        "events_2024": z.events,
        "events_ratio": round(z.events / a.events, 1),
        "per_day_1932": round(a.per_day, 1),
        "per_day_2024": round(z.per_day, 1),
        "needed_2024": round(z.needed),
        "extra_days_2024": round(z.needed) - z.days,
        "days_min": g.days.min(),
        "days_max": g.days.max(),
        "needed_2024_at_1936_pace": round(z.events / pace_1936),
        "needed_listed": {p: round(n) for p, n in zip(listed.place, listed.needed, strict=True)},
        "days_listed_min": listed.days.min(),
        "days_listed_max": listed.days.max(),
        "peak_place": peak.place,
        "needed_peak": round(peak.needed),
        "extra_days_peak": round(peak.needed) - peak.days,
    }
    f = facts
    opening, closing = z.opening_ceremony.normalize(), z.closing_ceremony.normalize()
    late_end = opening + pd.Timedelta(days=f["needed_2024"] - 1)
    facts["opening_2024"], facts["closing_2024"] = f"{opening:%Y-%m-%d}", f"{closing:%Y-%m-%d}"
    facts["closing_at_1932_pace"] = f"{late_end:%Y-%m-%d}"
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2, default=int), encoding="utf-8")
    print(json.dumps(facts, default=int))

    cal = pd.DataFrame({"date": pd.date_range("2024-07-01", "2024-09-30")})
    first = cal.date.dt.to_period("M").dt.start_time
    cal["page"] = cal.date.dt.month - 7
    cal["x"] = cal.page * PAGE + cal.date.dt.day_of_week * CELL
    cal["y"] = (cal.date.dt.day - 1 + first.dt.day_of_week) // 7 * CELL
    cal["num"] = cal.date.dt.day.astype(str)
    cal["state"] = "none"
    cal.loc[cal.date.between(opening, late_end), "state"] = "extra"
    cal.loc[cal.date.between(opening, closing), "state"] = "real"
    assert (cal.state == "real").sum() == z.days
    assert (cal.state == "extra").sum() == f["extra_days_2024"]
    cal["x2"], cal["y2"] = cal.x + CELL - 4, cal.y + CELL - 4
    cal["cx"], cal["cy"] = cal.x + (CELL - 4) / 2, cal.y + (CELL - 4) / 2

    sx = alt.Scale(domain=[0, WIDTH], nice=False)
    sy = alt.Scale(domain=[HEIGHT - TOP, -TOP], nice=False)

    def pos(channel, field, scale):
        return channel(field, type="quantitative", scale=scale, axis=None)

    def text(rows, **mark):
        df = pd.DataFrame(rows, columns=["x", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return (
            alt.Chart(df)
            .mark_text(**mark)
            .encode(x=pos(alt.X, "x", sx), y=pos(alt.Y, "y", sy), text="t:N")
        )

    layers = []
    looks = {
        "none": (ss.CLOUD, 1, ss.SLATE, "normal"),
        "extra": (ss.SKY, 0.5, ss.INK, "bold"),
        "real": (ss.BLUE, 1, ss.WHITE, "bold"),
    }
    for state, (fill, opacity, color, weight) in looks.items():
        d = cal[cal.state == state]
        layers.append(
            alt.Chart(d)
            .mark_rect(color=fill, opacity=opacity, cornerRadius=4)
            .encode(x=pos(alt.X, "x", sx), x2="x2", y=pos(alt.Y, "y", sy), y2="y2")
        )
        layers.append(
            text(
                d[["cx", "cy", "num"]].values.tolist(),
                align="center",
                fontSize=17,
                color=color,
                fontWeight=weight,
            )
        )
    months = [
        (p * PAGE, -56, m) for p, m in enumerate(["July 2024", "August 2024", "September 2024"])
    ]
    days = [
        (p * PAGE + i * CELL + (CELL - 4) / 2, -18, d)
        for p in range(3)
        for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ]
    body = {"fontSize": 15, "color": ss.SLATE, "lineHeight": 22, "baseline": "top"}
    head = {"fontSize": 21, "fontWeight": "bold"}
    base = 6 * CELL + 46
    columns = [
        (
            0,
            f"The real Games: {f['days_2024']} days",
            ss.BLUE,
            f"{opening:%B} {opening.day} to {closing:%B} {closing.day}, 2024.\n"
            f"{f['events_2024']} medal events,\n{f['per_day_2024']} a day on average",
        ),
        (
            PAGE,
            f"At the 1932 pace: {f['extra_days_2024']} more days",
            ss.INK,
            f"Closing on {late_end:%B} {late_end.day}.\n"
            f"Los Angeles 1932 decided {f['events_1932']} events\n"
            f"in {f['days_1932']} days, or {f['per_day_1932']} a day",
        ),
        (
            2 * PAGE,
            f"A long rise, peaking at {f['peak_place']}",
            ss.INK,
            f"Days needed at the 1932 pace, not {f['days_listed_min']} or {f['days_listed_max']}:\n"
            f"Mexico City 1968: {by_year.needed[1968]:.0f}. Seoul 1988: {by_year.needed[1988]:.0f}.\n"
            f"Sydney 2000: {by_year.needed[2000]:.0f}. Tokyo 2020: {by_year.needed[2020]:.0f}",
        ),
    ]
    swatches = pd.DataFrame(
        {"x": [0, PAGE], "x2": [20, PAGE + 20], "y": base - 10, "y2": base + 10}
    )
    for i, (fill, opacity) in enumerate([(ss.BLUE, 1), (ss.SKY, 0.5)]):
        layers.append(
            alt.Chart(swatches.iloc[[i]])
            .mark_rect(color=fill, opacity=opacity, cornerRadius=3)
            .encode(x=pos(alt.X, "x", sx), x2="x2", y=pos(alt.Y, "y", sy), y2="y2")
        )
    for i, (x, title, color, lines) in enumerate(columns):
        layers.append(text([(x + (30 if i < 2 else 0), base, title)], **head, color=color))
        layers.append(text([(x, base + 22, lines)], **body))
    chart = alt.layer(
        *layers,
        text(months, fontSize=20, fontWeight="bold"),
        text(days, align="center", fontSize=12, color=ss.SLATE),
    ).properties(width=WIDTH, height=HEIGHT)
    chart = ss.finish(
        chart,
        title=(
            f"At the pace of 1932, the Paris 2024 Olympics would have lasted "
            f"{f['needed_2024']} days, not {f['days_2024']}"
        ),
        subtitle=[
            f"Since 1932 the Summer Games have grown from {f['events_1932']} medal events to "
            f"{f['events_2024']}, but by only one day. The rest was squeezed in.",
            "The calendar shows the days Paris really used, and the days it would have needed at "
            "the 1932 number of medal events per day.",
        ],
        note=[
            f"Days run from opening to closing ceremony, both included. All {f['n_games']} Summer "
            f"Games from 1932 to 2024 lasted {f['days_min']} to {f['days_max']} days. "
            f"At the 1936 pace, Paris would have needed {f['needed_2024_at_1936_pace']}.",
            "Art competitions and the alpinism and aeronautics prizes are not counted as events. "
            "Some sports, such as football, can start before the opening ceremony.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
