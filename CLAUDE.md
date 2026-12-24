# data-viz-game: 100 agents, one dataset, 100 Altair charts

The game is over. 100 Claude agents each built one Altair chart from the same Olympic dataset (1896-2026); blind judges scored them; agent 101 reviewed the run. This repository is the record of that run.

- Full rules and method: `docs/GAME_SPEC.md`. The role files in `.claude/agents/` say "CLAUDE.md"; the sections they cite are now there.
- Results: `results/RESULTS.md`. Agent 101: `results/AGENT_101.md`. Deviations: `results/run_log.md`.
- To play again, use `starting_point/README.md`, in a new folder outside this repository.

## Commands

```powershell
uv sync                                       # set up (Python 3.13)
uv run python run_all.py                      # rebuild everything from data/raw and check it
uv run python run_all.py --charts             # only re-run and compare the 100 charts
uv run python -m rounds.round_042.chart       # one chart
```

Everything runs as a module from the repository root.

## Layout

`charts/` flat gallery · `rounds/round_NNN/` one accepted round each · `rounds/_rejected/` failed attempts · `data/` dataset, reference geography, `DATA_CARD.md` · `src/` data preparation and theme · `tools/` game machinery · `analysis/` scripts behind the results · `results/` ledger, scores, write-ups · `judging/`, `sealed/` brief, blind pack, key · `starting_point/` frozen replay kit

## Rules that still hold

- **Frozen:** `src/`, `data/`, `tools/`, `rounds/`, `charts/`, `results/ledger.csv`, `results/scores/` and `starting_point/`. Changing shared code would silently alter all 100 charts.
- Never hand-edit a round, a score or a metric. A correction goes in `results/run_log.md`.
- New charts: Altair only, colours by name from `src/slipstream.py`, every quantitative axis includes zero, no outside data.
- Read `data/DATA_CARD.md` before counting anything: a row is not an athlete and not a medal.
- `results/RESULTS.md`, `README.md` and `results/REGISTRY.md` are generated. Edit `analysis/text/` or the scripts instead.
