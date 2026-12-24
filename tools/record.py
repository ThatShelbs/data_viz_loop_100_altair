"""Append one process event to results/events.csv. Only the orchestrator runs this.

python -m tools.record 42 build --seconds 410 --tokens 88000
python -m tools.record 42 validate --verdict fail --tags palette,text
python -m tools.record 42 qa --verdict revise --tags labelling --seconds 95 --tokens 41000
python -m tools.record 42 reject        # archive the folder after a reject
"""

import argparse
import shutil
from datetime import datetime

from tools.common import EVENT_COLUMNS, EVENTS, REJECTED, TAGS, read_csv, rejected_attempts
from tools.common import round_dir, write_csv


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("step", choices=["build", "validate", "qa", "reject"])
    p.add_argument("--verdict", default="", choices=["", "pass", "fail", "revise", "reject"])
    p.add_argument("--tags", default="")
    p.add_argument("--seconds", default="")
    p.add_argument("--tokens", default="")
    a = p.parse_args()
    tags = [t for t in a.tags.split(",") if t]
    if unknown := set(tags) - set(TAGS):
        raise SystemExit(f"unknown defect tags: {sorted(unknown)}")
    attempt = rejected_attempts(a.round) + 1
    now = datetime.now().isoformat(timespec="seconds")
    values = [a.round, attempt, a.step, a.verdict, ";".join(tags), a.seconds, a.tokens, now]
    write_csv(EVENTS, [*read_csv(EVENTS), dict(zip(EVENT_COLUMNS, values))])
    if a.step == "reject":
        target = REJECTED / f"round_{a.round:03d}_attempt{attempt}"
        shutil.move(round_dir(a.round), target)
        print(f"archived as {target.name}")


if __name__ == "__main__":
    main()
