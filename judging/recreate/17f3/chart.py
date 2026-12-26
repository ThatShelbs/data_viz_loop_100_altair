"""Back-to-back stem-and-leaf of Olympic medals won at 50 or over, with a small table under it."""

import altair as alt
import pandas as pd

from src import slipstream as ss

W, H = 1120, 750
CX = 560
BLUE, INK, SLATE = ss.BLUE, ss.INK, ss.SLATE

df = pd.read_parquet("data/olympics.parquet")
df = df[df.year.between(1948, 2016) & (df.sport != "Art Competitions")].drop_duplicates()
df = df[df.age.notna()].copy()
df["age"] = df.age.astype(int)
df["group"] = df.sport.map({"Equestrianism": "Riding", "Sailing": "Sailing"})
df["group"] = df.group.fillna("All other sports")
df["won"] = df.medal.notna()
BANDS = ["Under 30", "30 to 39", "40 to 49", "50 and over"]
df["band"] = pd.cut(df.age, [0, 29, 39, 49, 200], labels=BANDS).astype(str)
rate = df.groupby(["group", "band"]).won.mean()

medals = df[df.won & (df.age >= 50)]
n = medals.group.value_counts()
print(len(medals), n.to_dict())
print(rate)


def row_y(age):
    return 112 + 46 * ((age - 50) // 2)


texts = []


def text(x, y, s, size, color, weight="normal", align="left"):
    texts.append(
        {"x": x, "y": y, "s": s, "size": size, "color": color, "weight": weight, "align": align}
    )


# Stem
for i in range(9):
    text(CX, 112 + 46 * i, str((50 + 2 * i) // 10), 30, INK, "bold", "center")

# Leaves
medals = medals.assign(
    side=(medals.group == "Riding").map({True: -1, False: 1}),
    order=medals.group.map({"Riding": 0, "All other sports": 0, "Sailing": 1}),
    y=row_y(medals.age),
).sort_values(["y", "side", "age", "order"], kind="stable")
medals["k"] = medals.groupby(["y", "side"]).cumcount()
STYLE = {
    "Riding": (BLUE, "bold"),
    "All other sports": (INK, "bold"),
    "Sailing": (SLATE, "normal"),
}
for r in medals.itertuples():
    color, weight = STYLE[r.group]
    text(CX + r.side * (52 + 30 * r.k), r.y, str(r.age % 10), 30, color, weight, "center")

# Headings
text(518, 22, "On horseback", 20, BLUE, "bold", "right")
text(518, 50, f"{n['Riding']} medals", 15, BLUE, "bold", "right")
text(602, 22, "Every other sport", 20, INK, "bold")
text(602, 50, f"{n['Sailing']} in sailing (grey)", 15, SLATE)
text(752, 50, f"{n['All other sports']} in the rest (black)", 15, INK, "bold")
text(CX, 50, "Age", 13, SLATE, "normal", "center")

# Reading key
text(880, 104, "How to read it", 14, INK, "bold")
for i, line in enumerate(
    [
        "The middle column is the first digit of",
        "the age. Each digit beside it is one",
        "medal: 5 and 4 mean won at age 54.",
        "Each row covers two years of age.",
    ]
):
    text(880, 126 + 18 * i, line, 13, SLATE)

# Annotations
y = row_y(58)
text(480, y - 9, "Nick Skelton, Great Britain", 14, BLUE, "bold", "right")
text(480, y + 9, "Jumping gold in 2016, at 58", 13, SLATE, "normal", "right")
y = row_y(66)
text(640, y - 9, "Louis Noverraz, Switzerland", 14, SLATE, "bold")
text(640, y + 9, "Sailing silver in 1968, at 66: the oldest in 1948-2016", 13, SLATE)

# Table
text(
    0,
    570,
    "Riders and sailors keep winning after 50. Elsewhere the success rate falls sharply",
    17,
    INK,
    "bold",
)
text(0, 612, "Entries that won a medal, by age", 13, SLATE)
COLS = dict(zip(BANDS, [440, 640, 840, 1040]))
for band, x in COLS.items():
    text(x, 612, band, 13, SLATE, "normal", "center")
for group, y, color in [
    ("Riding", 648, BLUE),
    ("Sailing", 684, SLATE),
    ("All other sports", 720, INK),
]:
    text(0, y, group, 16, color, "bold")
    for band, x in COLS.items():
        last = band == BANDS[-1]
        text(
            x,
            y,
            f"{100 * rate[group, band]:.0f}%",
            22 if last else 16,
            color,
            "bold" if last else "normal",
            "center",
        )

X = alt.X("x:Q", axis=None, scale=alt.Scale(domain=[0, W], nice=False, zero=False))
Y = alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[H, 0], nice=False, zero=False))

rects = pd.DataFrame(
    [
        {"x": CX - 28, "x2": CX + 28, "y": 112 - 25, "y2": 112 + 46 * 8 + 25, "c": ss.MIST},
        {"x": 1040 - 66, "x2": 1040 + 66, "y": 594, "y2": 740, "c": ss.CLOUD},
    ]
)
rules = pd.DataFrame([{"x": 0, "x2": 1106, "y": v} for v in (630, 666, 702)])

ss.enable()
layers = [
    alt.Chart(rects).mark_rect().encode(x=X, x2="x2:Q", y=Y, y2="y2:Q", color=alt.Color("c:N", scale=None)),
    alt.Chart(rules).mark_rule(color=ss.MIST, strokeWidth=1).encode(x=X, x2="x2:Q", y=Y),
]
t = pd.DataFrame(texts)
for (size, weight, align), g in t.groupby(["size", "weight", "align"], sort=True):
    layers.append(
        alt.Chart(g[["x", "y", "s", "color"]])
        .mark_text(fontSize=int(size), fontWeight=weight, align=align, baseline="middle")
        .encode(x=X, y=Y, text="s:N", color=alt.Color("color:N", scale=None))
    )

chart = alt.layer(*layers).properties(width=W, height=H)
chart = ss.finish(
    chart,
    title=[
        "Riders won 45 of the 74 Olympic medals",
        "taken by athletes aged 50 and over, 1948-2016",
    ],
    subtitle="Age of the athlete at every medal won at 50 or over, Summer and Winter Games, "
    "1948-2016. One digit is one medal.",
    note=[
        "Every member of a medal-winning team counts. Riding is all equestrian sport. An entry is "
        "one athlete in one event. At 50 and over: 266 riding entries, 126 sailing, 295 other.",
        "Of those 295 other entries, 239 are in shooting, where 8.9% of entries under 30 won a "
        "medal and 2.5% at 50 and over. So part of the 14% to 3% fall is a change in the mix of "
        "sports.",
        "Starts in 1948, the first Games after the wartime gap. Earlier Games differ: of 124 "
        "medals at 50 and over, 44 came in shooting, 34 in archery, 26 in sailing and only 8 in "
        "riding.",
        "39 medals with no recorded age and the Art Competitions are left out. Stops at 2016 "
        "because later records also list team coaches among the medallists.",
    ],
)
ss.save(chart, "judging/recreate/17f3")
