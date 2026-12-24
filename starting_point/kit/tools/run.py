"""Run code for a round on a warm worker. Loading pandas and Altair yourself is 100x slower.

    python -m tools.run 42 - <<'EOF'        query from stdin (or give a .py file)
    python -m tools.run 42 chart            render rounds/round_042/chart.py and check the image

Queries start with pd, np, alt, ss (slipstream) and the tables olympics, medal_table, editions and
noc already loaded. Print what you need. `chart` also writes scratch/round_042/chart_half.png.
"""

import sys
from pathlib import Path

from tools.common import SCRATCH, clock, pool
from tools.validate_round import validate


def main() -> int:
    n, what = int(sys.argv[1]), sys.argv[2]
    (SCRATCH / f"round_{n:03d}").mkdir(parents=True, exist_ok=True)
    if what == "chart":
        r = validate(n, fresh=False)
        for text in [f"FAIL {t}" for t in r.fails] + [f"NOTE {t}" for t in r.notes]:
            print(text)
        print("rendered" if not r.fails else "fix the FAIL lines", clock(n))
        return bool(r.fails)
    code = sys.stdin.read() if what == "-" else Path(what).read_text(encoding="utf-8")
    result = pool({"kind": "code", "name": f"round_{n:03d}", "code": code})
    text = result["out"].rstrip()
    print(text if len(text) < 20_000 else text[:20_000] + "\n... output cut at 20,000 characters")
    print(f"({result['seconds']:.1f} s)", clock(n))
    return not result["ok"]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    sys.exit(main())
