# Play the same game from the same starting point

This folder is a frozen copy of what the first run had before any agent started. Nothing in it is edited again. Use it to run the 100-agent chart game yourself and compare your chain with ours.

| File | What it is |
|---|---|
| `CLAUDE.start.md` | The full, proofread spec, exactly as it stood at kickoff. It gets its real name, `CLAUDE.md`, only in your new folder. |
| `palette-day.png` | The Slipstream palette reference |
| `pyproject.toml`, `uv.lock`, `.python-version` | The exact Python environment |
| `SHA256SUMS` | Checksums of the files above |

**Spoiler warning.** The end of `CLAUDE.start.md` holds the judging brief. You can read it, but the competing agents must not. The spec's first step seals it away; do not paste it into a prompt.

## What you need

- Claude Code, Git and [uv](https://docs.astral.sh/uv/). uv installs Python 3.13 if you do not have it.
- An internet connection for the dataset (42 MB) and the world map.
- A lot of agent usage. One full run is at least 100 competitor agents and 100 reviewers, one round at a time, then about 50 more for judging, the recreation audit and the closing analysis.

## Set up

Start in a **new, empty folder outside this repository**. If you play inside it, your agents can see the first run's charts, and it is no longer the same starting point.

In PowerShell, from the root of this repository, set the new folder's path:

```powershell
$game = "$HOME\data-viz-game-replay"
```

```powershell
New-Item -ItemType Directory $game; Copy-Item starting_point\palette-day.png, starting_point\pyproject.toml, starting_point\uv.lock, starting_point\.python-version $game; Copy-Item starting_point\CLAUDE.start.md "$game\CLAUDE.md"
```

```powershell
Set-Location $game; git init; uv sync
```

`uv sync` replaces the `uv init` and `uv add` commands in §3 of the spec, because the environment files are already there.

## Start the game

Open Claude Code in the new folder, choose the model you want all 100 competitors to use, and send this:

> Read CLAUDE.md and build this solution end to end, starting with §0. `pyproject.toml` and `uv.lock` are already in place, so run `uv sync` instead of the `uv init` and `uv add` commands. Stop at the Phase 1 checkpoint and show me the theme specimen.

After you approve the specimen, the 100 rounds run in order without you. If the session stops, open the folder again and say: `Run tools/status.py and continue the game.`

## What makes it the same starting point

- **The spec:** `CLAUDE.start.md`, unchanged.
- **The data:** the spec pins commit `aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a` of `moderndive/olympicAthletes` and the SHA-256 of each file. If a hash does not match, stop.
- **The environment:** `uv.lock`.
- **No earlier rounds:** round 1 starts with an empty registry.

Your agents write their own `src/`, `tools/` and data card from the spec, so those will differ in detail from the first run. So will the charts: agents are not deterministic, and each round builds on the one before.

To compare runs fairly, change nothing in the spec. If you do change something, such as the model, the palette or a rule, write it in `results/run_log.md`; it is then a variant, not a replay.
