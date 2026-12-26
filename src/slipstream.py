"""Slipstream: the palette, Altair theme and title/footer/save helpers shared by every round.

    from src import slipstream as ss

    ss.enable()
    chart = alt.Chart(df).mark_bar(color=ss.BLUE).encode(...)
    chart = ss.finish(chart, title="The finding", subtitle="What, where, when, units", note="...")
    ss.save(chart, Path(__file__).parent)

This is the only place colours are defined. Lighten with opacity, never with a new hex.
"""

import json
import os
from pathlib import Path

import altair as alt
import vl_convert as vlc

INK = "#080F22"  # titles, key labels, darkest data
SLATE = "#495970"  # axis text, subtitles, secondary lines
MIST = "#E1E8F0"  # gridlines, context marks, cell borders
CLOUD = "#F5F8FC"  # panels, alternate bands
WHITE = "#FFFFFF"  # background, always
BLUE = "#1859F5"  # primary highlight
SKY = "#65B9FF"  # secondary data
MINT = "#72F0B6"  # tertiary data (fills only)
PINE = "#00664F"  # second highlight, contrast to blue

TOKENS = {
    "ink": INK,
    "slate": SLATE,
    "mist": MIST,
    "cloud": CLOUD,
    "white": WHITE,
    "blue": BLUE,
    "sky": SKY,
    "mint": MINT,
    "pine": PINE,
}
CATEGORICAL = [BLUE, PINE, SKY, MINT, SLATE, INK]
RAMP = [
    "#090E23",
    "#132151",
    "#1B3289",
    "#2043C4",
    "#1660F9",
    "#128AF6",
    "#0BB0E6",
    "#00CFCB",
    "#68E7AB",
    "#BFF6C3",
    "#F6FCFA",
]
DIVERGING = [BLUE, CLOUD, PINE]

# Fixed meanings across all charts
SEX = {"F": PINE, "M": BLUE}
SEASON = {"Summer": BLUE, "Winter": SKY}
MEDAL = {"Gold": INK, "Silver": BLUE, "Bronze": SKY}

FONT = "Segoe UI, Arial, DejaVu Sans, sans-serif"
SOURCE = "Data: olympicAthletes (C. Ismay, CC BY 4.0), from rgriff23 Olympic history and Olympedia"


def _mix(stops: list[str], t: float) -> str:
    t = min(max(float(t), 0.0), 1.0) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    a, b = (([int(s[k : k + 2], 16) for k in (1, 3, 5)]) for s in (stops[i], stops[i + 1]))
    return "#" + "".join(f"{round(x + (y - x) * (t - i)):02X}" for x, y in zip(a, b))


def ramp_color(t: float) -> str:
    """Colour at position t (0 = darkest, 1 = near-white) on the sequential ramp."""
    return _mix(RAMP, t)


def diverging_color(t: float) -> str:
    """Colour at t (0 = blue, 0.5 = cloud, 1 = pine)."""
    return _mix(DIVERGING, t)


def sequential(domain, *, dark_is_more: bool = True, end: float = 0.85, **kwargs) -> alt.Scale:
    """Continuous colour scale on the first 85% of the ramp, dark = more by default."""
    colors = [ramp_color(end * i / 10) for i in range(11)]
    if dark_is_more:
        colors.reverse()
    lo, hi = domain
    stops = [lo + (hi - lo) * i / 10 for i in range(11)]
    return alt.Scale(type="linear", domain=stops, range=colors, interpolate="rgb", **kwargs)


def diverging(domain, **kwargs) -> alt.Scale:
    """Blue to cloud to pine. domain is (low, middle, high)."""
    return alt.Scale(
        type="linear", domain=list(domain), range=DIVERGING, interpolate="rgb", **kwargs
    )


def fixed(mapping: dict[str, str], **kwargs) -> alt.Scale:
    """Categorical scale from a {category: colour} dict such as SEX, SEASON or MEDAL."""
    return alt.Scale(domain=list(mapping), range=list(mapping.values()), **kwargs)


def _theme() -> alt.theme.ThemeConfig:
    header = {
        "labelColor": INK,
        "labelFontSize": 13,
        "labelFontWeight": 600,
        "titleColor": SLATE,
        "titleFontSize": 12,
        "titleFontWeight": "normal",
        "labelAnchor": "start",
        "titleAnchor": "start",
    }
    no_grid = {"grid": False, "domain": True, "domainColor": SLATE, "tickColor": SLATE}
    return {
        "background": WHITE,
        "padding": {"left": 28, "right": 28, "top": 24, "bottom": 20},
        "config": {
            "font": FONT,
            "view": {"stroke": None, "continuousWidth": 1000, "continuousHeight": 560},
            "title": {
                "anchor": "start",
                "frame": "bounds",
                "color": INK,
                "fontSize": 26,
                "fontWeight": "bold",
                "lineHeight": 32,
                "subtitleColor": SLATE,
                "subtitleFontSize": 15,
                "subtitleFontWeight": "normal",
                "subtitleLineHeight": 21,
                "subtitlePadding": 8,
                "offset": 18,
            },
            "axis": {
                "labelColor": SLATE,
                "labelFontSize": 12,
                "titleColor": SLATE,
                "titleFontSize": 12,
                "titleFontWeight": "normal",
                "titlePadding": 10,
                "labelPadding": 6,
                "gridColor": MIST,
                "gridWidth": 1,
                "domain": False,
                "ticks": False,
            },
            "axisXQuantitative": {"grid": True},
            "axisYQuantitative": {"grid": True},
            "axisXTemporal": no_grid,
            "axisYTemporal": no_grid,
            "axisXDiscrete": {"grid": False},
            "axisYDiscrete": {"grid": False},
            "legend": {
                "labelColor": SLATE,
                "labelFontSize": 12,
                "titleColor": SLATE,
                "titleFontSize": 12,
                "titleFontWeight": "normal",
                "symbolStrokeWidth": 2,
                "gradientStrokeColor": MIST,
            },
            "header": header,
            "text": {"color": INK, "fontSize": 12, "font": FONT},
            "bar": {"color": BLUE},
            "rect": {"color": BLUE},
            "area": {"color": BLUE},
            "arc": {"color": BLUE, "stroke": WHITE},
            "line": {"color": BLUE, "strokeWidth": 2.5},
            "trail": {"color": BLUE},
            "point": {"color": BLUE, "filled": True, "size": 60},
            "circle": {"color": BLUE, "opacity": 1},
            "square": {"color": BLUE, "opacity": 1},
            "tick": {"color": BLUE},
            "rule": {"color": SLATE},
            "geoshape": {"color": MIST, "stroke": WHITE},
            "boxplot": {"box": {"color": BLUE}, "median": {"color": WHITE}},
            "errorbar": {"color": SLATE},
            "errorband": {"color": BLUE},
            "range": {
                "category": CATEGORICAL,
                "ordinal": [ramp_color(0.85 * (1 - i / 8)) for i in range(9)],
                "heatmap": [ramp_color(0.85 * (1 - i / 10)) for i in range(11)],
                "ramp": [ramp_color(0.85 * (1 - i / 10)) for i in range(11)],
                "diverging": [diverging_color(i / 10) for i in range(11)],
            },
        },
    }


def enable() -> None:
    """Register and switch on the theme. Call once, before building the chart."""
    alt.theme.register("slipstream", enable=True)(_theme)


def _lines(text) -> list[str]:
    return [text] if isinstance(text, str) else list(text or [])


def finish(chart, *, title, subtitle=None, note=None):
    """Add the title block and the standard footer. Every text takes a string or a list of lines.

    Call it once, last. Lines are not wrapped for you: pass a list to break a long one.
    """
    head = alt.TitleParams(text=_lines(title), subtitle=_lines(subtitle))
    foot = alt.TitleParams(
        text=[*_lines(note), SOURCE],
        orient="bottom",
        anchor="start",
        color=SLATE,
        fontSize=11,
        fontWeight="normal",
        lineHeight=16,
        offset=18,
    )
    return alt.vconcat(alt.vconcat(chart).properties(title=head)).properties(title=foot)


def save(chart, round_dir) -> None:
    """Write chart.png (2x) and chart.svg into round_dir."""
    out = Path(round_dir)
    spec = chart.to_json(indent=None)
    svg = vlc.vegalite_to_svg(spec)
    (out / "chart.svg").write_text(svg, encoding="utf-8", newline="\n")
    (out / "chart.png").write_bytes(vlc.svg_to_png(svg, scale=2))
    # The validator and the metrics read the compiled spec from here; rounds can ignore it.
    if dump := os.environ.get("SLIPSTREAM_SPEC_OUT"):
        Path(dump).write_text(json.dumps(json.loads(spec)), encoding="utf-8")
