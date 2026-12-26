# Play the same game from the same starting point

This folder is a frozen copy of everything the first run had at the moment round 1 started. Nothing in it is edited again.

| Item | What it is |
|---|---|
| `CLAUDE.start.md` | The complete spec, proofread, with the judging brief still attached. This is the static version to read or fork. |
| `kit/` | The ready-to-play project: the same spec with the brief sealed away, theme, tools, data card, reference geography, agent roles, workflows, exact package versions |
| `SHA256SUMS` | Checksums of every file here |

**Spoiler warning.** The end of `CLAUDE.start.md` and `kit/sealed/` hold the judging brief. You can read them, but the competing agents must not. Do not paste them into a prompt.

## What you need

- Claude Code, Git and [uv](https://docs.astral.sh/uv/). uv installs Python 3.13 if you do not have it.
- 8 or more CPU threads and about 3 GB of free memory for the shared Python workers.
- An internet connection for the dataset (42 MB).
- Up to 6 hours: 5 for the 100 rounds, 1 for judging and agent 101. Expect at least 250 agent runs in total.

## Set up

Use a **new, empty folder outside this repository**. Inside it, your agents could find the first run's charts, and it would no longer be the same starting point.

In PowerShell, from the root of this repository:

```powershell
$game = "$HOME\data-viz-game-replay"
```

```powershell
Copy-Item -Recurse starting_point\kit $game; Set-Location $game; git init
```

```powershell
uv sync; uv run python -m src.prepare_data
```

The last command downloads the pinned dataset, checks its SHA-256 and builds the tables. Then commit the starting state:

```powershell
git add -A; git commit -m "Starting point"
```

## Start the game

Open Claude Code in the new folder, choose the model all 100 competitors should use, and send this:

> Read CLAUDE.md. Phases 0 and 1 are done: the brief is sealed, the tools are built and the theme is approved. Start `tools.pool` in the background, then use a workflow: run `.claude/workflows/play-rounds.js` with rounds 1 to 100 and a window of 8. When all 100 rounds are accepted, carry on with phases 3 to 5.

If anything stops, say: `Run tools.status and continue the game.`

To use another model, change `MODEL` in `.claude/workflows/play-rounds.js` and `tools/review.py`, and `model:` in `.claude/agents/`.

## What makes it the same starting point

- **Rules:** `CLAUDE.start.md`, unchanged.
- **Data:** commit `aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a` of `moderndive/olympicAthletes`, checked by hash.
- **Environment:** `uv.lock`.
- **Theme, tools and prompts:** the files in `kit/`.
- **No earlier rounds:** round 1 starts with an empty registry.

Your charts will still differ from ours: agents are not deterministic, and each round builds on earlier ones. That is the point of comparing runs. If you change anything, write it in `results/run_log.md`; it is then a variant, not a replay.

To build the project yourself instead of using the kit, copy `CLAUDE.start.md` to an empty folder as `CLAUDE.md`, add `kit/palette-day.png`, and ask Claude Code to build it from §0.
