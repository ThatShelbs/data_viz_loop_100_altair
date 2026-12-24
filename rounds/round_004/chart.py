"""What happens to individual Olympic champions at the next Games, as a Sankey diagram."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
W, H = 1160, 600
X0, X1, X2, NODE = 170, 540, 900, 14  # left edge of each column of nodes, node width
SCALE = 0.17  # pixels per title
BOYCOTTED = [1980, 1984]
RESULTS = ["gold", "silver", "bronze", "none"]


def titles():
    """One row per individual title, with the champion's result in that event next time."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    o = o[(o.sport != "Art Competitions") & o.year.between(1948, 2016)].drop_duplicates()
    medallists = o.dropna(subset=["medal"]).groupby(["year", "season", "event", "medal"]).id
    fewest = medallists.nunique().groupby(["year", "season", "event"]).min()
    individual = set(fewest[fewest == 1].index)
    following = {}
    for season, group in o.groupby("season"):
        years = sorted(group.year.unique())
        following |= {(season, a): b for a, b in zip(years, years[1:])}
    c = o[o.medal == "Gold"].drop_duplicates(["id", "year", "event"])
    c = c[[k in individual for k in zip(c.year, c.season, c.event)]]
    c = c[[k in following for k in zip(c.season, c.year)]].copy()
    c["next"] = [following[k] for k in zip(c.season, c.year)]
    boycott = (c.season == "Summer") & c.next.isin(BOYCOTTED)
    held = set(zip(o.year, o.season, o.event))
    listed = pd.Series([k in held for k in zip(c.next, c.season, c.event)], index=c.index)
    order = o.medal.map({"Gold": 0, "Silver": 1, "Bronze": 2}).fillna(3).astype(int)
    best = order.groupby([o.id, o.year, o.event]).min().to_dict()
    present = set(zip(o.id, o.season, o.year))

    def outcome(row):
        if (row.id, row.next, row.event) in best:
            return RESULTS[best[(row.id, row.next, row.event)]]
        return "other" if (row.id, row.season, row.next) in present else "absent"

    c["outcome"] = [outcome(r) for r in c.itertuples()]
    dropped = {"boycott": int((listed & boycott).sum()), "unlisted": int((~listed).sum())}
    return c[listed & ~boycott], c[listed], dropped


def ribbon(name, xa, xb, ya, yb, size):
    t = np.linspace(0, 1, 41)
    y = ya + (yb - ya) * t * t * (3 - 2 * t)
    return pd.DataFrame(dict(ribbon=name, x=xa + (xb - xa) * t, y=y, y2=y + size))


def main():
    ss.enable()
    c, with_boycotts, dropped = titles()
    n = c.outcome.value_counts()
    total, defended = len(c), int(n[RESULTS].sum())
    box = c[c.sport == "Boxing"]
    pct = lambda k, base=total: round(100 * int(k) / base, 1)  # noqa: E731
    facts = {
        "titles": total,
        "first_title_year": int(c.year.min()),
        "last_title_year": int(c.year.max()),
        "defended": defended,
        "not_defended": total - defended,
        "beaten_in_defence": defended - int(n["gold"]),
        "defended_pct": pct(defended),
        "not_defended_pct": pct(total - defended),
        **{f"n_{k}": int(n[k]) for k in [*RESULTS, "other", "absent"]},
        **{f"pct_{k}": pct(n[k]) for k in [*RESULTS, "other", "absent"]},
        **{f"pct_of_defences_{k}": pct(n[k], defended) for k in RESULTS},
        "one_in": round(total / int(n["gold"]), 1),
        "one_in_rounded": round(total / int(n["gold"])),
        "boxing_titles": len(box),
        "boxing_defended": int(box.outcome.isin(RESULTS).sum()),
        "boxing_defended_pct": pct(box.outcome.isin(RESULTS).sum(), len(box)),
        "boxing_absent": int((box.outcome == "absent").sum()),
        "boxing_absent_pct": pct((box.outcome == "absent").sum(), len(box)),
        "left_out_boycott_titles": dropped["boycott"],
        "left_out_event_not_listed": dropped["unlisted"],
        "with_boycotts_won_again_pct": pct(
            (with_boycotts.outcome == "gold").sum(), len(with_boycotts)
        ),
        "with_boycotts_defended_pct": pct(
            with_boycotts.outcome.isin(RESULTS).sum(), len(with_boycotts)
        ),
    }
    for season in ["Summer", "Winter"]:
        part = c[c.season == season]
        facts[f"{season.lower()}_last_title_year"] = int(part.year.max())
        facts[f"{season.lower()}_won_again_pct"] = pct((part.outcome == "gold").sum(), len(part))
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

    size = {k: int(n[k]) * SCALE for k in n.index}
    top0, top1 = 45, 20
    right = {"gold": 0, "silver": 97, "bronze": 171, "none": 236}
    mid = {"defended": top1, "other": 352, "absent": 422}
    ribbons, nodes = [], []
    at0, at1 = top0, top1
    for k in RESULTS:
        ribbons.append(ribbon(f"{k}1", X0 + NODE, X1, at0, at1, size[k]).assign(outcome=k))
        ribbons.append(ribbon(f"{k}2", X1 + NODE, X2, at1, right[k], size[k]).assign(outcome=k))
        nodes.append((X2, right[k], size[k], k))
        nodes.append((X1, at1, size[k], k))
        nodes.append((X0, at0, size[k], k))
        at0, at1 = at0 + size[k], at1 + size[k]
    for k in ["other", "absent"]:
        ribbons.append(ribbon(k, X0 + NODE, X1, at0, mid[k], size[k]).assign(outcome=k))
        nodes.append((X1, mid[k], size[k], k))
        nodes.append((X0, at0, size[k], k))
        at0 += size[k]

    xs = alt.Scale(domain=[0, W], nice=False)
    ys = alt.Scale(domain=[H, 0], nice=False)
    x, y = alt.X("x:Q", scale=xs, axis=None), alt.Y("y:Q", scale=ys, axis=None)
    keys = [*RESULTS, "other", "absent"]
    fill = alt.Color(
        "outcome:N",
        scale=alt.Scale(domain=keys, range=[ss.INK, ss.BLUE, ss.SKY, ss.SLATE, ss.SLATE, ss.SLATE]),
        legend=None,
    )
    fade = dict(gold=0.92, silver=0.65, bronze=0.65, none=0.3, other=0.16, absent=0.16)
    bands = pd.concat(ribbons)
    flows = alt.layer(
        *[
            alt.Chart(bands[bands.outcome == k])
            .mark_area(fillOpacity=fade[k], opacity=1)
            .encode(x=x, y=y, y2="y2:Q", color=fill, detail="ribbon:N")
            for k in keys
        ]
    )
    boxes = pd.DataFrame(nodes, columns=["x", "y", "h", "outcome"])
    boxes = boxes.assign(x2=boxes.x + NODE, y2=boxes.y + boxes.h)
    blocks = alt.Chart(boxes).mark_rect().encode(x=x, x2="x2:Q", y=y, y2="y2:Q", color=fill)

    def words(rows, align="left"):
        """Rows of (x, y, text, font size, weight, colour)."""
        layers = [
            alt.Chart(pd.DataFrame([dict(x=a, y=b, t=t)]))
            .mark_text(align=align, baseline="middle", fontSize=s, fontWeight=w, color=col)
            .encode(x=x, y=y, text="t:N")
            for a, b, t, s, w, col in rows
        ]
        return alt.layer(*layers)

    def label(xp, yc, head, sub, big=16):
        return [
            (xp, yc - 11, head, big, "bold", ss.INK),
            (xp, yc + 11, sub, 13, "normal", ss.SLATE),
        ]

    share = lambda k: f"{n[k]:,} titles, {round(facts[f'pct_{k}'])}% of all"  # noqa: E731
    left_mid = top0 + total * SCALE / 2
    out, col = X2 + NODE + 14, X1 + NODE + 14
    rows = [
        (out, right["gold"] + size["gold"] / 2 - 13, "Won it again", 22, "bold", ss.INK),
        (out, right["gold"] + size["gold"] / 2 + 13, share("gold"), 13, "normal", ss.SLATE),
        *label(out, right["silver"] + size["silver"] / 2, "Took silver", share("silver")),
        *label(out, right["bronze"] + size["bronze"] / 2, "Took bronze", share("bronze")),
        *label(out, right["none"] + size["none"] / 2, "Defended, no medal", share("none")),
        *label(col, mid["other"] + size["other"] / 2, "Back, in other events only", share("other")),
        (col, mid["absent"] + 88, "Not at the next Games", 22, "bold", ss.INK),
        (col, mid["absent"] + 114, share("absent"), 13, "normal", ss.SLATE),
        (
            col,
            mid["absent"] + 136,
            f"In boxing: {facts['boxing_absent']} of {len(box)} titles, "
            f"{round(facts['boxing_absent_pct'])}%",
            13,
            "normal",
            ss.SLATE,
        ),
    ]
    start = [
        (X0 - 14, left_mid - 14, f"{total:,}", 26, "bold", ss.INK),
        (X0 - 14, left_mid + 14, "individual titles", 13, "normal", ss.SLATE),
        (
            X1 + NODE,
            4,
            f"Defended the title: {defended:,}, {round(facts['defended_pct'])}% of all",
            16,
            "bold",
            ss.INK,
        ),
    ]
    chart = alt.layer(flows, blocks, words(rows), words(start, "right")).properties(
        width=W, height=H
    )
    chart = ss.finish(
        chart,
        title=f"Half of Olympic champions don't defend their title, "
        f"and only 1 in {facts['one_in_rounded']} wins it again",
        subtitle=[
            "What individual gold medallists did in the same event at the next Games, "
            f"Summer and Winter, titles won {facts['first_title_year']}-{facts['last_title_year']}.",
            "Band thickness shows the number of titles.",
        ],
        note=[
            f"Left out: {dropped['unlisted']} titles in events not listed under the same name at "
            f"the next Games, and {dropped['boycott']} whose defence fell at the boycotted "
            "1980 and 1984 Summer Games.",
            "An athlete with several titles counts once for each. "
            "Stops at 2016 because event names change in the data after that.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
