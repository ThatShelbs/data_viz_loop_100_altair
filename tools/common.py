"""Paths, ledger and spec helpers shared by the tools. Standard library only, so it loads fast."""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUNDS, RESULTS, SCRATCH = ROOT / "rounds", ROOT / "results", ROOT / "scratch"
REJECTED, CHARTS = ROUNDS / "_rejected", ROOT / "charts"
LEDGER, EVENTS = RESULTS / "ledger.csv", RESULTS / "events.csv"
FILES = ["chart.py", "chart.png", "chart.svg", "facts.json", "insight.md", "prompt.md", "meta.json"]
FAMILIES = [
    "comparison",
    "ranking",
    "distribution",
    "relationship",
    "part-to-whole",
    "change over time",
    "geospatial",
    "flow and network",
    "hierarchy",
    "uncertainty and statistics",
    "unit and pictorial",
    "table and matrix",
    "hybrid",
]
TAGS = [
    "duplicate_chart",
    "duplicate_insight",
    "truth",
    "baseline",
    "palette",
    "text",
    "labelling",
    "clarity",
    "craft",
    "reproducibility",
    "prompt",
]
EVENT_COLUMNS = ["round", "attempt", "step", "verdict", "defect_tags", "seconds", "tokens", "at"]


def round_dir(n: int) -> Path:
    return ROUNDS / f"round_{n:03d}"


def spec_path(n: int) -> Path:
    return SCRATCH / f"round_{n:03d}" / "spec.json"


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def rejected_attempts(n: int) -> int:
    return len(list(REJECTED.glob(f"round_{n:03d}_attempt*")))


def units(spec: dict):
    """Yield every unit view (one mark) in a Vega-Lite spec. A facet's views count once."""
    if "mark" in spec:
        yield spec
    for key in ("layer", "concat", "hconcat", "vconcat"):
        for child in spec.get(key, []):
            yield from units(child)
    if isinstance(spec.get("spec"), dict):
        yield from units(spec["spec"])


def mark_name(unit: dict) -> str:
    mark = unit["mark"]
    return mark if isinstance(mark, str) else mark["type"]


def section(text: str, name: str) -> str | None:
    """Body of the Markdown section whose heading starts with `name`."""
    found = re.search(rf"(?ims)^#+\s*(?:the\s+)?{name}\b[^\n]*\n(.*?)(?=^#+\s|\Z)", text)
    return found.group(1).strip() if found else None


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))
