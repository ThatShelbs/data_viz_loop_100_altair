"""Throwaway pipeline test."""

import json
from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

HERE = Path(__file__).resolve().parent
ss.enable()

df = pd.read_parquet("data/olympics.parquet", columns=["id", "sex", "year", "season"])
df = df[(df["season"] == "Summer") & (df["year"] != 1906)]
n = df.groupby(["year", "sex"])["id"].nunique().unstack(fill_value=0)
share = (n["F"] / n.sum(axis=1)).rename("share").reset_index()
first, last = share.iloc[0], share.iloc[-1]
facts = {"share_1896": round(float(first["share"]), 3), "share_2024": round(float(last["share"]), 3)}
(HERE / "facts.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")

base = alt.Chart(share, width=1000, height=460).encode(
    alt.X("year:Q", title=None, axis=alt.Axis(format="d", grid=False)).scale(domain=[1892, 2028]),
    alt.Y("share:Q", title="Women, share of athletes", axis=alt.Axis(format="%")).scale(domain=[0, 0.6]),
)
label = (
    alt.Chart(share.tail(1))
    .mark_text(dy=-16, fontSize=14, fontWeight="bold", color=ss.PINE)
    .encode(x="year:Q", y="share:Q", text=alt.Text("share:Q", format=".0%"))
)
chart = base.mark_area(color=ss.PINE, opacity=0.25) + base.mark_line(color=ss.PINE) + label
chart = ss.finish(
    chart,
    title=f"Women went from none to {last['share']:.0%} of Summer Olympians",
    subtitle="Share of athletes at each Summer Games who were women, 1896 to 2024",
    note="Excludes the 1906 Intercalated Games.",
)
ss.save(chart, HERE)
