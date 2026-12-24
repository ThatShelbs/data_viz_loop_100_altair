"""Warm Python workers shared by all agents: python -m tools.pool   (leave it running)

Loading pandas, SciPy and Altair takes 10-30 s per process on Windows. This server keeps a few
processes with everything loaded, so a query or a render starts at once, and it caps how much of
the machine parallel rounds can use. Clients talk to it through tools.run and tools.submit.

- Shared workers run queries and drafts, and are recycled after 40 jobs.
- Fresh workers run one job and exit: used for the official re-run of a chart.
"""

import json
import multiprocessing as mp
import os
import queue
import secrets
import sys
import threading
import time
from multiprocessing.connection import Listener
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = ROOT / "scratch" / "pool.json"
SHARED, FRESH, MAX_JOBS, TIMEOUT = 4, 2, 40, 30


def audit(name: str, problems: set) -> None:
    """Record file and network access that a round's chart.py is not allowed."""
    home, work = ROOT / "rounds" / name, ROOT / "scratch" / name
    readable = [ROOT / "data", ROOT / "src", ROOT / ".venv", home, work]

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
        if not any(path.is_relative_to(p) for p in ([home, work] if writing else readable)):
            verb = "writes" if writing else "reads"
            problems.add(f"{verb} {path.relative_to(ROOT).as_posix()}")

    sys.addaudithook(hook)


def worker(pipe) -> None:
    import contextlib
    import gc
    import io
    import runpy
    import traceback

    import altair as alt
    import numpy as np
    import pandas as pd
    import scipy.stats  # noqa: F401
    import vl_convert as vlc

    from src import slipstream as ss

    os.chdir(ROOT)
    tables = {
        t: pd.read_parquet(f"data/{t}.parquet") for t in ("olympics", "medal_table", "editions")
    }
    tables["noc"] = pd.read_csv("data/reference/noc.csv", dtype={"iso_numeric": str})
    vlc.vegalite_to_svg(alt.Chart(pd.DataFrame({"a": [1]})).mark_point().encode(x="a").to_json())
    pipe.send("ready")
    while True:
        job = pipe.recv()
        out, problems, ok, start = io.StringIO(), set(), True, time.perf_counter()
        for module in [m for m in sys.modules if m.startswith("rounds.")]:
            del sys.modules[module]
        alt.theme.enable("default")
        alt.data_transformers.enable("default")
        if job.get("fresh"):
            audit(job["name"], problems)
        os.environ["SLIPSTREAM_SPEC_OUT"] = str(ROOT / "scratch" / job["name"] / "spec.json")
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                if job["kind"] == "chart":
                    sys.argv = ["chart.py"]
                    runpy.run_module(f"rounds.{job['name']}.chart", run_name="__main__")
                else:
                    space = {"__name__": "__main__", "pd": pd, "np": np, "alt": alt, "ss": ss}
                    space |= {k: v.copy(deep=False) for k, v in tables.items()}
                    exec(compile(job["code"], "query", "exec"), space)
                    del space
            except SystemExit as e:
                ok = not e.code
            except BaseException:
                ok = False
                lines = traceback.format_exc().splitlines()
                out.write("\n".join(lines[-14:]))
        seconds = time.perf_counter() - start
        gc.collect()
        pipe.send(
            {"ok": ok, "out": out.getvalue(), "problems": sorted(problems), "seconds": seconds}
        )


class Worker:
    def __init__(self) -> None:
        self.pipe, child = mp.Pipe()
        self.process = mp.Process(target=worker, args=(child,), daemon=True)
        self.process.start()
        child.close()
        self.jobs = 0
        self.pipe.recv()

    def run(self, job: dict) -> dict:
        self.jobs += 1
        try:
            self.pipe.send(job)
            if self.pipe.poll(TIMEOUT):
                return self.pipe.recv()
            text = f"stopped after {TIMEOUT} s"
        except (EOFError, OSError):
            text = "the worker process died (out of memory?)"
        self.jobs = MAX_JOBS
        return {"ok": False, "out": text, "problems": [], "seconds": TIMEOUT}


class Pool:
    def __init__(self) -> None:
        self.ready = {False: queue.Queue(), True: queue.Queue()}
        for fresh, n in ((False, SHARED), (True, FRESH)):
            for _ in range(n):
                self.spawn(fresh)

    def spawn(self, fresh: bool) -> None:
        threading.Thread(target=lambda: self.ready[fresh].put(Worker()), daemon=True).start()

    def run(self, job: dict) -> dict:
        fresh = bool(job.get("fresh"))
        w = self.ready[fresh].get()
        result = w.run(job)
        if fresh or w.jobs >= MAX_JOBS:
            w.process.kill()
            self.spawn(fresh)
        else:
            self.ready[fresh].put(w)
        return result


def main() -> None:
    key = secrets.token_hex(16)
    pool = Pool()
    with Listener(("127.0.0.1", 0), backlog=64, authkey=key.encode()) as listener:
        ADDRESS.parent.mkdir(exist_ok=True)
        ADDRESS.write_text(json.dumps({"port": listener.address[1], "key": key}), encoding="utf-8")
        print(f"pool listening, {SHARED} shared + {FRESH} fresh workers", flush=True)

        def serve(client) -> None:
            with client:
                try:
                    client.send(pool.run(client.recv()))
                except (EOFError, OSError):
                    pass

        while True:
            try:
                client = listener.accept()
            except Exception as e:  # a client that vanished mid-handshake must not stop the pool
                print("bad connection:", e, flush=True)
                continue
            threading.Thread(target=serve, args=(client,), daemon=True).start()


if __name__ == "__main__":
    main()
