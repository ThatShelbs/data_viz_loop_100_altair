"""Paths, ledger and spec helpers shared by the tools. Standard library only, so it loads fast."""

import csv
import json
import os
import re
import time
from contextlib import contextmanager
from datetime import datetime
from multiprocessing.connection import Client
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUNDS, RESULTS, SCRATCH = ROOT / "rounds", ROOT / "results", ROOT / "scratch"
REJECTED, CHARTS = ROUNDS / "_rejected", ROOT / "charts"
LEDGER, EVENTS = RESULTS / "ledger.csv", RESULTS / "events.csv"
CLAIMS = RESULTS / "claims.csv"
BUILD_LIMIT = 300  # seconds a competitor has, from tools.brief to tools.submit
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
EVENT_COLUMNS = ["round", "attempt", "step", "verdict", "defect_tags", "rounds_visible", "at"]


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


@contextmanager
def lock(name: str = "state"):
    """One process at a time. Everything that writes shared files or commits holds this."""
    path = SCRATCH / f"{name}.lock"
    path.parent.mkdir(exist_ok=True)
    start = time.monotonic()
    while True:
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            try:
                if time.time() - path.stat().st_mtime > 120:
                    path.unlink(missing_ok=True)
            except OSError:
                pass
            if time.monotonic() - start > 150:
                raise SystemExit(f"could not get the {name} lock") from None
            time.sleep(0.1)
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def record(n: int, step: str, verdict: str = "", tags: str = "", visible: int | str = "") -> None:
    """Append one timed process event. Call while holding the lock."""
    now = datetime.now().isoformat(timespec="seconds")
    values = [n, rejected_attempts(n) + 1, step, verdict, tags, visible, now]
    write_csv(EVENTS, [*read_csv(EVENTS), dict(zip(EVENT_COLUMNS, values))])


def events_of(n: int) -> list[dict]:
    """Events of the current attempt at a round."""
    attempt = str(rejected_attempts(n) + 1)
    return [e for e in read_csv(EVENTS) if e["round"] == str(n) and e["attempt"] == attempt]


def clock(n: int) -> str:
    """How long this build has been running, for display after every tool call."""
    events = events_of(n)
    start = next((e["at"] for e in events if e["step"] == "start"), None)
    if not start or any(e["step"] == "submit" for e in events):
        return ""
    used = int((datetime.now() - datetime.fromisoformat(start)).total_seconds())
    text = f"[round clock {used // 60}:{used % 60:02d} of {BUILD_LIMIT // 60}:00]"
    if used > BUILD_LIMIT:
        text += " OVER TIME: finish what you have and run tools.submit"
    elif used > BUILD_LIMIT - 90:
        text += " last pass: fix defects only, write the texts, submit"
    return text


def pool(job: dict) -> dict:
    """Run a job on a warm worker (see tools.pool)."""
    for wait in (0, 1, 3):
        time.sleep(wait)
        try:
            a = load_json(SCRATCH / "pool.json")
            with Client(("127.0.0.1", a["port"]), authkey=a["key"].encode()) as c:
                c.send(job)
                return c.recv()
        except (OSError, EOFError):
            continue
    raise SystemExit("the worker pool is not running; start it with: python -m tools.pool")
