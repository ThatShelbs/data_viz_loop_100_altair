"""Recreation of a chart from judging/recreate/9eeb/prompt.md."""

import altair as alt
import pandas as pd

from src import slipstream as ss

ss.enable()

RUN = [
    ("100 m", ["100 metres"]),
    ("200 m", ["200 metres"]),
    ("400 m", ["400 metres"]),
    ("800 m", ["800 metres"]),
    ("1,500 m", ["1,500 metres"]),
    ("5,000 m", ["5,000 metres"]),
    ("10,000 m", ["10,000 metres"]),
    ("Marathon", ["Marathon"]),
]
SWIM = [
    ("50 m", ["50 metres Freestyle"]),
    ("100 m", ["100 metres Freestyle"]),
    ("200 m", ["200 metres Freestyle"]),
    ("400 m", ["400 metres Freestyle"]),
    ("800/1,500 m", ["800 metres Freestyle", "1,500 metres Freestyle"]),
]

df = pd.read_parquet("data/olympics.parquet")
summer = df[df.season == "Summer"]
games = summer[summer.year.between(1988, 2016)]


def id_sets(rows, sport, dists):
    return [
        set(rows[rows.event.isin([f"{sport} {s} {d}" for s in ("Men's", "Women's") for d in ds])].id)
        for _, ds in dists
    ]


cells, feet = [], []
for sport, dists, start in [("Athletics", RUN, 0), ("Swimming", SWIM, 880)]:
    sets = id_sets(games, sport, dists)
    for i, (name, _) in enumerate(dists):
        feet.append({"x": start + 50 + 100 * i, "name": name, "n": f"{len(sets[i]):,}"})
        for j in range(i + 1, len(dists)):
            both = len(sets[i] & sets[j])
            share = 100 * both / min(len(sets[i]), len(sets[j]))
            key = sport == "Athletics" and (i, j) == (2, 3)
            y = 50 * (j - i)
            label = "0" if both == 0 else "<1%" if share < 1 else f"{share:.0f}%"
            cells.append(
                {
                    "sport": sport,
                    "i": i,
                    "j": j,
                    "x": start + 50 * (1 + i + j),
                    "y": y,
                    "both": both,
                    "size": 100 * share,
                    "label": label,
                    "key": key,
                    "ly": y + 23 if key else y - 24 if 0 < share < 14 else y,
                }
            )
cells, feet = pd.DataFrame(cells), pd.DataFrame(feet).assign(y1=-20, y2=-40)

# Check the figures quoted in the text against the data
r = id_sets(games, "Athletics", RUN)
low, high = set().union(*r[:3]), set().union(*r[3:])
print("either 400/800:", len(r[2] | r[3]), "both:", len(r[2] & r[3]))
print("all runners:", len(low | high), "both sides:", len(low & high))
old = id_sets(summer[summer.year.between(1948, 1984)], "Athletics", RUN)
print("1948-84:", len(old[2] & old[3]), len(old[2] | old[3]))
print("old share:", 100 * len(old[2] & old[3]) / min(len(old[2]), len(old[3])))
print(feet.to_string(), cells.to_string(), sep="\n")

X = alt.X("x:Q", scale=alt.Scale(domain=[0, 1380], nice=False, zero=False), axis=None)


def Y(field="y"):
    return alt.Y(f"{field}:Q", scale=alt.Scale(domain=[-62, 500], nice=False, zero=False), axis=None)


base = alt.Chart(cells).encode(x=X, y=Y())
diamonds = base.mark_point(
    shape="diamond", size=10000, filled=True, fill=ss.CLOUD, stroke=ss.MIST, strokeWidth=1, opacity=1
)
inner = (
    base.transform_filter("datum.both > 0")
    .mark_point(shape="diamond", filled=True, color=ss.SKY, opacity=1)
    .encode(size=alt.Size("size:Q", scale=None))
)
corners = [(300, 0), (150, 150), (400, 400), (550, 250), (300, 0)]
wall = (
    alt.Chart(pd.DataFrame([{"x": a, "y": b, "o": k} for k, (a, b) in enumerate(corners)]))
    .mark_line(color=ss.BLUE, strokeWidth=3, strokeJoin="miter")
    .encode(x=X, y=Y(), order="o:Q")
)
lab = alt.Chart(cells).encode(x=X, y=Y("ly"), text="label:N")
labels = lab.transform_filter("!datum.key").mark_text(
    color=ss.INK, fontSize=14, align="center", baseline="middle"
)
key_label = lab.transform_filter("datum.key").mark_text(
    color=ss.BLUE, fontSize=20, fontWeight="bold", align="center", baseline="middle"
)
foot = alt.Chart(feet)
names = foot.mark_text(color=ss.INK, fontSize=14, fontWeight="bold", baseline="middle").encode(
    x=X, y=Y("y1"), text="name:N"
)
counts = foot.mark_text(color=ss.SLATE, fontSize=12, baseline="middle").encode(
    x=X, y=Y("y2"), text="n:N"
)


def text(x, y, lines, size=13, color=ss.SLATE, weight="normal"):
    return (
        alt.Chart(pd.DataFrame({"x": [x], "y": [y]}))
        .mark_text(
            text=lines,
            align="left",
            baseline="top",
            fontSize=size,
            color=color,
            fontWeight=weight,
            lineHeight=19,
        )
        .encode(x=X, y=Y())
    )


notes = [
    text(0, 490, "On the track", 18, ss.INK, "bold"),
    text(0, 462, ["Each diamond pairs the two distances", "at the foot of its diagonals"]),
    text(520, 440, "The wall between 400 m and 800 m", 15, ss.BLUE, "bold"),
    text(
        520,
        416,
        [
            "Only 17 of 4,963 runners at these eight distances raced",
            "on both sides of it. None won a medal at 400 m or 800 m.",
            "The wall was lower in 1948-1984: 64 of 1,196 runners at",
            "400 m or 800 m raced both, or 10.8% of the smaller field",
            "against 2.7% in 1988-2016 (ten Games against eight).",
        ],
    ),
    text(930, 490, "In the pool (freestyle)", 18, ss.INK, "bold"),
    text(
        930,
        462,
        ["No wall: neighbouring distances share 33% to 62%", "of the smaller field"],
    ),
]

chart = alt.layer(diamonds, inner, wall, labels, key_label, names, counts, *notes).properties(
    width=1380, height=562
)
chart = ss.finish(
    chart,
    title="Of 1,289 Olympic 400 m and 800 m runners in 1988-2016, only 17 raced both",
    subtitle=[
        "How many athletes at one distance also raced the other, at any Summer Games 1988-2016. "
        "Men and women, individual events.",
        "The more of a diamond is filled, the more athletes the two distances share "
        "(a full diamond would be 100%).",
    ],
    note=[
        "Shares are of whichever distance had fewer athletes; the number under each distance is "
        "how many athletes raced it.",
        "Left out: relays, hurdles, steeplechase, walks and the women's 3,000 m, a flat race held "
        "only in 1988 and 1992.",
        "The longest pool race was 800 m for women and 1,500 m for men. The women's 5,000 m began "
        "in 1996.",
        "The window opens in 1988, when the 50 m freestyle joined the programme, and closes in "
        "2016 because event names and some athlete ids change after that.",
    ],
)
ss.save(chart, "judging/recreate/9eeb")
