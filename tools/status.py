"""Where the run stands and what to do next: python -m tools.status"""

from tools.common import EVENTS, FILES, LEDGER, read_csv, rejected_attempts, round_dir


def main() -> None:
    rows = read_csv(LEDGER)
    n = len(rows) + 1
    print(f"accepted: {len(rows)} of 100")
    if rows:
        last = rows[-1]
        print(f"last: round {last['round']}, {last['chart_type']} ({last['finished_at']})")
    if n > 100:
        return print("next: Phase 3, blind judging")
    events = [e for e in read_csv(EVENTS) if int(e["round"]) == n]
    present = [f for f in FILES if (round_dir(n) / f).exists()]
    print(
        f"current: round {n}, attempt {rejected_attempts(n) + 1}, {len(present)}/{len(FILES)} files"
    )
    for e in events:
        print(f"  attempt {e['attempt']} {e['step']} {e['verdict']} {e['defect_tags']}".rstrip())
    last = events[-1] if events else None
    if not last or last["step"] == "reject":
        print(f"next: launch competitor {n}")
    elif last["step"] == "build":
        print(f"next: python -m tools.validate_round {n}")
    elif last["verdict"] == "fail" or last["verdict"] == "revise":
        print("next: return the defects to the competitor")
    elif last["step"] == "validate":
        print(f"next: launch qa-reviewer for round {n}")
    elif last["verdict"] == "reject":
        print(f"next: python -m tools.record {n} reject")
    else:
        print(f"next: python -m tools.finalize_round {n}")


if __name__ == "__main__":
    main()
