"""How the average body in each men's athletics event moved from the 1960s to 2008-2016."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ERAS = {"then": [1960, 1964, 1968], "now": [2008, 2012, 2016]}
WIDTH, HEIGHT = 1080, 690
X_DOMAIN, Y_DOMAIN = (-3, 8), (-5, 16)
THROWS = ["Shot put", "Discus", "Hammer", "Javelin"]
HERO = "High jump"
# event name in the data: (label, text alignment, dx and dy in px from the arrow tip).
# None: the tip sits inside the crowded middle, so the event is named in a note.
LABELS = {
    "Shot Put": ("Shot put", "left", 11, 0),
    "Discus Throw": ("Discus", "left", 11, 0),
    "Hammer Throw": ("Hammer", "left", 11, 0),
    "Javelin Throw": ("Javelin", "left", 11, 0),
    "High Jump": ("High jump", "left", 11, 0),
    "Pole Vault": ("Pole vault", "left", 11, -3),
    "Triple Jump": ("Triple jump", "left", 2, 22),
    "Long Jump": ("Long jump", "left", 4, -20),
    "Decathlon": ("Decathlon", "left", 11, 0),
    "100 metres": ("100 m", "center", 37, -39),
    "200 metres": ("200 m", "left", 11, -6),
    "400 metres": ("400 m", "left", 11, 4),
    "110 metres Hurdles": ("110 m hurdles", None, 0, 0),
    "400 metres Hurdles": ("400 m hurdles", None, 0, 0),
    "800 metres": ("800 m", None, 0, 0),
    "Marathon": ("Marathon", None, 0, 0),
    "3,000 metres Steeplechase": ("Steeplechase", "left", 11, -4),
    "5,000 metres": ("5,000 m", "right", -11, 13),
    "50 kilometres Walk": ("50 km walk", "left", 11, 7),
    "1,500 metres": ("1,500 m", "right", -11, 16),
    "20 kilometres Walk": ("20 km walk", "left", 11, 6),
    "10,000 metres": ("10,000 m", "right", -11, 0),
}


def changes(sex: str) -> pd.DataFrame:
    """Mean height and weight per event in each era, and the change between eras."""
    d = pd.read_parquet("data/olympics.parquet").drop_duplicates()
    d = d[(d.season == "Summer") & (d.sport == "Athletics") & (d.sex == sex)]
    d = d[~d.event.str.contains("Relay")].drop_duplicates(["id", "games", "event"])
    d = d.assign(event=d.event.str.replace(r"^Athletics (Men|Women)'s ", "", regex=True))
    d["known"] = d.height.notna() & d.weight.notna()
    out = {}
    for era, years in ERAS.items():
        part = d[d.year.isin(years)]
        out[f"coverage_{era}"] = part.groupby("event").known.mean()
        g = part[part.known].groupby("event")
        out[f"n_{era}"] = g.size()
        out[f"height_{era}"] = g.height.mean()
        out[f"weight_{era}"] = g.weight.mean()
        out[f"var_{era}"] = g.weight.var() / g.size()
    t = pd.DataFrame(out).dropna()
    t = t[(t.n_then >= 30) & (t.n_now >= 30)].copy()
    t["dh"] = t.height_now - t.height_then
    t["dw"] = t.weight_now - t.weight_then
    t["dw_margin"] = 1.96 * np.sqrt(t.var_then + t.var_now)
    return t.rename_axis("event").reset_index()


def main() -> None:
    ss.enable()
    t = changes("M")
    women = changes("F").set_index("event")
    t["label"] = t.event.map(lambda e: LABELS[e][0])
    t["group"] = np.where(t.label.isin(THROWS), "throw", "other")
    t.loc[t.label == HERO, "group"] = "hero"

    # Arrowheads: rotate to the arrow's angle on the page and pull back so the tip is the value.
    px_x = WIDTH / (X_DOMAIN[1] - X_DOMAIN[0])
    px_y = HEIGHT / (Y_DOMAIN[1] - Y_DOMAIN[0])
    run, rise = t.dh * px_x, t.dw * px_y
    length = np.hypot(run, rise)
    t["angle"] = np.degrees(np.arctan2(run, rise)) % 360
    back = np.where(t.group == "other", 5, 8)
    t["hx"], t["hy"] = t.dh * (1 - back / length), t.dw * (1 - back / length)
    t["zero"] = 0

    x_scale = alt.Scale(domain=X_DOMAIN, nice=False)
    y_scale = alt.Scale(domain=Y_DOMAIN, nice=False)
    signed = "datum.value > 0 ? '+' + datum.value : datum.value < 0 ? '\u2212' + -datum.value : '0'"

    def x(field):
        axis = alt.Axis(
            values=list(range(-2, 9, 2)),
            title="Change in average height (cm)",
            labelExpr=signed,
            labelFontSize=13,
            titleFontSize=13,
            grid=False,
        )
        return alt.X(f"{field}:Q", scale=x_scale, axis=axis)

    def y(field):
        axis = alt.Axis(
            values=list(range(-4, 17, 4)),
            title="Change in average weight (kg)",
            labelExpr=signed,
            labelFontSize=13,
            titleFontSize=13,
        )
        return alt.Y(f"{field}:Q", scale=y_scale, axis=axis)

    # Weight change that keeps weight / height squared constant for the average 1960s athlete here.
    h0, w0 = t.height_then.mean(), t.weight_then.mean()
    curve = pd.DataFrame({"dh": np.linspace(-2.6, 7.6, 60)})
    curve["dw"] = w0 * ((1 + curve.dh / h0) ** 2 - 1)

    axes = pd.DataFrame({"a": [X_DOMAIN[0], 0], "b": [0, Y_DOMAIN[0]]})
    axes["a2"], axes["b2"] = [X_DOMAIN[1], 0], [0, Y_DOMAIN[1]]
    layers = [
        alt.Chart(axes)
        .mark_rule(color=ss.SLATE, opacity=0.55)
        .encode(x=x("a"), y=y("b"), x2="a2", y2="b2"),
        alt.Chart(curve)
        .mark_line(color=ss.SLATE, strokeDash=[6, 5], strokeWidth=1.5)
        .encode(x=x("dh"), y=y("dw")),
    ]
    styles = {
        "other": dict(color=ss.SLATE, width=1.6, opacity=0.5, head=80, size=13, weight="normal"),
        "throw": dict(color=ss.BLUE, width=3.5, opacity=1, head=230, size=16, weight="bold"),
        "hero": dict(color=ss.INK, width=5, opacity=1, head=300, size=18, weight="bold"),
    }
    for group, s in styles.items():
        part = t[t.group == group]
        layers += [
            alt.Chart(part)
            .mark_rule(color=s["color"], strokeWidth=s["width"], opacity=s["opacity"])
            .encode(x=x("zero"), y=y("zero"), x2="hx", y2="hy"),
            alt.Chart(part)
            .mark_point(shape="triangle", size=s["head"], color=s["color"], opacity=1)
            .encode(x=x("hx"), y=y("hy"), angle=alt.Angle("angle:Q", scale=None)),
        ]
        for row in part.itertuples():
            _, align, dx, dy = LABELS[row.event]
            if align is None:
                continue
            text = alt.Chart(pd.DataFrame([{"dh": row.dh, "dw": row.dw, "label": row.label}]))
            text = text.encode(x=x("dh"), y=y("dw"), text="label")
            font = dict(
                align=align,
                dx=dx,
                dy=dy,
                fontSize=s["size"],
                fontWeight=s["weight"],
                color=s["color"],
            )
            if row.label == "Triple jump":  # white halo: this label sits on the +4 gridline
                layers.append(text.mark_text(**font, stroke=ss.WHITE, strokeWidth=6))
            layers.append(text.mark_text(**font))

    by = t.set_index("label")
    hj, sp = by.loc[HERO], by.loc["Shot put"]

    def note(at_x, at_y, lines, color=ss.SLATE, size=14, align="left", weight="normal"):
        frame = pd.DataFrame({"dh": [at_x], "dw": [at_y], "label": ["\n".join(lines)]})
        layers.append(
            alt.Chart(frame)
            .mark_text(
                align=align,
                baseline="top",
                lineBreak="\n",
                lineHeight=19,
                fontSize=size,
                fontWeight=weight,
                color=color,
            )
            .encode(x=x("dh"), y=y("dw"), text="label")
        )

    note(sp.dh + 0.11, sp.dw - 0.45, [f"{sp.dh:.0f} cm taller,", f"{sp.dw:.0f} kg heavier"])
    note(hj.dh + 0.11, hj.dw - 0.5, [f"{hj.dh:.0f} cm taller,", f"{-hj.dw:.0f} kg lighter"])
    note(6.5, 9.6, ["Above the dashed line:", "heavier for their height"], ss.INK)
    note(6.5, 5.25, ["On it: same build,", "just scaled up"])
    note(6.5, 3.6, ["Below it: lighter", "for their height"], ss.INK)
    note(1.98, 0.75, ["800 m, marathon"], size=13)
    note(-0.12, 0.95, ["1960s average"], ss.INK, 13, "right", "bold")

    n = {era: int(t[f"n_{era}"].sum()) for era in ERAS}
    cover = min(t.coverage_then.min(), t.coverage_now.min())
    h110, h400 = by.loc["110 m hurdles"], by.loc["400 m hurdles"]
    w_hj, w_sp = women.loc["High Jump"], women.loc["Shot Put"]
    chart = ss.finish(
        alt.layer(*layers).properties(width=WIDTH, height=HEIGHT),
        title=[
            f"Since the 1960s, Olympic high jumpers have grown {hj.dh:.0f} cm without",
            f"gaining weight, while shot putters have gained {sp.dw:.0f} kg",
        ],
        subtitle=[
            f"Change in the average height and weight of entrants in {len(t)} men's athletics events, "
            "from the 1960-1968 Games to the 2008-2016 Games.",
            "Each arrow is one event. It starts at that event's own 1960s average.",
        ],
        note=[
            f"Two arrows have no label: the upper one is 110 m hurdles (+{h110.dh:.1f} cm, +{h110.dw:.1f} kg) "
            f"and the lower one is 400 m hurdles (+{h400.dh:.1f} cm, +{h400.dw:.1f} kg).",
            f"95% margin on the men's weight change: high jump \u00b1{hj.dw_margin:.1f} kg, "
            f"shot put \u00b1{sp.dw_margin:.1f} kg.",
            f"Women (not drawn): high jump +{w_hj.dh:.0f} cm with no clear weight change "
            f"(\u2212{-w_hj.dw:.1f} \u00b1{w_hj.dw_margin:.1f} kg), "
            f"shot put +{w_sp.dh:.0f} cm and +{w_sp.dw:.0f} kg (\u00b1{w_sp.dw_margin:.1f} kg).",
            f"Men's entries with height and weight recorded: {n['then']:,} in 1960-1968 and {n['now']:,} in 2008-2016, "
            f"at least {np.floor(cover * 100):.0f}% of each event. Relays are left out.",
            "The comparison stops at 2016 because few body sizes are recorded after that.",
            "Dashed line: the weight change that keeps weight divided by height squared at its 1960s level, "
            "for the average of these events.",
        ],
    )
    ss.save(chart, HERE)

    def scaled(r):
        return r.weight_then * ((r.height_now / r.height_then) ** 2 - 1)

    cols = ["height_then", "height_now", "weight_then", "weight_now", "dh", "dw", "dw_margin"]
    facts = {
        "events": len(t),
        "events_taller": int((t.dh > 0).sum()),
        "events_heavier": int((t.dw > 0).sum()),
        "events_taller_but_lighter": sorted(t[(t.dh > 0) & (t.dw < 0)].label),
        "entries": n,
        "min_coverage": round(float(cover), 4),
        "reference_height_cm": round(h0, 2),
        "reference_weight_kg": round(w0, 2),
        "high_jump_weight_change_if_same_build": round(scaled(hj), 2),
        "shot_put_weight_change_if_same_build": round(scaled(sp), 2),
        "by_event": {
            r.label: {c: round(getattr(r, c), 2) for c in cols}
            | {"n_then": int(r.n_then), "n_now": int(r.n_now)}
            for r in t.itertuples()
        },
        "women": {
            e: {c: round(float(women.loc[e, c]), 2) for c in cols}
            for e in ("High Jump", "Shot Put")
        },
    }
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
