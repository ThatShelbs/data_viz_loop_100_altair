"""Start a round: python -m tools.brief 42

Starts the round clock and prints everything a competitor needs to know about the game so far.
"""

import sys
from datetime import datetime

from tools.claim import open_claims
from tools.common import LEDGER, RESULTS, clock, events_of, lock, read_csv, record, round_dir
from tools.review import reject

ABANDONED = 900  # seconds after which a second brief means the first competitor is gone


def main() -> None:
    n = int(sys.argv[1])
    with lock():
        rows = read_csv(LEDGER)
        started = [e["at"] for e in events_of(n) if e["step"] == "start"]
        if started and (datetime.now() - datetime.fromisoformat(started[0])).seconds > ABANDONED:
            record(n, "abandoned")
            round_dir(n).mkdir(exist_ok=True)
            reject(n)
            started = []
        if not started:
            record(n, "start", visible=len(rows))
    print(f"Round {n}. Accepted so far: {len(rows)}. {clock(n)}\n")
    registry = RESULTS / "REGISTRY.md"
    print(registry.read_text(encoding="utf-8") if rows else "Nothing accepted yet: no history.")
    claims = [c for c in open_claims() if c["round"] != str(n)]
    print("## In progress now (claimed, not yet accepted; just as off-limits as the registry)\n")
    for c in claims:
        print(f"- {int(c['round']):03d} {c['chart_type']} | {c['signature']} | {c['insight']}")
    if not claims:
        print("- none")
    sheets = sorted((RESULTS / "contact").glob("sheet_*.png"))
    print(
        "\nContact sheets:",
        ", ".join(s.relative_to(RESULTS.parent).as_posix() for s in sheets) or "none",
    )
    print("Next: open the sheets and the 2 rounds you must beat, explore, then tools.claim.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
