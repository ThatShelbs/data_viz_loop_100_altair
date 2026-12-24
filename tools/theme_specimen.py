"""results/theme_specimen.png: every swatch, the ramps, the type styles and a sample chart."""

from pathlib import Path

import altair as alt
import pandas as pd

from src import slipstream as ss

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 1080


def swatches() -> alt.LayerChart:
    df = pd.DataFrame({"token": list(ss.TOKENS), "hex": list(ss.TOKENS.values())})
    x = alt.X("token:N", sort=None, axis=None, scale=alt.Scale(paddingInner=0.1))
    base = alt.Chart(df, width=WIDTH, height=110)
    return (
        base.mark_rect(stroke=ss.MIST).encode(x, color=alt.Color("hex:N", scale=None))
        + base.mark_text(dy=74, fontSize=14, fontWeight="bold").encode(x, text="token")
        + base.mark_text(dy=92, fontSize=12, color=ss.SLATE).encode(x, text="hex")
    )


def strip(colour_at, label: str) -> alt.Chart:
    n = 200
    df = pd.DataFrame({"i": range(n), "hex": [colour_at(i / (n - 1)) for i in range(n)]})
    return (
        alt.Chart(df, width=WIDTH, height=34, title=section(label))
        .mark_rect()
        .encode(alt.X("i:O", axis=None), color=alt.Color("hex:N", scale=None))
    )


def section(text: str) -> alt.TitleParams:
    return alt.TitleParams(text, fontSize=13, color=ss.SLATE, fontWeight="normal", offset=8)


def meanings() -> alt.LayerChart:
    rows = [("Women", ss.PINE), ("Men", ss.BLUE), ("Summer", ss.BLUE), ("Winter", ss.SKY)]
    rows += [("Gold", ss.INK), ("Silver", ss.BLUE), ("Bronze", ss.SKY)]
    df = pd.DataFrame(rows, columns=["meaning", "hex"])
    x = alt.X("meaning:N", sort=None, axis=None)
    base = alt.Chart(df, width=WIDTH, height=30, title=section("Fixed meanings in all 100 charts"))
    return base.mark_circle(size=320).encode(
        x, color=alt.Color("hex:N", scale=None)
    ) + base.mark_text(dx=18, align="left", fontSize=14).encode(x, text="meaning")


def sample() -> alt.LayerChart:
    df = pd.read_parquet(
        ROOT / "data" / "olympics.parquet", columns=["id", "sex", "year", "season"]
    )
    df = df[(df["season"] == "Summer") & (df["year"] != 1906)]
    n = df.groupby(["year", "sex"])["id"].nunique().rename("athletes").reset_index()
    line = (
        alt.Chart(n, width=WIDTH, height=300, title=section("Sample chart"))
        .mark_line(point=True)
        .encode(
            alt.X("year:Q", title=None, axis=alt.Axis(format="d", grid=False)).scale(
                domain=[1892, 2028]
            ),
            alt.Y("athletes:Q", title="Athletes at each Summer Games", axis=alt.Axis(format=",d")),
            alt.Color("sex:N", scale=ss.fixed(ss.SEX), legend=None),
        )
    )
    last = n[n["year"] == n["year"].max()].assign(
        label=lambda d: d["sex"].map({"F": "Women", "M": "Men"})
    )
    text = (
        alt.Chart(last)
        .mark_text(fontSize=14, fontWeight="bold", align="left", dx=10)
        .encode(
            x="year:Q",
            y="athletes:Q",
            yOffset=alt.value(0),
            text="label",
            color=alt.Color("sex:N", scale=ss.fixed(ss.SEX), legend=None),
        )
    )
    return line + text


def main() -> None:
    ss.enable()
    body = alt.vconcat(
        swatches(),
        strip(ss.ramp_color, "Sequential ramp (data uses the first 85%, dark = more)"),
        strip(ss.diverging_color, "Diverging: blue to cloud to pine"),
        meanings(),
        sample(),
        spacing=34,
    )
    chart = ss.finish(
        body,
        title="Titles state the finding: 26 px bold, ink",
        subtitle=[
            "Subtitles say what, where, when and the units: 15 px, slate.",
            "Axis and legend text is 12 px slate; nothing is set below 11 px.",
        ],
        note="Notes and the source line: 11 px slate.",
    )
    out = ROOT / "scratch" / "specimen"
    out.mkdir(parents=True, exist_ok=True)
    ss.save(chart, out)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "theme_specimen.png").write_bytes((out / "chart.png").read_bytes())


if __name__ == "__main__":
    main()
