"""Filled contour map: medal odds by age relative to rivals and by previous Games."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
X0, X1, W, H = -8, 10, 760, 540
LEVELS = [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8]
BANDWIDTH = 1.25  # years, Gaussian kernel along the age axis
MIN_EXPECTED = 25  # expected medals inside the kernel, below which nothing is drawn


def load() -> pd.DataFrame:
    a = pd.read_parquet("data/olympics.parquet")
    a = a[(a.sport != "Art Competitions") & (a.games != "1906 Summer")].drop_duplicates()
    # Until 1992 both Games fell in one year and the Winter Games came first.
    trips = a.drop_duplicates(["id", "games"]).sort_values(
        ["id", "year", "season"], ascending=[True, True, False]
    )
    trips["prior"] = trips.groupby("id").cumcount()
    d = a[a.year.between(1948, 2016) & a.age.notna()].merge(
        trips[["id", "games", "prior"]], on=["id", "games"]
    )
    d["age"] = d.age.astype(float)
    d["won"] = d.medal.notna().astype(float)
    field = d.groupby(["games", "event"])
    d["gap"] = d.age - field.age.transform("mean")
    d["even"] = field.won.transform("mean")
    d = d[(d.even > 0) & (d.even < 1)].copy()
    d["level"] = d.prior.clip(upper=3).astype(int)
    return d


def ratio(e: pd.DataFrame) -> float:
    return float(e.won.sum() / e.even.sum())


def boot(e: pd.DataFrame, rng) -> list[float]:
    """95% interval, resampling whole competitions (event at one Games)."""
    s = e.groupby(["games", "event"])[["won", "even"]].sum().to_numpy()
    n = len(s)
    r = [(t := s[rng.integers(0, n, n)].sum(axis=0))[0] / t[1] for _ in range(1000)]
    return [round(100 * (v - 1), 1) for v in np.percentile(r, [2.5, 97.5])]


def surface(d: pd.DataFrame, xs: np.ndarray, ys: np.ndarray):
    """Observed / even-share medals, smoothed along x at each level, straight lines along y.

    Also returns the highest level that may be drawn at each x: a strip between two levels
    counts only where both of them hold at least MIN_EXPECTED expected medals.
    """
    rows, lefts, top = [], [], np.zeros(len(xs))
    for k in range(4):
        e = d[d.level == k]
        g = e.assign(c=(e.gap * 10).round() / 10).groupby("c")[["won", "even"]].sum()
        w = np.exp(-0.5 * ((xs[:, None] - g.index.to_numpy()[None, :]) / BANDWIDTH) ** 2)
        won, even = w @ g.won.to_numpy(), w @ g.even.to_numpy()
        first = int(np.argmax(even >= MIN_EXPECTED))
        first += first % 2  # the contour lines use every second column
        assert (even[first:] >= MIN_EXPECTED).all()
        lefts.append(float(xs[first]))
        top[first:] = k
        # Unsupported cells repeat the level below; they are never drawn.
        rows.append(np.where(np.arange(len(xs)) >= first, won / even, rows[-1] if k else 0))
    rows = np.array(rows)
    lo = np.minimum(ys.astype(int), 2)
    t = (ys - lo)[:, None]
    return (1 - t) * rows[lo] + t * rows[lo + 1], top, lefts


def bands(z, xs, ys, top) -> pd.DataFrame:
    """Vertical runs of one colour band per 2 px column, with exact crossings."""
    step, out = xs[1] - xs[0], []
    for i, x in enumerate(xs[:-1]):
        v, cuts = z[:, i], {0.0, float(top[i])}  # the edge only rises to the right
        for lev in LEVELS:
            for j in np.nonzero((v[:-1] < lev) != (v[1:] < lev))[0]:
                y = ys[j] + (lev - v[j]) / (v[j + 1] - v[j]) * (ys[j + 1] - ys[j])
                if y < top[i]:
                    cuts.add(float(y))
        cuts = sorted(cuts)
        for a, b in zip(cuts, cuts[1:]):
            band = int(np.searchsorted(LEVELS, np.interp((a + b) / 2, ys, v)))
            out.append((x, min(x + 1.4 * step, X1), a, b, band))
    return pd.DataFrame(out, columns=["x", "x2", "y", "y2", "band"])


def isolines(z, xs, ys, top) -> pd.DataFrame:
    """Marching squares: short segments of each contour line."""
    out = []
    for lev in LEVELS:
        up = z >= lev
        mixed = up[:-1, :-1].astype(int) + up[1:, :-1] + up[:-1, 1:] + up[1:, 1:]
        for j, i in zip(*np.nonzero((mixed > 0) & (mixed < 4))):
            if ys[j + 1] > top[i] + 1e-9:
                continue
            c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            pts = []
            for (a, b), (p, q) in zip(c, c[1:] + c[:1]):
                if up[a, b] != up[p, q]:
                    t = (lev - z[a, b]) / (z[p, q] - z[a, b])
                    pts.append((xs[b] + t * (xs[q] - xs[b]), ys[a] + t * (ys[p] - ys[a])))
            for m in range(0, len(pts) - 1, 2):
                out.append((*pts[m], *pts[m + 1], lev == 1.0))
    return pd.DataFrame(out, columns=["x", "y", "x2", "y2", "even"])


def main() -> None:
    ss.enable()
    rng = np.random.default_rng(86)
    d = load()
    older, younger = d[d.gap.between(2, 6)], d[d.gap.between(-6, -2)]

    def pct(e):
        return round(100 * (ratio(e) - 1), 1)

    ind = older.assign(gold=(older.medal == "Gold").fillna(False))
    golds = (d.medal == "Gold").fillna(False).groupby([d.games, d.event]).sum()
    solo = ind.set_index(["games", "event"]).index.map(golds) == 1
    ind = ind[solo]
    facts = {
        "entries": len(d),
        "athletes": int(d.id.nunique()),
        "older_all_pct": pct(older),
        "older_all_ci95": boot(older, rng),
        "older_by_previous_games_pct": {str(k): pct(older[older.level == k]) for k in range(4)},
        "older_first_timers_ci95": boot(older[older.level == 0], rng),
        "older_returners_pct": pct(older[older.level > 0]),
        "older_returners_ci95": boot(older[older.level > 0], rng),
        "younger_all_pct": pct(younger),
        "younger_first_timers_pct": pct(younger[younger.level == 0]),
        "younger_first_timers_ci95": boot(younger[younger.level == 0], rng),
        "younger_returners_pct": pct(younger[younger.level > 0]),
        "older_been_before_pct": round(100 * float((older.level > 0).mean()), 1),
        "younger_been_before_pct": round(100 * float((younger.level > 0).mean()), 1),
        "older_first_timer_entries": int((older.level == 0).sum()),
        "older_returner_entries": int((older.level > 0).sum()),
        "older_single_winner_events_pct": {
            "first_timers": pct(ind[ind.level == 0]),
            "returners": pct(ind[ind.level > 0]),
        },
        "older_by_group_pct": {
            name: {"first_timers": pct(e[e.level == 0]), "returners": pct(e[e.level > 0])}
            for name, e in {
                "men": older[older.sex == "M"],
                "women": older[older.sex == "F"],
                "summer": older[older.season == "Summer"],
                "winter": older[older.season == "Winter"],
                "1948-1980": older[older.year <= 1980],
                "1984-2016": older[older.year > 1980],
            }.items()
        },
        "bandwidth_years": BANDWIDTH,
        "min_expected_medals": MIN_EXPECTED,
    }

    xs = np.linspace(X0, X1, W // 2 + 1)
    ys = np.linspace(0, 3, 121)
    z, top, lefts = surface(d, xs, ys)
    facts["left_edge_by_previous_games"] = [round(v, 2) for v in lefts]
    facts["surface_range"] = [round(float(z.min()), 2), round(float(z.max()), 2)]
    facts["first_timers_best_pct"] = round(100 * (float(z[0].max()) - 1), 1)
    facts["first_timers_best_gap_years"] = round(float(xs[int(z[0].argmax())]), 1)
    fill = bands(z, xs, ys, top)
    lines = isolines(z[:, ::2], xs[::2], ys, top[::2])
    colors = [ss.ramp_color(t) for t in (0.92, 0.85, 0.78, 0.68, 0.55, 0.42, 0.3, 0.15)]

    sx = alt.Scale(domain=[X0, X1], nice=False)
    sy = alt.Scale(domain=[0, 3], nice=False)
    xsign = "datum.value == 0 ? 'Same age' : (datum.value > 0 ? '+' : '−') + abs(datum.value)"
    names = "['First Games','Second Games','Third Games','Fourth or later'][datum.value]"
    base_y = alt.Y(
        "y:Q",
        scale=sy,
        axis=alt.Axis(
            values=[0, 1, 2, 3],
            labelExpr=names,
            title=None,
            grid=False,
            labelFontSize=13,
            labelColor=ss.INK,
        ),
    )
    base_x = alt.X(
        "x:Q",
        scale=sx,
        axis=alt.Axis(
            values=list(range(-8, 11, 2)),
            labelExpr=xsign,
            grid=False,
            labelFlush=False,
            ticks=True,
            tickSize=5,
            tickColor=ss.SLATE,
            title="Years younger (−) or older (+) than the average rival in the same event",
            titleFontSize=13,
        ),
    )
    area = (
        alt.Chart(fill)
        .mark_rect(strokeWidth=0)
        .encode(
            x=base_x,
            x2="x2",
            y=base_y,
            y2="y2",
            color=alt.Color(
                "band:O", scale=alt.Scale(domain=list(range(8)), range=colors), legend=None
            ),
        )
    )
    enc = dict(x=alt.X("x:Q", scale=sx), x2="x2", y=alt.Y("y:Q", scale=sy), y2="y2")
    thin = (
        alt.Chart(lines[~lines.even])
        .mark_rule(color=ss.WHITE, strokeWidth=1, strokeCap="round", opacity=0.8)
        .encode(**enc)
    )
    even = (
        alt.Chart(lines[lines.even])
        .mark_rule(color=ss.INK, strokeWidth=3.5, strokeCap="round")
        .encode(**enc)
    )
    fence = (
        alt.Chart(pd.DataFrame({"x": [2, 6]}))
        .mark_rule(color=ss.INK, strokeDash=[5, 4], strokeWidth=1.5)
        .encode(x=alt.X("x:Q", scale=sx))
    )

    def text(x, y, s, **kw):
        return (
            alt.Chart(pd.DataFrame({"x": [x], "y": [y]}))
            .mark_text(text=s, **{"align": "center", "baseline": "middle", **kw})
            .encode(x=alt.X("x:Q", scale=sx), y=alt.Y("y:Q", scale=sy))
        )

    old = facts["older_by_previous_games_pct"]

    def signed(v):
        return f"{'+' if v > 0 else '−'}{abs(v):.0f}%"

    big = {"fontSize": 24, "fontWeight": "bold", "align": "left"}
    labels = [
        text(2.25, 0, signed(old["0"]), dy=-20, color=ss.INK, **big),
        text(2.25, 1, signed(old["1"]), color=ss.INK, **big),
        text(2.25, 2, signed(old["2"]), color=ss.WHITE, **big),
        text(2.25, 3, signed(old["3"]), dy=20, color=ss.WHITE, **big),
        text(4, 3, "2 to 6 years older", dy=-16, color=ss.INK, fontSize=13, fontWeight="bold"),
        text(
            -7.7,
            2.6,
            ["Too few athletes to draw:", "hardly anyone is this young", "and this experienced"],
            align="left",
            color=ss.SLATE,
            fontSize=13,
            lineHeight=18,
        ),
    ]
    plot = alt.layer(area, thin, even, fence, *labels).properties(width=W, height=H)

    key = pd.DataFrame(
        {
            "band": range(8),
            "y": [58 + 24 * (7 - i) for i in range(8)],
            "label": [
                "more than 40% below",
                "20% to 40% below",
                "up to 20% below",
                "up to 20% above",
                "20% to 40% above",
                "40% to 60% above",
                "60% to 80% above",
                "more than 80% above",
            ],
        }
    )
    used = sorted(fill.band.unique())
    key = key[key.band.isin(used)].copy()
    key["y"] -= key.y.min() - 58
    even_y = float(key[key.band == 3].y.iloc[0]) + 22
    py = alt.Y("y:Q", scale=None, axis=None)
    swatch = (
        alt.Chart(key)
        .mark_rect(width=30, height=22)
        .encode(
            x=alt.value(15),
            y=py,
            color=alt.Color(
                "band:O", scale=alt.Scale(domain=list(range(8)), range=colors), legend=None
            ),
        )
    )
    key_text = (
        alt.Chart(key.assign(y=key.y))
        .mark_text(align="left", baseline="middle", color=ss.SLATE, fontSize=13)
        .encode(x=alt.value(42), y=py, text="label:N")
    )

    def side(y, s, **kw):
        opts = {"align": "left", "baseline": "top", "fontSize": 13, "lineHeight": 18, **kw}
        return (
            alt.Chart(pd.DataFrame({"y": [y]}))
            .mark_text(text=s, **opts)
            .encode(x=alt.value(0), y=py)
        )

    head = {"color": ss.INK, "fontWeight": "bold", "fontSize": 14}
    body = {"color": ss.SLATE}
    f = facts
    panel = alt.layer(
        side(0, ["Medals won, compared", "with an even share"], **head),
        swatch,
        key_text,
        alt.Chart(pd.DataFrame({"y": [even_y - 10]}))
        .mark_rule(color=ss.INK, strokeWidth=3.5)
        .encode(x=alt.value(0), x2=alt.value(200), y=py),
        side(even_y - 17, "even share", dx=206, fontWeight="bold", color=ss.INK),
        side(270, "Why older athletes look better", **head),
        side(
            292,
            [
                f"Taken together, athletes 2 to 6 years older win {f['older_all_pct']:.0f}%",
                f"more than their share. But {f['older_been_before_pct']:.0f}% of them have",
                f"been before, against {f['younger_been_before_pct']:.0f}% of those 2 to 6 years",
                "younger.",
            ],
            **body,
        ),
        side(392, "On a debut, no age reaches an even share", **head),
        side(
            414,
            [
                f"First-timers 2 to 6 years older win {-old['0']:.0f}% fewer",
                "medals than their share. Those 2 to 6 years",
                f"younger also win {-f['younger_first_timers_pct']:.0f}% fewer.",
            ],
            **body,
        ),
    ).properties(width=310, height=H)

    chart = alt.hconcat(plot, panel, spacing=40)
    chart = ss.finish(
        chart,
        title=[
            "Older Olympians beat the odds only if they have been before;",
            f"older first-timers win {-old['0']:.0f}% fewer medals than their share",
        ],
        subtitle=[
            "Medal odds by age and experience, Summer and Winter Games 1948-2016. Darker means more medals; "
            "the thick black line is an even share,",
            "what each athlete would win if everyone in the event had the same chance. "
            "Large figures cover athletes 2 to 6 years older than their average rival.",
        ],
        note=[
            f"{f['entries']:,} entries by {f['athletes']:,} athletes with a known age. "
            "Every member of a medal-winning team counts. Art Competitions are excluded.",
            "Rates are smoothed over neighbouring ages; colours between the four labelled levels are "
            "interpolated, and drawn only where the levels on both sides have enough athletes. Stops at 2016 because many athletes have a new id after that.",
            "This is a pattern, not proof that experience wins medals: stronger athletes are also "
            "more likely to be sent again.",
        ],
    )
    ss.save(chart, HERE)
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
