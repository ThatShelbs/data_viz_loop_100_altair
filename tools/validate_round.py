"""Mechanical gate for one round: python -m tools.validate_round 42

Re-runs chart.py on a fresh, audited worker, then checks files, imports, data access, colours, text size,
canvas, zero baselines, meta.json, insight.md and prompt.md. Exit code 0 means pass.
FAIL lines block the round. NOTE lines are for the reviewer to judge by eye.
"""

import ast
import html
import math
import re
import sys
from functools import lru_cache
from xml.etree import ElementTree

from PIL import Image, ImageFont

from tools.common import FAMILIES, FILES, LEDGER, ROOT, SCRATCH, events_of, load_json, read_csv
from tools.common import pool, round_dir, section, spec_path, units

LIBRARIES = {"numpy", "pandas", "scipy", "altair", "src"}
PATH_WORDS = (
    r"(?:^|[\\/])(?:rounds|results|sealed|starting_point|tools|scratch|charts|judging)[\\/]"
)
META = {
    "round": int,
    "chart_type": str,
    "chart_family": str,
    "signature": str,
    "insight_headline": str,
    "builds_on": list,
    "best_prior_insight": (int, type(None)),
    "best_prior_chart": (int, type(None)),
    "claims_to_beat_them": dict,
    "columns_used": list,
    "marks_used": list,
    "rows_plotted": int,
    "custom_layout": bool,
    "non_zero_axes": list,
}


class Report:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.notes: list[str] = []

    def fail(self, text: str) -> None:
        self.fails.append(text)

    def note(self, text: str) -> None:
        self.notes.append(text)


def palette() -> tuple[dict[str, str], list[list[tuple[int, ...]]]]:
    """Read the tokens and ramps from slipstream.py without importing Altair."""
    names: dict[str, object] = {}
    for node in ast.parse((ROOT / "src" / "slipstream.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            value = node.value
            if isinstance(value, ast.Constant):
                names[node.targets[0].id] = value.value
            elif isinstance(value, ast.List):
                names[node.targets[0].id] = [
                    names[e.id] if isinstance(e, ast.Name) else e.value for e in value.elts
                ]
    tokens = {n.lower(): v for n, v in names.items() if isinstance(v, str) and v[:1] == "#"}
    ramps = [[rgb(c) for c in names[k]] for k in ("RAMP", "DIVERGING")]
    return tokens, ramps


def rgb(color: str) -> tuple[int, ...] | None:
    color = {"white": "#FFFFFF", "black": "#000000"}.get(color.lower(), color)
    if re.fullmatch(r"#[0-9A-Fa-f]{3}", color):
        color = "#" + "".join(c * 2 for c in color[1:])
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        return tuple(int(color[i : i + 2], 16) for i in (1, 3, 5))
    if m := re.match(r"rgba?\(\s*(\d+)\D+(\d+)\D+(\d+)", color):
        return tuple(int(v) for v in m.groups())
    return None


def on_ramp(c: tuple[int, ...], stops: list[tuple[int, ...]], tolerance: float = 3.0) -> bool:
    for a, b in zip(stops, stops[1:]):
        d = [y - x for x, y in zip(a, b)]
        t = sum((v - x) * k for v, x, k in zip(c, a, d)) / (sum(k * k for k in d) or 1)
        t = min(max(t, 0), 1)
        if max(abs(v - (x + k * t)) for v, x, k in zip(c, a, d)) <= tolerance:
            return True
    return False


def normalise(svg: str) -> str:
    """Drop the element ids that the renderer numbers differently on every run."""
    return re.sub(r"\b(clip|gradient_)\d+", r"\1", svg)


def check_code(n: int, r: Report) -> None:
    source = (round_dir(n) / "chart.py").read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return r.fail(f"chart.py does not parse: {e}")
    for node in ast.walk(tree):
        modules = []
        if isinstance(node, ast.Import):
            modules = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""]
            if modules == ["src"] and [a.name for a in node.names] != ["slipstream"]:
                r.fail("chart.py may import only slipstream from src")
        for m in modules:
            top = m.split(".")[0]
            if top not in LIBRARIES and top not in sys.stdlib_module_names:
                r.fail(f"import not allowed: {m}")
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            text = node.value
            if re.search(r"#[0-9A-Fa-f]{6}\b", text):
                r.fail(f"raw hex colour in chart.py: {text[:40]!r}; use slipstream names")
            if len(text) < 200 and re.search(PATH_WORDS, text + "/"):
                r.fail(f"path outside data/ in chart.py: {text!r}")
            if re.match(r"(https?|file)://", text):
                r.fail(f"URL in chart.py: {text[:60]!r}")


def render(n: int, r: Report, fresh: bool) -> bool:
    """Run chart.py on a warm worker. A fresh worker is audited and must reproduce the SVG."""
    home, work = round_dir(n), SCRATCH / f"round_{n:03d}"
    work.mkdir(parents=True, exist_ok=True)
    svg = home / "chart.svg"
    before = normalise(svg.read_text(encoding="utf-8")) if svg.exists() else None
    result = pool({"kind": "chart", "name": home.name, "fresh": fresh})
    if result["out"].strip():
        print(result["out"].strip()[-3000:])
    if not result["ok"]:
        r.fail("chart.py failed (output above)")
        return False
    if not (svg.exists() and (home / "chart.png").exists()):
        r.fail("chart.py did not write chart.svg and chart.png; use slipstream.save")
        return False
    (work / "runtime.txt").write_text(f"{result['seconds']:.1f}", encoding="utf-8")
    for problem in result["problems"]:
        r.fail(f"chart.py {problem}")
    if fresh and before is not None and normalise(svg.read_text(encoding="utf-8")) != before:
        r.fail("re-running chart.py gave a different chart.svg: stale output or not deterministic")
    im = Image.open(home / "chart.png")
    half = im.resize((im.width // 4, im.height // 4), Image.Resampling.LANCZOS)
    half.save(work / "chart_half.png")
    return True


def boxes(svg: str) -> list[tuple[str, tuple[float, ...]]]:
    """Every visible text with its bounding box in canvas pixels."""
    found = []

    def times(m, k):
        a, b, c, d, e, f = m
        g, h, i, j, x, y = k
        return (
            a * g + c * h,
            b * g + d * h,
            a * i + c * j,
            b * i + d * j,
            a * x + c * y + e,
            b * x + d * y + f,
        )

    def matrix(text: str):
        m = (1, 0, 0, 1, 0, 0)
        for name, values in re.findall(r"(\w+)\(([^)]*)\)", text or ""):
            v = [float(x) for x in re.split(r"[ ,]+", values.strip())]
            if name == "translate":
                m = times(m, (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0))
            elif name == "rotate":
                c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
                m = times(m, (c, s, -s, c, 0, 0))
            elif name == "scale":
                m = times(m, (v[0], 0, 0, v[-1], 0, 0))
        return m

    def add(text: str, m, node, dy: float) -> None:
        size = float((node.get("font-size") or "11px").removesuffix("px"))
        bold = (node.get("font-weight") or "") in {"bold", "600", "700", "800"}
        width = font(size, bold).getlength(text)
        left = {"middle": -width / 2, "end": -width}.get(node.get("text-anchor"), 0)
        corners = [
            (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])
            for x in (left, left + width)
            for y in (dy - 0.72 * size, dy + 0.02 * size)
        ]
        xs, ys = zip(*corners)
        found.append((text, (min(xs), min(ys), max(xs), max(ys))))

    def walk(node, m) -> None:
        if float(node.get("opacity") or 1) == 0:
            return
        m = times(m, matrix(node.get("transform")))
        tag = node.tag.rsplit("}", 1)[-1]
        if tag == "text":
            spans = [c for c in node if c.tag.endswith("tspan")]
            dy = 0.0
            for part in spans or [node]:
                dy += float(part.get("dy") or 0) if spans else 0
                if part.text and part.text.strip():
                    add(part.text.strip(), m, node, dy)
        for child in node:
            if tag != "text":
                walk(child, m)

    walk(ElementTree.fromstring(svg), (1, 0, 0, 1, 0, 0))
    return found


@lru_cache(maxsize=64)
def font(size: float, bold: bool):
    for name in ("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def check_layout(n: int, r: Report) -> None:
    """Notes, not failures: text that seems to collide with other text or leave the canvas."""
    svg = (round_dir(n) / "chart.svg").read_text(encoding="utf-8")
    width, height = (
        float(v) for v in re.search(r'width="([\d.]+)" height="([\d.]+)"', svg).groups()
    )
    items = boxes(svg)
    hits, outside = [], []
    for i, (text, (x0, y0, x1, y1)) in enumerate(items):
        if x0 < -1 or y0 < -1 or x1 > width + 1 or y1 > height + 1:
            outside.append(text)
        for other, (u0, v0, u1, v1) in items[i + 1 :]:
            if min(x1, u1) - max(x0, u0) > 1.5 and min(y1, v1) - max(y0, v0) > 1.5:
                hits.append(f"{text[:32]!r} / {other[:32]!r}")
    for label, found in (("texts may overlap", hits), ("text may leave the canvas", outside)):
        if found:
            more = f" and {len(found) - 6} more" if len(found) > 6 else ""
            r.note(f"{label}: {'; '.join(map(str, found[:6]))}{more}")


def check_svg(n: int, r: Report) -> None:
    svg = (round_dir(n) / "chart.svg").read_text(encoding="utf-8")
    width, height = (
        float(v) for v in re.search(r'width="([\d.]+)" height="([\d.]+)"', svg).groups()
    )
    if not (1000 <= width <= 1600 and 600 <= height <= 1600):
        r.fail(f"canvas is {width:.0f} x {height:.0f}; allowed 1000-1600 wide, 600-1600 tall")
    png = Image.open(round_dir(n) / "chart.png").size
    if abs(png[0] - 2 * width) > 3 or abs(png[1] - 2 * height) > 3:
        r.fail(f"chart.png is {png[0]} x {png[1]}, not 2x the SVG; use slipstream.save")

    tokens, ramps = palette()
    swatches = {rgb(v) for v in tokens.values()}
    found = set(re.findall(r'(?:fill|stroke|stop-color|flood-color)="([^"]+)"', svg))
    found |= set(re.findall(r"(?:fill|stroke|stop-color)\s*:\s*([^;\"]+)", svg))
    for color in sorted(found):
        if color in {"none", "transparent"} or color.startswith("url("):
            continue
        value = rgb(color)
        if value is None or not (value in swatches or any(on_ramp(value, s) for s in ramps)):
            r.fail(f"colour not in the Slipstream palette: {color}")

    light = {rgb(tokens["sky"]), rgb(tokens["mint"]), rgb(tokens["mist"]), rgb(tokens["cloud"])}
    texts = re.findall(r"<text([^>]*)>(.*?)</text>", svg, re.S)
    for attributes, body in texts:
        body = html.unescape(re.sub(r"<[^>]+>", "", body)).strip()
        size = re.search(r'font-size="([\d.]+)px"', attributes)
        fill = re.search(r'fill="([^"]+)"', attributes)
        if size and float(size[1]) < 11:
            r.fail(f"text below 11 px ({size[1]} px): {body[:50]!r}")
        if fill and rgb(fill[1]) in light:
            r.fail(f"text set in a colour too light to read: {body[:50]!r}")
        if re.search(
            r"(?i:count of records)|\bnull\b|\bNaN\b|\bundefined\b|<NA>|\b[a-z]+_[a-z_]+\b", body
        ):
            r.fail(f"default field name or missing value shown as text: {body[:60]!r}")
        if re.search(r"\bround[ _]\d", body, re.I):
            r.note(f"text may identify the round: {body[:60]!r}")
    r.fails = list(dict.fromkeys(r.fails))
    if not any("olympicAthletes (C. Ismay" in t[1] for t in texts):
        r.fail("the standard footer is missing; use slipstream.finish")


def check_axes(n: int, declared: list, r: Report) -> None:
    """Zero baselines: read real axis ranges from the SVG, and overrides from the spec."""
    svg = (round_dir(n) / "chart.svg").read_text(encoding="utf-8")
    for label in sorted(set(re.findall(r'aria-label="([XY]-axis[^"]*)"', svg))):
        label = html.unescape(label)
        m = re.search(r"for a (\w+) scale with values from (.+) to (.+)$", label)
        if not m or m[1] in {"time", "utc", "discrete", "band", "point", "ordinal"}:
            continue
        if m[1] in {"log", "symlog"}:
            r.fail(f"log scale: {label}")
            continue
        ends = [
            re.search(r"-?[\d.]+(?:e[+-]?\d+)?", v.replace("\u2212", "-").replace(",", ""))
            for v in m.groups()[1:]
        ]
        if not all(ends):
            r.note(f"could not read the range of this axis, check it by eye: {label}")
        elif float(ends[0][0]) * float(ends[1][0]) > 0:
            if declared:
                r.note(f"axis without zero, must be one declared in non_zero_axes: {label}")
            else:
                r.fail(f"axis does not include zero: {label}")

    names = {str(d.get("field", "")).lower() for d in declared if isinstance(d, dict)}
    for unit in units(load_json(spec_path(n))):
        for channel in ("x", "y"):
            enc = unit.get("encoding", {}).get(channel, {})
            scale = enc.get("scale") or {}
            if enc.get("type") != "quantitative":
                continue
            field = str(enc.get("field", enc.get("title", "")))
            if scale.get("type") in {"log", "symlog"}:
                r.fail(f"log scale on {channel}: {field}")
            domain = scale.get("domain")
            cut = isinstance(domain, list) and all(isinstance(v, (int, float)) for v in domain)
            cut = cut and min(domain) * max(domain) > 0
            cut = cut or scale.get("zero") is False or (scale.get("domainMin") or 0) > 0
            if cut and field.lower() not in names:
                if enc.get("axis", 1) is None:
                    r.note(f"{channel} position '{field}' has no axis and its domain leaves out 0")
                else:
                    r.fail(f"{channel} axis '{field}' leaves out 0 and is not in non_zero_axes")
    r.fails = list(dict.fromkeys(r.fails))
    r.notes = list(dict.fromkeys(r.notes))


def visible(n: int) -> int:
    """How many accepted rounds this attempt was shown when it started."""
    return next((int(e["rounds_visible"]) for e in events_of(n) if e["step"] == "start"), 0)


def check_meta(n: int, r: Report) -> dict:
    try:
        meta = load_json(round_dir(n) / "meta.json")
    except ValueError as e:
        r.fail(f"meta.json is not valid JSON: {e}")
        return {}
    for key, kind in META.items():
        if key not in meta:
            r.fail(f"meta.json: missing {key}")
        elif not isinstance(meta[key], kind) or (kind is int and isinstance(meta[key], bool)):
            r.fail(f"meta.json: {key} has the wrong type ({type(meta[key]).__name__})")
    if extra := set(meta) - set(META):
        r.fail(f"meta.json: unknown keys {sorted(extra)}")
    if meta.get("round") != n:
        r.fail(f"meta.json: round is {meta.get('round')}, expected {n}")
    if meta.get("chart_family") not in FAMILIES:
        r.fail(f"meta.json: chart_family must be one of {FAMILIES}")
    claim = meta.get("claims_to_beat_them")
    if not (isinstance(claim, dict) and isinstance(claim.get("value"), bool) and claim.get("why")):
        r.fail('meta.json: claims_to_beat_them must be {"value": bool, "why": "one sentence"}')
    accepted = {int(row["round"]) for row in read_csv(LEDGER)} - {n}
    for key in ("best_prior_insight", "best_prior_chart"):
        value = meta.get(key)
        if (value is None and visible(n)) or (value is not None and value not in accepted):
            r.fail(f"meta.json: {key} must be an accepted round (null only if you saw none)")
    if not all(b in accepted for b in meta.get("builds_on") or []):
        r.fail("meta.json: builds_on must list accepted round numbers")
    for d in meta.get("non_zero_axes") or []:
        ok = isinstance(d, dict) and d.get("field")
        if not ok or d.get("reason") not in {"time", "rank", "geographic"}:
            r.fail(f"meta.json: non_zero_axes entry needs field and a valid reason: {d}")
    name = re.sub(r"\W+", " ", str(meta.get("chart_type", ""))).strip().lower()
    for row in read_csv(LEDGER):
        used = re.sub(r"\W+", " ", row["chart_type"]).strip().lower()
        if used == name and int(row["round"]) != n:
            r.fail(f"chart_type already used in round {row['round']}: {row['chart_type']}")
    return meta


def check_text(n: int, r: Report) -> None:
    home = round_dir(n)
    try:
        if not load_json(home / "facts.json"):
            r.fail("facts.json is empty")
    except ValueError as e:
        r.fail(f"facts.json is not valid JSON: {e}")
    insight = (home / "insight.md").read_text(encoding="utf-8")
    parts = {k: section(insight, k) for k in ("Headline", "Insight", "So what", "Evidence")}
    parts |= {k: section(insight, k) for k in ("Caveats", "Builds on")}
    if missing := [k for k, v in parts.items() if not v]:
        r.fail(f"insight.md: missing or empty sections {missing}; use '## Headline' and so on")
    for key, limit in (("Headline", 20), ("Insight", 120)):
        if parts[key] and len(parts[key].split()) > limit:
            r.fail(f"insight.md: {key} has {len(parts[key].split())} words, the limit is {limit}")
    if parts["Headline"] and not re.search(r"\d", parts["Headline"]):
        r.note("the headline has no digit; check that it states a number")
    if "```" in (home / "prompt.md").read_text(encoding="utf-8"):
        r.fail("prompt.md contains a code block")


def validate(n: int, fresh: bool = True) -> Report:
    """All checks. fresh=False is the quick look at a draft: code, image, colours and axes only."""
    r = Report()
    home = round_dir(n)
    if not (home / "chart.py").exists():
        r.fail(f"{home.name}/chart.py does not exist")
        return r
    check_code(n, r)
    ran = render(n, r, fresh)
    if not fresh:
        if ran:
            check_svg(n, r)
            check_layout(n, r)
            meta = round_dir(n) / "meta.json"
            declared = load_json(meta).get("non_zero_axes") if meta.exists() else []
            check_axes(n, declared or [], r)
        return r
    if missing := [f for f in FILES if not (home / f).exists()]:
        r.fail(f"missing files: {missing}")
        return r
    meta = check_meta(n, r)
    check_text(n, r)
    if ran:
        check_svg(n, r)
        check_layout(n, r)
        check_axes(n, meta.get("non_zero_axes") or [], r)
    return r


def main() -> None:
    n = int(sys.argv[1])
    r = validate(n)
    for text in r.fails:
        print("FAIL", text)
    for text in r.notes:
        print("NOTE", text)
    print(f"round {n:03d}: {'FAIL' if r.fails else 'PASS'}")
    sys.exit(bool(r.fails))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
