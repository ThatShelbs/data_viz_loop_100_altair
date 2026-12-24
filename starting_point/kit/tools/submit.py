"""Hand a round to review: python -m tools.submit 42

Formats chart.py, re-runs it on a fresh audited worker and applies every mechanical check. If all
pass, the round clock stops and the round is ready for QA.
"""

import subprocess
import sys

from tools.common import CLAIMS, clock, load_json, lock, read_csv, record, round_dir
from tools.validate_round import validate


def main() -> int:
    n = int(sys.argv[1])
    path = str(round_dir(n) / "chart.py")
    ruff = [sys.executable, "-m", "ruff", "format", "-q", "--line-length", "100", path]
    subprocess.run(ruff, check=False)
    r = validate(n)
    if not r.fails:
        mine = [c for c in read_csv(CLAIMS) if c["round"] == str(n) and c["state"] == "open"]
        built = load_json(round_dir(n) / "meta.json")["chart_type"]
        if not mine or mine[-1]["chart_type"].lower() != built.lower():
            r.fail(f"chart_type {built!r} is not the one you claimed; run tools.claim again")
    for text in [f"FAIL {t}" for t in r.fails] + [f"NOTE {t}" for t in r.notes]:
        print(text)
    if not r.fails:
        with lock():
            record(n, "submit")
    print(f"round {n:03d}: {'NOT SUBMITTED' if r.fails else 'SUBMITTED'} {clock(n)}")
    return bool(r.fails)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
