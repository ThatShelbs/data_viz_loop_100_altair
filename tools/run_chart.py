"""Run one round's chart.py in this (fresh) process and report forbidden file and network access.

Used by validate_round: python -m tools.run_chart 42 <report.json>
"""

import json
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    name = f"round_{int(sys.argv[1]):03d}"
    home = ROOT / "rounds" / name
    readable = [ROOT / "data", ROOT / "src", ROOT / ".venv", home, ROOT / "rounds" / "__pycache__"]
    writable = [home, ROOT / "scratch" / name]
    problems: set[str] = set()

    def hook(event: str, args: tuple) -> None:
        if event == "socket.connect":
            problems.add("network access")
        if event != "open" or not isinstance(args[0], (str, Path)):
            return
        path, mode = Path(args[0]), args[1] if isinstance(args[1], str) else "r"
        path = path if path.is_absolute() else ROOT / path
        if not path.is_relative_to(ROOT) or "__pycache__" in path.parts:
            return
        writing = any(c in mode for c in "wax+")
        if not any(path.is_relative_to(p) for p in (writable if writing else readable + writable)):
            verb = "writes" if writing else "reads"
            problems.add(f"{verb} {path.relative_to(ROOT).as_posix()}")

    sys.argv = [str(home / "chart.py")]
    sys.addaudithook(hook)
    runpy.run_module(f"rounds.{name}.chart", run_name="__main__")
    found = sorted(problems)
    (ROOT / "scratch" / name / "access.json").write_text(json.dumps(found), encoding="utf-8")


if __name__ == "__main__":
    main()
