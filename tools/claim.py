"""Reserve a chart form and an insight before building:

    python -m tools.claim 42 --chart-type "Ridgeline" --signature "area, stacked rows, x age, y density" \
        --insight "One sentence with the number"

Rounds overlap in time, so this board is how a competitor sees choices that are not in the registry
yet. The earlier claim wins. Claiming again replaces your claim. A rejected round frees its claim.
"""

import argparse
import re
import sys
from datetime import datetime

from tools.common import CLAIMS, LEDGER, clock, lock, read_csv, record, write_csv


def open_claims() -> list[dict]:
    """Claims of rounds that are being built or reviewed, oldest first."""
    accepted = {r["round"] for r in read_csv(LEDGER)}
    return [c for c in read_csv(CLAIMS) if c["round"] not in accepted and c["state"] == "open"]


def words(text: str) -> set[str]:
    stop = {
        "the",
        "a",
        "an",
        "of",
        "and",
        "with",
        "by",
        "per",
        "in",
        "on",
        "to",
        "for",
        "chart",
        "plot",
    }
    return {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", text.lower())} - stop


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("round", type=int)
    p.add_argument("--chart-type", required=True)
    p.add_argument("--signature", required=True)
    p.add_argument("--insight", required=True)
    a = p.parse_args()
    mine, others = words(a.chart_type), []
    with lock():
        for c in open_claims():
            if c["round"] != str(a.round):
                others.append((f"{c['round']} (in progress)", c["chart_type"], c["insight"]))
        for r in read_csv(LEDGER):
            others.append((r["round"], r["chart_type"], r["insight_headline"]))
        for number, name, _ in others:
            if re.sub(r"\W+", "", name).lower() == re.sub(r"\W+", "", a.chart_type).lower():
                print(f"REFUSED: round {number} has chart type '{name}'. Choose another form.")
                return 1
        rows = [
            c for c in read_csv(CLAIMS) if not (c["round"] == str(a.round) and c["state"] == "open")
        ]
        now = datetime.now().isoformat(timespec="seconds")
        claim = {"round": a.round, "chart_type": a.chart_type, "signature": a.signature}
        claim |= {"insight": a.insight, "state": "open", "at": now}
        write_csv(CLAIMS, [*rows, claim])
        record(a.round, "claim")
    print(f"CLAIMED for round {a.round}: {a.chart_type} {clock(a.round)}")
    near = [o for o in others if mine and len(mine & words(o[1])) / len(mine | words(o[1])) >= 0.34]
    if near:
        print(
            "Similar names; run both duplicate tests of §7 against these and re-claim if in doubt:"
        )
        for number, name, insight in near:
            print(f"- {number}: {name} | {insight}")
    waiting = [o for o in others if "progress" in o[0]]
    print("In progress elsewhere (they claimed first):" if waiting else "Nobody else is building.")
    for number, name, insight in waiting:
        print(f"- {number}: {name} | {insight}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
