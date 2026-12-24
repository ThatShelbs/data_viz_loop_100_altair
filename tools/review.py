"""Record a QA verdict and act on it. Only the reviewer of the round runs this.

    python -m tools.review 42 pass
    python -m tools.review 42 revise --tags truth,labelling
    python -m tools.review 42 reject --tags duplicate_chart

pass accepts the round: metrics, ledger, registry, contact sheet, gallery copy, commit.
reject archives the folder and frees its claim.
"""

import argparse
import re
import shutil
import subprocess
from datetime import datetime

from tools import contact_sheet, registry
from tools.code_metrics import metrics
from tools.common import CHARTS, CLAIMS, EVENTS, LEDGER, REJECTED, ROOT, SCRATCH, TAGS, events_of
from tools.common import load_json, lock, read_csv, record, rejected_attempts, round_dir, write_csv

MODEL = "claude-opus-5-6"
TRAILER = "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"


def git(*args: str) -> None:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    if done.returncode:
        raise SystemExit(f"git {args[0]} failed: {done.stderr.strip()[-400:]}")


def seconds(events: list[dict], first: str, last: str) -> int | str:
    times = {e["step"]: datetime.fromisoformat(e["at"]) for e in reversed(events)}
    if first not in times or last not in times:
        return ""
    return int((times[last] - times[first]).total_seconds())


def accept(n: int) -> None:
    home, rows = round_dir(n), read_csv(LEDGER)
    meta, size = load_json(home / "meta.json"), metrics(n)
    record(n, "accept")
    everything = [e for e in read_csv(EVENTS) if e["round"] == str(n)]
    this = events_of(n)
    tags = [t for e in everything for t in e["defect_tags"].split(";") if t]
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
        "rounds_visible": next((e["rounds_visible"] for e in this if e["step"] == "start"), ""),
        "accepted_order": len(rows) + 1,
        **size,
        "rows_plotted": meta["rows_plotted"],
        "custom_layout": meta["custom_layout"],
        "columns_used": ";".join(meta["columns_used"]),
        "qa_cycles": sum(e["step"] == "qa" for e in this),
        "defect_tags": ";".join(dict.fromkeys(tags)),
        "rejected_attempts": rejected_attempts(n),
        "script_runtime_s": (SCRATCH / home.name / "runtime.txt").read_text(encoding="utf-8"),
        "build_s": seconds(this, "start", "submit"),
        "round_s": seconds(this, "start", "accept"),
        "model_id": MODEL,
        "finished_at": datetime.now().isoformat(timespec="seconds"),
    }
    write_csv(LEDGER, sorted([*rows, row], key=lambda r: int(r["round"])))
    registry.build()
    contact_sheet.build(only_round=n)
    CHARTS.mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", meta["chart_type"].lower()).strip("-")[:60]
    shutil.copyfile(home / "chart.png", CHARTS / f"{n:03d}_{slug}.png")
    git("add", f"rounds/{home.name}", "results", "charts")
    git("commit", "-q", "-m", f"round {n:03d}: {meta['chart_type']}\n\n{TRAILER}")
    print(f"round {n:03d} accepted: {meta['chart_type']} | {len(rows) + 1} of 100")


def reject(n: int) -> None:
    REJECTED.mkdir(exist_ok=True)
    target = REJECTED / f"round_{n:03d}_attempt{rejected_attempts(n) + 1}"
    shutil.move(round_dir(n), target)
    claims = read_csv(CLAIMS)
    for c in claims:
        if c["round"] == str(n):
            c["state"] = "freed"
    if claims:
        write_csv(CLAIMS, claims)
    print(f"round {n:03d} rejected, archived as {target.name}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("verdict", choices=["pass", "revise", "reject"])
    p.add_argument("--tags", default="")
    a = p.parse_args()
    tags = [t for t in re.split(r"[,; ]+", a.tags) if t]
    if unknown := set(tags) - set(TAGS):
        raise SystemExit(f"unknown tags {sorted(unknown)}; use {TAGS}")
    if a.verdict != "pass" and not tags:
        raise SystemExit("give at least one defect tag")
    with lock():
        if any(r["round"] == str(a.round) for r in read_csv(LEDGER)):
            raise SystemExit("this round is already accepted")
        last = [e for e in events_of(a.round) if e["step"] in {"submit", "qa"}][-1:]
        if a.verdict == "pass" and (not last or last[0]["step"] != "submit"):
            raise SystemExit("nothing new was submitted for this round")
        record(a.round, "qa", a.verdict, ";".join(tags))
        if a.verdict == "pass":
            accept(a.round)
        elif a.verdict == "reject":
            reject(a.round)
        else:
            print(f"round {a.round:03d}: revise recorded")


if __name__ == "__main__":
    main()
