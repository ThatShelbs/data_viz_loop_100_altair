"""Rebuild everything from data/raw/ and fail loudly if any round no longer reproduces.

    uv run python run_all.py              data, 100 charts, metrics, registry, analysis, results
    uv run python run_all.py --charts     only re-run and compare the 100 charts

Every chart is re-run and its SVG compared with the committed one (renderer element ids aside).
"""

import contextlib
import io
import multiprocessing as mp
import os
import subprocess
import sys
import time

from tools import contact_sheet, registry
from tools.code_metrics import metrics
from tools.common import LEDGER, ROOT, SCRATCH, read_csv, round_dir, spec_path
from tools.validate_round import normalise

WORKERS = min(4, os.cpu_count() or 1)


def play(n: int) -> tuple[int, str]:
    """Re-run one chart in this process; return an empty string if it reproduces."""
    import runpy

    import altair as alt

    os.chdir(ROOT)
    home = round_dir(n)
    (SCRATCH / home.name).mkdir(parents=True, exist_ok=True)
    os.environ["SLIPSTREAM_SPEC_OUT"] = str(spec_path(n))
    before = {f: (home / f).read_text(encoding="utf-8") for f in ("chart.svg", "facts.json")}
    alt.theme.enable("default")
    alt.data_transformers.enable("default")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_module(f"rounds.{home.name}.chart", run_name="__main__")
    except BaseException as e:
        return n, f"failed: {type(e).__name__}: {e}"
    if normalise((home / "chart.svg").read_text(encoding="utf-8")) != normalise(
        before["chart.svg"]
    ):
        return n, "chart.svg differs"
    # Put the committed bytes back: only the renderer's element ids changed.
    (home / "chart.svg").write_text(before["chart.svg"], encoding="utf-8", newline="\n")
    same = (home / "facts.json").read_text(encoding="utf-8") == before["facts.json"]
    return n, "" if same else "facts.json differs"


def charts() -> None:
    rows = read_csv(LEDGER)
    rounds = [int(r["round"]) for r in rows]
    if rounds != list(range(1, 101)):
        raise SystemExit(f"the ledger has {len(rounds)} rounds, not 1 to 100")
    start = time.perf_counter()
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        problems = [(n, p) for n, p in pool.imap_unordered(play, rounds) if p]
    if problems:
        raise SystemExit("\n".join(f"round {n:03d} {p}" for n, p in sorted(problems)))
    print(f"100 charts reproduced in {time.perf_counter() - start:.0f} s")
    for row in rows:
        now = metrics(int(row["round"]))
        if diff := {k: (row[k], v) for k, v in now.items() if str(v) != row[k]}:
            raise SystemExit(f"round {row['round']}: metrics differ from the ledger: {diff}")
    print("code, prompt and chart metrics match the ledger")


def step(module: str) -> None:
    subprocess.run([sys.executable, "-m", module], cwd=ROOT, check=True)


def main() -> None:
    if "--charts" not in sys.argv:
        step("src.prepare_data")
    charts()
    if "--charts" in sys.argv:
        return
    registry.build()
    contact_sheet.build()
    step("analysis.analyze")
    step("analysis.agent_101")
    step("analysis.build_results")
    print("everything rebuilt")


if __name__ == "__main__":
    main()
