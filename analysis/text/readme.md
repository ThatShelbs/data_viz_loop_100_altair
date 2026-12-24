# 100 agents, one dataset, 100 charts

One hundred Claude agents each built one Altair chart from the same Olympic dataset (1896 to 2026). Each had to beat every chart accepted before it, with a chart type and an insight nobody had used. Blind judges then scored all 100, and agent 101 reviewed how the game evolved.

- **All 100 charts:** [`charts/`](charts/)
- **Results, leaderboards and gallery:** [`results/RESULTS.md`](results/RESULTS.md)
- **Agent 101's review:** [`results/AGENT_101.md`](results/AGENT_101.md)
- **Play the same game yourself:** [`starting_point/`](starting_point/README.md)

## Quick start

Needs [uv](https://docs.astral.sh/uv/). Windows, PowerShell.

```powershell
uv sync
```

```powershell
uv run python run_all.py
```

This rebuilds the data, all 100 charts, the metrics, the analysis and the results from `data/raw/`, and stops if any chart no longer reproduces. To run one chart:

```powershell
uv run python -m rounds.round_042.chart
```

## Layout

| Path | What it holds |
|---|---|
| `charts/` | Every final chart as a flat image folder |
| `rounds/round_NNN/` | One round: `chart.py`, `chart.png`, `chart.svg`, `insight.md`, `prompt.md`, `facts.json`, `meta.json` |
| `rounds/_rejected/` | Attempts that failed review |
| `data/` | Raw files, prepared tables, reference geography and the data card |
| `src/` | Data preparation and the Slipstream theme |
| `tools/` | The game's machinery: worker pool, claims, checks, review, status |
| `results/` | Ledger, registry, contact sheets, blind scores, analysis and write-ups |
| `analysis/` | Scripts behind the results |
| `judging/`, `sealed/` | The judging brief, the blind pack and the key |
| `starting_point/` | Frozen spec and kit for replaying the game |
| `docs/GAME_SPEC.md` | The full rules |

## All rounds

Overall is the mean of the insight and chart scores from three blind judges, 1 to 5.

{{ROUNDS}}

## Rendering notes

- Charts are Altair 6.3.0, exported with `vl-convert-python` at twice the logical size. No browser is needed.
- Fonts are Segoe UI, then Arial, then DejaVu Sans. On a machine without Segoe UI the text will look slightly different.
- Colours come from `palette-day.png` through `src/slipstream.py`.

## Data and licence

Data: [olympicAthletes](https://github.com/moderndive/olympicAthletes) by Chester Ismay, CC BY 4.0, extending the rgriff23 Olympic history data with Olympedia. Basemap: Natural Earth. Details and caveats: [`data/DATA_CARD.md`](data/DATA_CARD.md).
