"""Where the run stands, its pace, and which rounds are still to play: python -m tools.status"""

from datetime import datetime
from statistics import median

from tools.claim import open_claims
from tools.common import EVENTS, LEDGER, read_csv


def main() -> None:
    rows, events = read_csv(LEDGER), read_csv(EVENTS)
    print(f"accepted: {len(rows)} of 100")
    if not events:
        return print("next: launch the game")
    at = datetime.fromisoformat
    start = min(at(e["at"]) for e in events)
    end = max(at(r["finished_at"]) for r in rows) if len(rows) >= 100 else datetime.now()
    hours = (end - start).total_seconds() / 3600
    print(f"elapsed: {hours:.2f} h of 5")
    if rows:
        print(f"projected total: {hours * 100 / len(rows):.1f} h")
        build = [int(r["build_s"]) for r in rows if r["build_s"]]
        whole = [int(r["round_s"]) for r in rows if r["round_s"]]
        print(
            f"median build {median(build) / 60:.1f} min, start to accepted {median(whole) / 60:.1f} min"
        )
        qa = [e["verdict"] for e in events if e["step"] == "qa"]
        print("QA verdicts:", {v: qa.count(v) for v in ("pass", "revise", "reject")})
    print("in progress:", [int(c["round"]) for c in open_claims()])
    done = {int(r["round"]) for r in rows}
    print("not accepted:", [n for n in range(1, 101) if n not in done])


if __name__ == "__main__":
    main()
