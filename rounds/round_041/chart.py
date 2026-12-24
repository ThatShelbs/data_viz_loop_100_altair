"""Which nations win their medals in sports added since 1964? One dot per nation, packed."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
W, H = 1200, 780
X0, X1 = -6, 80  # percent; the pad left of 0 only leaves room for dots and names at 0
R_PER_MEDAL = 1.4  # dot radius in px = R_PER_MEDAL * sqrt(medals)
BAND = {True: (105, 26, 185), False: (505, 222, H)}  # centre line, top and bottom of each band
NAMED_MEDALS, NAMED_SHARE = 50, 25  # outside Asia, name a nation that reaches either
# Segoe UI letter widths, in ems
WIDTHS = {
    0.24: "ijl",
    0.27: "I ",
    0.31: "f",
    0.34: "t",
    0.35: "r",
    0.36: "J",
    0.42: "s",
    0.45: "z",
    0.46: "cx",
    0.47: "L",
    0.48: "vy",
    0.49: "F",
    0.5: "k",
    0.51: "aE",
    0.52: "eT",
    0.53: "S",
    0.55: "Y",
    0.57: "PhnuBZ",
    0.59: "KbdgopqXR",
    0.62: "CV",
    0.65: "A",
    0.69: "GUD",
    0.72: "Hw",
    0.75: "NOQ",
    0.86: "m",
    0.9: "M",
    0.93: "W",
}
EM = {c: w for w, letters in WIDTHS.items() for c in letters}
SHORT = {
    "United States": "USA",
    "Great Britain": "Britain",
    "Soviet Union": "Soviet\nUnion",
    "East Germany": "East\nGermany",
    "South Korea": "South\nKorea",
}


def medals():
    """One row per medal, 1964-2016: one per athlete in solo events, one per team otherwise."""
    o = pd.read_parquet(ROOT / "data" / "olympics.parquet")
    s = o[(o.season == "Summer") & (o.sport != "Art Competitions")]
    old = set(s[s.year == 1960].sport)
    m = s[s.year.between(1964, 2016) & s.medal.notna()].drop_duplicates()
    gold = m[m.medal == "Gold"].groupby(["year", "event", "noc"]).id.nunique()
    size = gold.groupby(["year", "event"]).max().rename("squad")
    m = m.merge(size, on=["year", "event"], how="left")
    m["unit"] = np.where(m.squad.fillna(1) > 1, m.team, m.id.astype(str))
    m = m.drop_duplicates(["year", "event", "medal", "noc", "unit"])
    ref = pd.read_csv(ROOT / "data" / "reference" / "noc.csv", dtype=str).set_index("noc")
    m["added"] = ~m.sport.isin(old)
    m["asia"] = m.noc.map(ref.continent) == "Asia"
    m["nation"] = m.noc.map(ref["name"])
    return m


def px(share):
    return (share - X0) / (X1 - X0) * W


def text_width(text, size):
    """Width in px of the widest line, from Segoe UI letter widths."""
    em = [sum(EM.get(c, 0.56) for c in line) for line in text.split("\n")]
    return max(em) * size


def fit_inside(text, r, bold):
    """Largest font size (12 or 11 px) at which every line clears the dot's edge, or None."""
    lines = text.split("\n")
    for size in (12, 11):
        for i, line in enumerate(lines):
            offset = abs(i - (len(lines) - 1) / 2) * 13 + 0.36 * size  # far edge of the line
            half = text_width(line, size) * (1.07 if bold else 1) / 2
            if offset >= r or half + 3 > np.sqrt(r**2 - offset**2):
                break
        else:
            return size
    return None


def place(d, centre, top, bottom, rule):
    """Set each dot's height and its name together, largest nation first; x stays exact."""
    d = d.sort_values(["medals", "nation"], ascending=[False, True]).copy()
    dots, boxes, names = [], [], []
    line_x, line_top = rule
    line = (line_x - 3, line_top, line_x + 3, bottom + 20)

    def far(box, x, y, r, gap):
        dx = x - min(max(x, box[0]), box[2])
        dy = y - min(max(y, box[1]), box[3])
        return dx * dx + dy * dy >= (r + gap) ** 2

    def apart(p, q):
        return p[2] <= q[0] or p[0] >= q[2] or p[3] <= q[1] or p[1] >= q[3]

    def beside(r, x, y):
        w = text_width(r.nation, 12)
        right, left = x + r.r + 4 + w / 2, x - r.r - 4 - w / 2
        up, down = y - r.r - 10, y + r.r + 10
        spots = [(right, y), (left, y), (x, up), (x, down)]
        spots += [(x + s * (w / 2 - r.r), v) for v in (up, down) for s in (1, -1)]
        for tx, ty in spots[1:2] if r.share == 0 else spots:
            box = (tx - w / 2 - 2, ty - 8, tx + w / 2 + 2, ty + 8)
            if box[0] < 0 or box[1] < top or box[3] > bottom or not apart(box, line):
                continue
            if all(apart(box, c) for c in boxes) and all(far(box, *c, 2) for c in dots):
                return tx, ty, box
        return None

    for r in d.itertuples():
        x = px(r.share)
        inner = SHORT.get(r.nation, r.nation)
        size = fit_inside(inner, r.r, r.asia)
        steps = sorted(np.arange(top + r.r, bottom - r.r), key=lambda y: (abs(y - centre), y))
        for y in steps:
            if any((a - x) ** 2 + (b - y) ** 2 < (r.r + s + 1.5) ** 2 for a, b, s in dots):
                continue
            if not all(far(c, x, y, r.r, 2) for c in boxes):
                continue
            spot = None
            if r.named and size is None:
                spot = beside(r, x, y)
                if spot is None:
                    continue
            break
        else:
            raise ValueError(f"no room for {r.nation}")
        dots.append((x, y, r.r))
        d.loc[r.Index, "y"] = y
        if size:
            names.append((x, y, inner, "in", r.asia, size, 0, 0))
        elif spot:
            boxes.append(spot[2])
            half = (spot[2][2] - spot[2][0]) / 2
            names.append((spot[0], spot[1], r.nation, "out", r.asia, 12, half, 8))
    cols = ["x", "y", "t", "where", "asia", "size", "half", "tall"]
    return d, pd.DataFrame(names, columns=cols)


def main():
    ss.enable()
    m = medals()
    d = m.groupby(["noc", "nation", "asia"], as_index=False).added.agg(["sum", "count"])
    d = d.rename(columns={"sum": "added", "count": "medals"})
    d["share"] = 100 * d.added / d.medals
    small = d[d.medals < 10]
    d = d[d.medals >= 10].reset_index(drop=True)
    d["r"] = R_PER_MEDAL * np.sqrt(d.medals)
    d["named"] = d.asia | (d.medals >= NAMED_MEDALS) | (d.share >= NAMED_SHARE)
    pooled = 100 * m.groupby("asia").added.mean()
    placed = [place(g, *BAND[k], (px(pooled[k]), BAND[k][1])) for k, g in d.groupby("asia")]
    d, names = (pd.concat(part, ignore_index=True) for part in zip(*placed))
    no_kj = m[m.asia & ~m.noc.isin(["KOR", "JPN"])]
    by_sport = 100 * m[m.added].groupby("sport").asia.mean()
    early = m.year < 1992
    m["bloc"] = np.where(m.asia, "Asia", "Rest")
    facts = {
        "asia_share_from_added": round(pooled[True]),
        "rest_share_from_added": round(pooled[False]),
        "asia_added": int(m[m.asia].added.sum()),
        "asia_medals": int(m.asia.sum()),
        "rest_added": int(m[~m.asia].added.sum()),
        "rest_medals": int((~m.asia).sum()),
        "asia_without_korea_japan": round(100 * no_kj.added.mean()),
        "asia_pct_of_added_sport_medals": round(100 * m[m.added].asia.mean()),
        "asia_pct_of_older_sport_medals": round(100 * m[~m.added].asia.mean()),
        "asia_pct_by_added_sport": by_sport.round().astype(int).to_dict(),
        "shares_1964_1988": (100 * m[early].groupby("bloc").added.mean()).round().to_dict(),
        "shares_1992_2016": (100 * m[~early].groupby("bloc").added.mean()).round().to_dict(),
        "nations_shown": len(d),
        "nations_under_10_medals": len(small),
        "medals_under_10": int(small.medals.sum()),
        "added_sports": sorted(m[m.added].sport.unique()),
        "by_nation": d.sort_values("share", ascending=False)[["nation", "added", "medals", "share"]]
        .round({"share": 1})
        .to_dict("records"),
    }
    facts = json.loads(json.dumps(facts, default=int))
    (HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    f = facts
    korea = d[d.noc == "KOR"].iloc[0]
    print({k: v for k, v in f.items() if k != "by_nation"})

    sx = alt.Scale(domain=[X0, X1], nice=False)
    sy = alt.Scale(domain=[H, 0], nice=False)
    axis = alt.Axis(
        values=list(range(0, 81, 10)),
        labelExpr="datum.value + '%'",
        title="Share of the nation's Summer medals won in sports added since 1964",
        labelFontSize=13,
        titleFontSize=13,
        labelFlush=False,
    )

    def ex(field):
        return alt.X(field, type="quantitative", scale=sx, axis=axis)

    def ey(field):
        return alt.Y(field, type="quantitative", scale=sy, axis=None)

    def text(rows, **mark):
        t = pd.DataFrame(rows, columns=["share", "y", "t"])
        mark = {"align": "left", "baseline": "middle", "lineBreak": "\n", **mark}
        return alt.Chart(t).mark_text(**mark).encode(x=ex("share"), y=ey("y"), text="t:N")

    d["area"] = (2 * d.r) ** 2  # Vega draws a circle of radius sqrt(size) / 2

    def dots(rows, **mark):
        return (
            alt.Chart(rows[["share", "y", "area"]])
            .mark_point(shape="circle", stroke=ss.WHITE, strokeWidth=1, **mark)
            .encode(x=ex("share"), y=ey("y"), size=alt.Size("area:Q", scale=None))
        )

    marks = pd.DataFrame(
        [
            {"share": pooled[True], "y": 26, "y2": 185},
            {"share": pooled[False], "y": 222, "y2": H},
        ]
    )
    names["share"] = names.x / W * (X1 - X0) + X0
    # White behind names and headings, so no gridline runs through text.
    back = names.loc[names["where"] == "out", ["x", "y", "half", "tall"]]
    back = pd.concat(
        [
            back,
            pd.DataFrame(
                [
                    {"x": px(pooled[True]), "y": 12, "half": 60, "tall": 13},
                    {"x": px(pooled[False]), "y": 206, "half": 122, "tall": 13},
                ]
            ),
        ]
    )
    backing = pd.DataFrame(
        {
            "share": (back.x - back.half) / W * (X1 - X0) + X0,
            "share2": (back.x + back.half) / W * (X1 - X0) + X0,
            "y": back.y - back.tall,
            "y2": back.y + back.tall,
        }
    )
    names["lines"] = names.t.str.count("\n")
    names["y"] -= 6.5 * names.lines  # first line's centre, so two-line names sit mid-dot
    cols = ["share", "y", "t"]
    inside = names["where"] == "in"
    label = {"align": "center", "lineHeight": 13}
    rules = (
        alt.Chart(marks)
        .mark_rule(color=ss.INK, strokeWidth=2)
        .encode(x=ex("share"), y=ey("y"), y2="y2")
    )
    # Clears the gridlines behind the explanation.
    panel = (
        alt.Chart(pd.DataFrame([{"share": 47, "share2": 79.8, "y": 380, "y2": 625}]))
        .mark_rect(color=ss.WHITE, opacity=1)
        .encode(x=ex("share"), x2="share2", y=ey("y"), y2="y2")
    )
    head = {"fontSize": 20, "fontWeight": "bold"}
    body = {"fontSize": 14, "color": ss.SLATE, "lineHeight": 20}
    bold = {"fontSize": 15, "fontWeight": "bold"}
    s = f["asia_pct_by_added_sport"]
    chart = alt.layer(
        rules,
        panel,
        alt.Chart(backing)
        .mark_rect(color=ss.WHITE, opacity=1)
        .encode(x=ex("share"), x2="share2", y=ey("y"), y2="y2"),
        dots(d, color=ss.WHITE, opacity=1),
        dots(d[~d.asia], color=ss.SLATE, opacity=0.35),
        dots(d[d.asia], color=ss.BLUE, opacity=1),
        text(names.loc[inside & names.asia, cols], **label, fontWeight="bold", color=ss.WHITE),
        *[
            text(
                names.loc[~(inside & names.asia) & (names["size"] == s), cols], fontSize=s, **label
            )
            for s in (11, 12)
        ],
        text(
            [(pooled[True], 12, f"Asia: {f['asia_share_from_added']}%")],
            **head,
            align="center",
            color=ss.BLUE,
        ),
        text(
            [(pooled[False], 206, f"Rest of the world: {f['rest_share_from_added']}%")],
            **head,
            align="center",
        ),
        text([(48, 400, "Asia is strong in what was added")], **bold),
        text(
            [
                (
                    48,
                    425,
                    f"Asia won {s['Badminton']}% of badminton medals, {s['Table Tennis']}% in table\n"
                    f"tennis, {s['Archery']}% in archery and {s['Judo']}% in judo.\n"
                    f"In sports already there in 1960, it won {f['asia_pct_of_older_sport_medals']}%.",
                )
            ],
            **body,
        ),
        text([(48, 530, "Not just South Korea and Japan")], **bold),
        text(
            [
                (
                    48,
                    555,
                    f"South Korea won {korea.added} of its {korea.medals} medals in added\n"
                    f"sports. Without it and Japan, Asia's share is\n"
                    f"still {f['asia_without_korea_japan']}%.",
                )
            ],
            **body,
        ),
    ).properties(width=W, height=H)
    early_gap, late_gap = f["shares_1964_1988"], f["shares_1992_2016"]
    chart = ss.finish(
        chart,
        title=[
            f"Asia won {f['asia_share_from_added']}% of its Summer Olympic medals in sports added "
            "since 1964;",
            f"for the rest of the world it is {f['rest_share_from_added']}%",
        ],
        subtitle=[
            "Each dot is a nation with at least 10 medals at the Summer Games of 1964-2016. "
            "Dot area shows its number of medals. Lines: all medals in the group combined.",
            "Added sports are those not on the 1960 programme, such as judo, volleyball, "
            "table tennis, badminton and taekwondo.",
        ],
        note=[
            "Also added: archery, baseball, golf, handball, rugby sevens, softball, synchronized "
            "swimming, tennis and triathlon. Archery, golf, handball and tennis had been Olympic "
            "sports before and came back.",
            f"The gap holds in both halves: Asia {early_gap['Asia']:.0f}% and the rest {early_gap['Rest']:.0f}% in "
            f"1964-1988, {late_gap['Asia']:.0f}% and {late_gap['Rest']:.0f}% in 1992-2016. The lines include "
            f"{f['nations_under_10_medals']} nations with fewer than 10 medals, not drawn.",
            "Outside Asia, names go to nations with 50 or more medals or a share of 25% or more. "
            "Former states are separate dots. A team medal counts once. Stops at 2016 because later team medals are missing from the athlete records.",
        ],
    )
    ss.save(chart, HERE)


if __name__ == "__main__":
    main()
