"""Round 080: first-time Olympians sent by Summer hosts, and how many of them came back."""

import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).parent
HOSTS = {
    1952: "FIN",
    1956: "AUS",
    1960: "ITA",
    1964: "JPN",
    1968: "MEX",
    1972: "FRG",
    1976: "CAN",
    1980: "URS",
    1984: "USA",
    1988: "KOR",
    1992: "ESP",
    1996: "USA",
    2000: "AUS",
    2004: "GRE",
}
# Games each host nation stayed away from: skipped when looking for its next two Games
# (a boycott-hit host is one whose own, previous or next Games was followed by a skipped one)
BOYCOTT_HIT = ["FRG 1972", "CAN 1976", "URS 1980", "USA 1984"]
MISSED = {"FRG": {1980}, "CAN": {1980}, "USA": {1980}, "JPN": {1980}, "KOR": {1980}, "URS": {1984}}

df = pd.read_parquet("data/olympics.parquet")
df = df[
    (df.season == "Summer")
    & (df.year <= 2016)
    & (df.year != 1906)
    & (df.sport != "Art Competitions")
]
games = sorted(int(y) for y in df.year.unique())
present = {y: set(g.id) for y, g in df.groupby("year")}
entered = {(n, int(y)): set(g.event) for (n, y), g in df.groupby(["noc", "year"])}
first_year = df.groupby("id").year.min()
debut = df[df.year == df.id.map(first_year)]


def next_two(year, noc):
    """Everyone present at the next two Games held that this nation did not stay away from."""
    later = [y for y in games if y > year and y not in MISSED.get(noc, set())][:2]
    return present[later[0]] | present[later[1]]


rows, home = [], []
for host_year, noc in HOSTS.items():
    nation_games = sorted(y for n, y in entered if n == noc)
    i = nation_games.index(host_year)
    for step in range(-2, 3):
        if not 0 <= i + step < len(nation_games):
            continue
        year = nation_games[i + step]
        if year > 2008:  # two later Games are needed, and tracking stops in 2016
            continue
        back = next_two(year, noc)
        here = debut[debut.year == year]
        team = here[here.noc == noc].drop_duplicates("id")
        world = here[here.noc != noc].drop_duplicates("id")
        rows.append(
            {
                "host": f"{noc} {host_year}",
                "step": step,
                "year": year,
                "sent": len(team),
                "back": int(team.id.isin(back).sum()),
                "ever": int(
                    team.id.isin(set().union(*[present[y] for y in games if y > year])).sum()
                ),
                "world_rate": float(world.id.isin(back).mean() * 100),
            }
        )
        if abs(step) <= 1 and i + step > 0:
            old = entered[(noc, nation_games[i + step - 1])]
            events = here[here.noc == noc].groupby("id").event.agg(list)
            home.append(
                pd.DataFrame(
                    {
                        "step": step,
                        "new": [not old.intersection(e) for e in events],
                        "back": events.index.isin(back),
                    }
                )
            )
data = pd.DataFrame(rows)
usual_new = pd.concat(home).query("step != 0").new.mean()
home = pd.concat(home).query("step == 0")

mean = data.groupby("step")[["sent", "back", "ever", "world_rate"]].mean()
mean["rate"] = mean.back / mean.sent * 100
mean["hosts"] = data.groupby("step").size()

near = data[data.step.isin([-1, 1])].groupby("host")[["sent", "back", "ever"]].mean()
at_home = data[data.step == 0].set_index("host")[["sent", "back", "ever"]].loc[near.index]
pairs = (at_home - near).back.to_numpy()
rng = np.random.default_rng(80)
boot = pairs[rng.integers(0, len(pairs), (10000, len(pairs)))].mean(axis=1)


def compare(left_out):
    """Home Games against usual, without the listed hosts."""
    usual, hosted = near.drop(left_out), at_home.drop(left_out)
    gap = (hosted - usual)[["sent", "back"]]
    draws = np.random.default_rng(80).integers(0, len(gap), (10000, len(gap)))
    ci = np.percentile(gap.back.to_numpy()[draws].mean(axis=1), [2.5, 97.5])
    return {
        "hosts": len(gap),
        "extra_sent": round(gap.sent.mean()),
        "usual_back": round(usual.back.mean(), 1),
        "home_back": round(hosted.back.mean(), 1),
        "extra_back": round(gap.back.mean(), 1),
        "extra_back_pct": round((hosted.back.mean() / usual.back.mean() - 1) * 100),
        "extra_back_ci95": [round(float(v), 1) for v in ci],
        "extra_back_per_ten_extra_sent": round(gap.back.mean() / gap.sent.mean() * 10, 1),
        "usual_rate_pct": round(usual.back.mean() / usual.sent.mean() * 100),
        "home_rate_pct": round(hosted.back.mean() / hosted.sent.mean() * 100),
    }


by_event = home.groupby("new").back.agg(["mean", "size"])

facts = {
    "hosts": len(HOSTS),
    "by_step": {
        str(k): {
            "hosts": int(r.hosts),
            "sent": round(r.sent),
            "came_back": round(r.back),
            "share_back_pct": round(r.rate),
            "rest_of_world_pct": round(r.world_rate),
        }
        for k, r in mean.iterrows()
    },
    "usual_sent": round(near.sent.mean()),
    "home_sent": round(at_home.sent.mean()),
    "extra_sent": round((at_home - near).sent.mean()),
    "extra_sent_pct": round((at_home.sent.mean() / near.sent.mean() - 1) * 100),
    "usual_back": round(near.back.mean()),
    "home_back": round(at_home.back.mean()),
    "extra_back": round(pairs.mean(), 1),
    "extra_back_ci95": [round(float(v)) for v in np.percentile(boot, [2.5, 97.5])],
    "extra_back_median": round(float(np.median(pairs))),
    "all_hosts": compare([]),
    "without_soviet_union": compare(["URS 1980"]),
    "without_boycott_hit_hosts": compare(BOYCOTT_HIT),
    "soviet_1980": {
        "home_back": int(at_home.back["URS 1980"]),
        "usual_back": float(near.back["URS 1980"]),
        "next_games_1988_back": int(data.set_index(["host", "step"]).back[("URS 1980", 1)]),
    },
    "hosts_with_more_sent": int((at_home.sent > near.sent).sum()),
    "hosts_with_more_back": int((at_home.back > near.back).sum()),
    "usual_rate_pct": round(near.back.mean() / near.sent.mean() * 100),
    "home_rate_pct": round(at_home.back.mean() / at_home.sent.mean() * 100),
    "ever_usual": round(near.ever.mean()),
    "ever_home": round(at_home.ever.mean()),
    "new_event_share_pct": round(home.new.mean() * 100),
    "new_event_share_usual_pct": round(usual_new * 100),
    "new_event_pct": round(by_event.loc[True, "mean"] * 100),
    "new_event_n": int(by_event.loc[True, "size"]),
    "old_event_pct": round(by_event.loc[False, "mean"] * 100),
    "old_event_n": int(by_event.loc[False, "size"]),
}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

ss.enable()
W, H = 520, 430
X = alt.X("step:Q", scale=alt.Scale(domain=[-2.3, 2.3]), axis=None)
Y = alt.Scale(domain=[0, 500], nice=False)
STEPS = ["Two Games\nbefore", "Previous\nGames", "HOME\nGAMES", "Next\nGames", "Two Games\nafter"]
mean = mean.reset_index()


def panel(field, color, heading, sub, axis, extras):
    y = alt.Y(
        f"{field}:Q",
        scale=Y,
        title=None,
        axis=alt.Axis(values=[0, 100, 200, 300, 400, 500], labels=axis),
    )
    band = (
        alt.Chart(pd.DataFrame({"a": [-0.42], "b": [0.42]}))
        .mark_rect(color=ss.MIST, opacity=0.45)
        .encode(x=alt.X("a:Q", scale=alt.Scale(domain=[-2.3, 2.3]), axis=None), x2="b:Q")
    )
    thin = (
        alt.Chart(data)
        .mark_line(color=ss.SLATE, opacity=0.3, strokeWidth=1.3)
        .encode(x=X, y=y, detail="host:N")
    )
    bold = (
        alt.Chart(mean)
        .mark_line(color=color, strokeWidth=5, point=alt.OverlayMarkDef(size=130, color=color))
        .encode(x=X, y=y)
    )
    labels = mean.assign(text=mean[field].round().astype(int).astype(str))
    # a white copy underneath keeps each number readable over the thin lines
    text = []
    for extra in ({"stroke": ss.WHITE, "strokeWidth": 5}, {}):
        for steps, size in (([-2, 2], 17), ([-1], 17), ([1], 17), ([0], 28)):
            text.append(
                alt.Chart(labels[labels.step.isin(steps)])
                .mark_text(
                    dx={-1: -14, 1: 16}.get(steps[0], 0),
                    dy=-20 if size == 17 else -26,
                    fontSize=size,
                    fontWeight="bold",
                    color=color,
                    **extra,
                )
                .encode(x=X, y=y, text="text:N")
            )
    foot = pd.DataFrame({"step": range(-2, 3), "text": STEPS})
    ticks = [
        alt.Chart(foot[foot.step == 0] if home_ else foot[foot.step != 0])
        .mark_text(
            baseline="top",
            lineBreak="\n",
            lineHeight=16,
            fontSize=13,
            fontWeight="bold" if home_ else "normal",
            color=ss.INK if home_ else ss.SLATE,
        )
        .encode(x=X, y=alt.value(H + 10), text="text:N")
        for home_ in (True, False)
    ]
    head = alt.TitleParams(
        text=heading,
        subtitle=sub,
        fontSize=18,
        color=color,
        subtitleFontSize=13,
        offset=12 if axis else 18,
        frame="group",
        lineHeight=22,
    )
    return alt.layer(band, thin, bold, *text, *ticks, *extras).properties(
        width=W, height=H, title=head
    )


def note_text(step, value, text, *, bold=False, size=13):
    return (
        alt.Chart(pd.DataFrame({"step": [step], "v": [value], "t": [text]}))
        .mark_text(
            align="left",
            fontSize=size,
            fontWeight="bold" if bold else "normal",
            color=ss.INK if bold else ss.SLATE,
        )
        .encode(x=X, y=alt.Y("v:Q", scale=Y), text="t:N")
    )


no_ussr, no_boycott = facts["without_soviet_union"], facts["without_boycott_hit_hosts"]
soviet = facts["soviet_1980"]
versions = [facts["all_hosts"], no_ussr, no_boycott]
more_sent = [v["extra_sent"] for v in versions]
more_back = [round(v["extra_back"]) for v in versions]
at = data.set_index(["host", "step"])
left = panel(
    "sent",
    ss.BLUE,
    "First-time Olympians sent",
    "Average per host in bold, each host in grey",
    True,
    [note_text(0.1, int(at.loc[("USA 1984", 0), "sent"]), "United States, host in 1984")],
)
right = panel(
    "back",
    ss.INK,
    "Of those, how many came back",
    "Competed again at either of the next two Games",
    False,
    [
        note_text(
            -2.2,
            473,
            f"{min(more_sent)} to {max(more_sent)} more sent, only {min(more_back)} to {max(more_back)} more who return",
            bold=True,
            size=17,
        ),
        note_text(-2.2, 445, "Home Games against the average of the Games just before and after"),
        note_text(
            -2.2, 422, "Low end: all 14 hosts. High end: without boycott-hit hosts (see note)"
        ),
        note_text(0.6, soviet["next_games_1988_back"] + 48, "Soviet Union, host in 1980,"),
        note_text(0.6, soviet["next_games_1988_back"] + 28, "at its next Games, in 1988"),
    ],
)

share = mean.assign(text=mean.rate.round().astype(int).astype(str) + "%")
share_row = alt.layer(
    *[
        alt.Chart(share[share.step == 0] if h else share[share.step != 0])
        .mark_text(fontSize=20 if h else 15, fontWeight="bold", color=ss.INK if h else ss.SLATE)
        .encode(x=X, y=alt.value(38), text="text:N")
        for h in (True, False)
    ],
    alt.Chart(pd.DataFrame({"t": ["Share who came back"]}))
    .mark_text(align="left", fontSize=13, color=ss.SLATE)
    .encode(x=alt.value(0), y=alt.value(12), text="t:N"),
).properties(width=W, height=52)

why = pd.DataFrame(
    {
        "y": [12, 34, 53],
        "t": [
            f"Part of the reason: {facts['new_event_share_pct']}% entered only events new to their team (usually {facts['new_event_share_usual_pct']}%)",
            f"Events their nation had not entered at the previous Games: {facts['new_event_pct']}% came back.",
            f"Other home first-timers: {facts['old_event_pct']}% came back.",
        ],
        "b": [1, 0, 0],
    }
)
why_row = alt.layer(
    *[
        alt.Chart(why[why.b == b])
        .mark_text(align="left", fontSize=14, fontWeight=w, color=c)
        .encode(
            x=alt.value(0),
            y=alt.Y("y:Q", axis=None, scale=alt.Scale(domain=[0, 60], reverse=True)),
            text="t:N",
        )
        for b, w, c in ((1, "bold", ss.INK), (0, "normal", ss.SLATE))
    ]
).properties(width=W, height=60)

chart = alt.hconcat(
    alt.vconcat(left, why_row, spacing=26), alt.vconcat(right, share_row, spacing=26), spacing=50
)
chart = ss.finish(
    chart,
    title=[
        f"Olympic hosts send {facts['extra_sent_pct']}% more first-timers than usual,",
        "but for every ten extra, at best about one more comes back",
    ],
    subtitle=[
        "Athletes at their first Summer Olympics, for the 14 host teams from Helsinki 1952 to Athens 2004,",
        "at their home Games and at the Games the same nation entered before and after. Both panels share one scale.",
    ],
    note=[
        f"Usual = average of the Games just before and just after. Averages cover {facts['by_step']['-2']['hosts']} hosts two Games before, "
        f"{facts['by_step']['2']['hosts']} two Games after, and all 14 otherwise.",
        f"The Soviet Union lowers the average gain in returners: {soviet['home_back']} of its 1980 first-timers came back, against a usual {soviet['usual_back']:g}. It boycotted 1984, so its next Games came eight years later.",
        f"All 14 hosts: {facts['extra_sent']} more sent, {round(facts['extra_back'])} more who return. Without the Soviet Union: {no_ussr['extra_sent']} and {round(no_ussr['extra_back'])}. "
        f"Without all four hosts whose comparison skips a boycotted Games (1972, 1976, 1980, 1984): {no_boycott['extra_sent']} and {round(no_boycott['extra_back'])}.",
        "Two nations hosted twice: the United States (1984, 1996) and Australia (1956, 2000). Next two Games skips any that the nation boycotted (1980 or 1984).",
        "West Germany starts in 1968 and the Soviet Union ends in 1988; no codes are merged. Later hosts are left out because athletes cannot be followed reliably after 2016.",
        "Art Competitions and the 1906 Games are left out.",
    ],
)
ss.save(chart, HERE)
