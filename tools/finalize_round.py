"""Accept a round that QA passed: python -m tools.finalize_round 42 --model <model id>

Formats, re-validates, measures, writes the ledger row, then rebuilds the registry, the contact
sheet and the gallery copy, and commits.
"""

import argparse
import re
import shutil
import subprocess
import sys
from datetime import datetime

from tools import contact_sheet, registry
from tools.code_metrics import metrics
from tools.common import CHARTS, EVENTS, LEDGER, ROOT, SCRATCH, load_json, read_csv
from tools.common import rejected_attempts, round_dir, write_csv
from tools.validate_round import validate

TRAILER = "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>"


def git(*args: str) -> None:
    subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True)


def total(events: list[dict], key: str) -> str:
    values = [float(e[key]) for e in events if e["step"] == "build" and e[key]]
    return f"{sum(values):.0f}" if values else ""


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("--model", required=True)
    p.add_argument("--no-commit", action="store_true")
    a = p.parse_args()
    n, rows = a.round, read_csv(LEDGER)
    if n != len(rows) + 1 and n != 0:
        raise SystemExit(f"next round is {len(rows) + 1}, not {n}")
    events = [e for e in read_csv(EVENTS) if int(e["round"]) == n]
    if not any(e["step"] == "qa" and e["verdict"] == "pass" for e in events[-1:]):
        raise SystemExit("the last recorded event for this round is not a QA pass")

    home = round_dir(n)
    ruff = [sys.executable, "-m", "ruff", "format", "-q", "--line-length", "100"]
    subprocess.run([*ruff, str(home / "chart.py")], check=True)
    report = validate(n)
    if report.fails:
        raise SystemExit("validation failed:\n" + "\n".join(report.fails))

    meta, size = load_json(home / "meta.json"), metrics(n)
    tags = [t for e in events for t in e["defect_tags"].split(";") if t]
    row = {
        "round": n,
        "chart_type": meta["chart_type"],
        "chart_family": meta["chart_family"],
        "signature": meta["signature"],
        "insight_headline": meta["insight_headline"],
        "builds_on": ";".join(map(str, meta["builds_on"])),
        "best_prior_insight": meta["best_prior_insight"],
        "best_prior_chart": meta["best_prior_chart"],
        "claims_to_beat_them": meta["claims_to_beat_them"]["value"],
        **size,
        "rows_plotted": meta["rows_plotted"],
        "custom_layout": meta["custom_layout"],
        "columns_used": ";".join(meta["columns_used"]),
        "qa_cycles": sum(e["step"] == "qa" for e in events),
        "defect_tags": ";".join(dict.fromkeys(tags)),
        "rejected_attempts": rejected_attempts(n),
        "script_runtime_s": (SCRATCH / home.name / "runtime.txt").read_text(encoding="utf-8"),
        "agent_duration_s": total(events, "seconds"),
        "agent_tokens": total(events, "tokens"),
        "model_id": a.model,
        "finished_at": datetime.now().isoformat(timespec="seconds"),
    }
    write_csv(LEDGER, [*rows, row])
    registry.build()
    contact_sheet.build(only_last=True)
    CHARTS.mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", meta["chart_type"].lower()).strip("-")[:60]
    shutil.copyfile(home / "chart.png", CHARTS / f"{n:03d}_{slug}.png")
    if not a.no_commit:
        git("add", "rounds", "results", "charts")
        git("commit", "-m", f"round {n:03d}: {meta['chart_type']}\n\n{TRAILER}")
    print(f"round {n:03d} accepted: {meta['chart_type']} | {len(rows) + 1} of 100")


if __name__ == "__main__":
    main()
