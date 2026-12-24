# data-viz-game: 100 agents, one dataset, 100 Altair charts

Build-kickoff edition. This file is long on purpose: it is the full spec for the first build. Compact it when the game is over (§14).

## 0. First action: seal the judging brief

The block between `<!-- SEALED:BEGIN -->` and `<!-- SEALED:END -->` at the bottom of this file must never reach a competing agent. Competitors read this file, so the block cannot stay in it.

1. Write the block verbatim to `sealed/judging_brief.md`.
2. Delete the block (markers included) from this file.
3. Add `Read(./sealed/**)` to `permissions.deny` in `.claude/settings.json` and confirm a Read of the sealed file is refused. Add the same rule for `./starting_point/**`, whose frozen copy of this file still contains the block. If the rule is not honoured in this session, record that in `results/run_log.md` and rely on the scoped agent briefs. The rules stay in place for good. When Phase 3 starts, and not before, copy the brief to `judging/brief.md`; judges and the analyst work from `judging/`.
4. Gate: `grep -c "^<!-- SEALED" CLAUDE.md` must print `0` before any agent is launched. (Anchored, because this section mentions the markers.)
5. Subagents may also be given the `CLAUDE.md` of a parent folder. If this repository is a worktree inside another checkout, launch one throwaway agent and ask what project instructions it was given; continue only if it saw no sealed text.

Never quote, paraphrase or hint at sealed content in a prompt, file, commit message or chart outside `sealed/`. If this file was committed before the seal, the block survives in git history; competitors are barred from reading history (§7, Boundaries).

## 1. Mission

One hundred Claude agents take turns, strictly in sequence, building one Altair chart each from the same Olympic dataset. Agent N sees everything agents 1..N-1 made and must beat it: a better insight and a better chart, using a chart type and an insight nobody has used. The product is a gallery of 100 distinct, publication-quality charts, each with a reproducible script and a recreation prompt, plus a blind-judged account of how the chain evolved. Agent 101 does not compete; it reviews the finished game.

## 2. Non-negotiables

1. **Altair renders every visible mark.** No other plotting library, no image or SVG post-processing.
2. **One dataset** (§5). No outside data beyond the reference geography listed there.
3. **No chart type and no insight is ever reused** (§7). If anyone could question it as a duplicate, it is a duplicate.
4. **Every chart is publication quality** (§9). A chart that falls short is revised or replaced, never accepted. There are always exactly 100 accepted rounds.
5. **Slipstream palette only** (§6). No other hue appears anywhere, including medal gold, silver and bronze.
6. **Quantitative axes include zero.** No truncated or zoomed baselines and no log scale (§9).
7. **Rounds run one at a time, in order.** Never parallelise rounds; the chain is the experiment.
8. **Every round is reproducible:** `chart.py` regenerates the image from the files in `data/`, and `prompt.md` can recreate it without the code.
9. **No steering.** The orchestrator gives every competitor the same prompt and passes validator output and QA defects verbatim. It never suggests chart types, insights or opinions about earlier rounds.
10. **Same model for all 100 competitors.** Name the model explicitly on every launch instead of inheriting the session's, and record its ID in `results/run_log.md`. If it changes mid-run, stop and tell the user.

## 3. Stack and commands

Python 3.13, uv, Windows/PowerShell. Pins match the previous data-viz-game project where packages overlap.

```powershell
uv init --bare --python 3.13 --name data-viz-game   # --bare: a plain project, not an installable package
uv python pin 3.13
uv add altair==6.3.0 vl-convert-python==1.9.0.post1 pandas==3.1.2 numpy==2.5.5 scipy==1.18.1 pyarrow==27.0.0 pillow==13.0.0
uv add --dev ruff==0.17.8
uv export --no-hashes --format requirements-txt --no-dev -o requirements.txt
```

Commit `uv.lock`. If a pin above no longer resolves, take the nearest release, pin that, and record the change in `results/run_log.md`.

```powershell
uv sync                                         # set up
uv run python -m tools.status                   # where the run stands and the next action
uv run python -m src.prepare_data               # raw CSVs -> data/*.csv + data/*.parquet
uv run python -m rounds.round_042.chart         # one round, always from repo root
uv run python -m tools.validate_round 42        # mechanical gate
uv run python -m tools.finalize_round 42        # format, metrics, ledger, registry, contact sheet, gallery copy, commit
uv run python run_all.py                        # rebuild everything from raw
```

- Everything runs as a module from the repo root (`python -m ...`). That puts the repo root on `sys.path`, so `from src import slipstream` works with no path hacks. `python rounds/round_042/chart.py` would not find `src`.
- Check Altair and Vega-Lite behaviour against the installed version and its docs. Do not code the API from memory; it changed between major versions.
- PNG and SVG export go through `vl-convert-python` (no browser needed).
- Altair refuses data over 5,000 rows by default. Aggregate in pandas first. If a chart truly needs more raw rows, call `alt.data_transformers.disable_max_rows()` explicitly and stay under 50,000 marks.
- No new dependencies after round 1. Layouts Altair lacks (treemap, Sankey, chord, packing, beeswarm) are computed in the round script with numpy/pandas/scipy and drawn with Altair marks.
- Formatting: `ruff format --line-length 100`, applied by `finalize_round.py` before code is measured.

## 4. Repository layout

```
CLAUDE.md                     this file
pyproject.toml, uv.lock, requirements.txt
.claude/
  agents/                     subagent definitions (§10)
  settings.json               the deny rules (§0)
starting_point/               frozen copy of this spec and replay instructions; off-limits to competitors
palette-day.png               Slipstream palette reference (user-supplied; do not edit)
data/
  raw/                        the three source CSVs, unmodified
  olympics.csv|.parquet       THE competition dataset (identical content)
  medal_table.csv|.parquet    companion: verified medal table per edition and NOC
  editions.csv|.parquet       companion: one row per Olympic edition
  reference/                  curated geography only: noc.csv, world_110m.topo.json
  DATA_CARD.md                dictionary, provenance, licence, caveats
src/
  prepare_data.py             builds data/ from data/raw/
  slipstream.py               palette, Altair theme, title/footer and save helpers
tools/                        status, validate_round, finalize_round, contact_sheet, code_metrics (Phase 3 adds blind_pack)
rounds/
  round_001/ ... round_100/   one folder per accepted round (§8)
  _rejected/                  archived failed attempts (never shown to competitors)
charts/                       flat copy of every accepted chart, `001_<chart-type>.png` ... `100_<chart-type>.png`: the folder to browse
scratch/                      per-round exploration; git-ignored
analysis/                     post-game analysis scripts
results/
  ledger.csv                  source of truth: one row per accepted round (§11)
  REGISTRY.md                 generated from the ledger: every chart type and insight used so far
  contact/sheet_01.png ...    thumbnails, 20 rounds per sheet, labelled with round and chart type
  run_log.md                  model ID, dataset commit, deviations, incidents
  theme_specimen.png          Phase 1 checkpoint image (§10)
  scores/                     blind judging output (Phase 3)
  analysis/, AGENT_101.md     Agent 101's working files and essay (Phase 4)
  RESULTS.md                  final write-up (§13)
sealed/                       judging brief and blind key; off-limits to competitors, QA and judges
judging/                      created in Phase 3: the opened brief and the blind pack
run_all.py
```

`src/`, `data/` and `tools/` are frozen once round 1 starts. A change there would silently alter earlier rounds. If shared code has a bug, stop, tell the user, fix it, and re-run every accepted round. Phases 3-5 may add new files to `tools/` and `analysis/`; they may not change a frozen one.

## 5. Dataset: every Olympian, 1896 to 2026

**Source:** `olympicAthletes` by Chester Ismay (moderndive), CC BY 4.0. It extends the rgriff23 `Olympic_history` data (1896-2016) with PyeongChang 2018, Tokyo 2020, Beijing 2022, Paris 2024 and Milano-Cortina 2026 from Olympedia.

Download from `https://raw.githubusercontent.com/moderndive/olympicAthletes/main/data-raw/`:

| File | Becomes | Shape (verified 2026-12-23) |
|---|---|---|
| `athlete_events_through_2026.csv` | `data/olympics.*` | 315,094 rows x 15 columns, about 42 MB |
| `medal_table_summary.csv` | `data/medal_table.*` | 1,929 rows |
| `edition_metadata.csv` | `data/editions.*` | 62 rows |

Fetch by commit, not from `main`: replace `main` in the URL with `aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a` (2026-11-11). Expected SHA-256: athletes `b010d575cf3d3f2e2eb8b73b1a4fb833c0766a56fe66ab7b213dab73af6fdded`, medal table `a3deb5cbe400acfd06dbf0b9e36689c79765cafe6db1deacda313d72e307c5ac`, editions `e88aee31e035916872ec70821fd3a7ece35202260d820613c7040a22e5cb2731`. If a hash differs, stop: it is not the same starting point. Record the commit and hashes in `DATA_CARD.md`. Mark `data/**` as `-text` in `.gitattributes` so line-ending normalisation cannot change the hashes.

**Preparation is minimal:** snake_case column names, correct dtypes, empty medal as null. Do not filter, impute, de-duplicate or derive. The only additions are the four curated host columns on `editions` (see Reference geography). Write CSV and Parquet and assert they are equal after a round trip. Round scripts read the Parquet.

**Main table:** one row per athlete per event per Games. Columns: `id, name, sex, age, height, weight, team, noc, games, year, season, city, sport, event, medal`. Verified profile: 157,377 athletes, 235 NOCs, 69 sports, 1,270 events, 31 Summer editions (1896-2024) and 25 Winter (1924-2026). Non-null share: age 97.0%, height 74.2%, weight 72.4%, medal 14.0%, team and noc 96.8%.

**Caveats that have sunk Olympic charts before.** Put all of these in `DATA_CARD.md`; competitors and QA must respect them.

- A row is not an athlete and not a medal. Count athletes with distinct `id`.
- Medals are per athlete: every member of a winning team has a medal row. For country medal counts use `medal_table` (one medal per event, IOC convention), never a raw count of the main table.
- Height and weight are sparse before about 1960 and again for 2020-2026 (Paris 2024 is roughly one third covered). Any body-size claim states its coverage, or stops where coverage collapses.
- Ages for 2018-2026 are approximated from date of birth.
- `team` and `noc` are both null in 10,094 rows, all in 2018-2026 (about 23% of those editions' rows). Any per-country count from the main table for 2018 onward must deal with them and say how. They are not random: about four in five are team, pair or relay entries and none carries a medal, so dropping them inflates medal rates. About 62% can be recovered from the same athlete's other rows; say so if you do it.
- 1,385 rows are exact duplicates of another row, almost all in Art Competitions and all before 2018. They are left in. De-duplicate when counting entries, and say so.
- `id` runs 1 to 157,377 with no gaps. Athletes first seen in 2018-2026 are ids 135,572 and up; 2,754 ids span the 2016/2018 seam. Before any career-span claim that crosses the seam, check that returning athletes kept their old id rather than getting a new one.
- Sport names are continuous across the 2016/2018 seam, but event names are not: no 2018-2026 event string matches a pre-2018 one ("Alpine Skiing Men's Downhill" became "Alpine Skiing Downhill, Men"). A per-event series that crosses the seam needs an explicit mapping, stated in the chart.
- NOC codes change with history (URS/EUN/RUS/ROC, GER/FRG/GDR/EUA, TCH, YUG, ANZ and others). Never merge silently; say what was merged in the subtitle or footnote.
- 1906 is the Intercalated Games. Summer and Winter shared a year until 1992. Tokyo 2020 is coded 2020. 1916, 1940 and 1944 were cancelled and exist only in `editions`.
- `editions` has 62 rows: 56 Games with athletes, five cancelled editions, and the 1956 Stockholm equestrian events as their own row. Its key is `edition_id`; `games` is not unique ("1956 Summer" appears twice). `medal_table` likewise has 57 edition ids, and a `MIX` code for mixed-nation teams that never appears in the main table.
- Art Competitions (1912-1948) appear as a sport.
- `city` is mostly the local-language Latin form ("Athina", "Roma", "Moskva"), but not always ("Mexico City", "Munich", "Montreal"), and `editions` spells some hosts differently ("Ciudad de México", "München"). Join the main table to `editions` on `games` plus a check on 1956, never on `city`.

**Reference geography** (curated in Phase 1, spot-checked, documented as hand-built): `reference/noc.csv` (noc, display name, continent, ISO numeric id for the basemap, centroid lat/lon, note for defunct or merged NOCs), host `city_english`, `host_noc`, `lat`, `lon` added to `editions`, and the Natural Earth 110m world TopoJSON (world-atlas `countries-110m.json`, whose ids are ISO 3166-1 numeric). Nothing else may be joined in: no population, GDP or outside records.

## 6. Slipstream palette and theme

Hex values below were sampled from `palette-day.png`. `src/slipstream.py` is the only place colours are defined; round scripts use its names, never raw hex.

| Token | Hex | Use |
|---|---|---|
| `ink` | `#080F22` | titles, key labels, darkest data |
| `slate` | `#495970` | axis text, subtitles, secondary lines |
| `mist` | `#E1E8F0` | gridlines, context marks, cell borders |
| `cloud` | `#F5F8FC` | panels, alternate bands |
| `white` | `#FFFFFF` | background, always |
| `blue` | `#1859F5` | primary highlight |
| `sky` | `#65B9FF` | secondary data |
| `mint` | `#72F0B6` | tertiary data (fills only) |
| `pine` | `#00664F` | second highlight, contrast to blue |

- **Sequential ramp** (stops at 10% steps): `#090E23 #132151 #1B3289 #2043C4 #1660F9 #128AF6 #0BB0E6 #00CFCB #68E7AB #BFF6C3 #F6FCFA`. On a white page the last 15% disappears, so map data to 0-85% of the ramp (dark = more) or give light cells a `mist` stroke.
- **Diverging:** `blue` to `cloud` to `pine`.
- **Categorical order:** `blue, pine, sky, mint, slate, ink`. Six is the ceiling. Past six, redesign: highlight one or two series against `mist` context, use small multiples, or label directly.
- **Fixed meanings across all 100 charts:** women = `pine`, men = `blue`; Summer = `blue`, Winter = `sky`; gold = `ink`, silver = `blue`, bronze = `sky`, always labelled in words.
- **Lighten with opacity, never with a new hex.** The validator reads the SVG and fails any colour that is not a swatch or a point on the sequential or diverging ramp.
- Text is `ink` or `slate`. `blue` and `pine` are allowed for emphasised words, and `white` for a label that sits on a dark fill. Never set text in `sky` or `mint`.

**Theme** (`slipstream.enable()`), applied by every round: white background, font stack `Segoe UI, Arial, DejaVu Sans, sans-serif`, left-aligned bold `ink` title, `slate` subtitle, `mist` gridlines on the value axis only, no chart border, no axis domain line where the grid already carries it, `slate` axis labels, 11 px minimum text at logical size.

**Helpers:** `slipstream.finish(chart, title=, subtitle=, note=)` adds the title block and the standard footer `Data: olympicAthletes (C. Ismay, CC BY 4.0), from rgriff23 Olympic history and Olympedia`. `slipstream.save(chart, round_dir)` writes `chart.png` at 2x and `chart.svg`. Logical canvas: 1,000-1,600 px wide, 600-1,600 px tall.

## 7. Game rules (read by every competitor)

**Objective.** Make the best insight and the best chart of the game so far. Different is the entry fee; better is the goal.

**What "best" means.** Rounds are judged blind after round 100 on eight criteria:

| Insight | Chart |
|---|---|
| **True:** every number holds up and the caveats are handled | **Clear:** a general reader gets the point in about ten seconds |
| **Non-obvious:** a fan of the Games would not have guessed it | **Fit:** this form is the right one for this insight |
| **Matters:** there is a "so what" | **Craft:** nothing a picture editor would send back |
| **Deep:** it explains or quantifies, not just describes | **Impact:** a reader would stop scrolling and share it |

**Chart-type uniqueness.** A chart type is a visual form: mark geometry, coordinate system or layout, encoding structure, and composition. Once a form is used it is retired for the rest of the game.

- New form: a donut after a pie; a trellis of 51 pies after a pie; stacked, grouped, lollipop or textured bars after a standard bar. A small-multiple version of a form is its own type, and is itself retired once used.
- Not a new form: different data or fields, different colours, a different sort, horizontal instead of vertical, a different size or aspect, an added annotation or reference line, a different facet variable.
- Test: strip the labels and colours from both thumbnails. Would a sceptical reader give them the same name? If yes, or if you hesitate, it is a duplicate.
- Novelty never excuses a chart that is hard to read. A strange form has to earn its place by showing the insight better than a familiar one could.

**Insight uniqueness.** An insight is one sentence making one claim, with a number in it. It is a duplicate if it repeats an earlier claim, restates one on another slice (swap-one-noun test: "the USA dominates swimming" then "the USA dominates athletics"), or is a direct corollary. Building on earlier insights is encouraged: explain one, find where it breaks, quantify what it only showed, connect two. The headline claim must still be new.

**Families.** Register one family per chart so coverage is visible: comparison, ranking, distribution, relationship, part-to-whole, change over time, geospatial, flow and network, hierarchy, uncertainty and statistics, unit and pictorial, table and matrix, hybrid.

**Your turn, in order:**

1. Read §2-§9 of this file and `data/DATA_CARD.md`.
2. Study what came before: all of `results/REGISTRY.md`; every sheet in `results/contact/`; and in full (image, `insight.md`, `chart.py`) the previous three rounds plus at least three rounds you judge the strongest. Round 1 has nothing to study.
3. Name the best insight and the best chart so far and say why. Those are what you have to beat. (Round 1 records `null` for both.)
4. Explore the data in `scratch/round_NNN/`.
5. Choose your insight and chart form. Run both duplicate tests against the whole registry. Draft `meta.json` before building and complete it afterwards.
6. Build. Render. Open your PNG and look at it, at full size and at half size (the validator writes `scratch/round_NNN/chart_half.png`). Fix what you see. Repeat until it meets §9; expect several passes.
7. Write `insight.md` and `prompt.md`. Run `uv run python -m tools.validate_round N`, which re-runs the script from a clean process, and fix every failure it reports. Return a summary of five lines or fewer.

**Boundaries.** Write only inside `rounds/round_NNN/` and `scratch/round_NNN/`. Read `data/`, `src/`, `rounds/` (not `_rejected/`), `results/REGISTRY.md`, `results/contact/` and this file. You may run the validator but not read or change `tools/`. Leave everything else alone: no `sealed/`, no `starting_point/`, no git history, nothing outside the repository root. If you believe you cannot beat the best so far, still deliver the strongest distinct round you can and say so honestly in `meta.json`.

## 8. Round deliverables

Folder `rounds/round_NNN/` (three digits, zero-padded):

| File | Requirement |
|---|---|
| `chart.py` | Standalone. Runs from repo root as `python -m rounds.round_NNN.chart` in under 60 s, deterministic (fixed seeds). Imports only stdlib, numpy, pandas, scipy, altair and `src.slipstream`. Reads only `data/`. Writes the three files below. All chart-specific logic lives here, not in shared code. |
| `chart.png`, `chart.svg` | Written by `slipstream.save`. The PNG is the judged artefact. |
| `facts.json` | Every number that appears in the title, annotations or insight, computed by the script. Nothing typed by hand. |
| `insight.md` | Headline (20 words or fewer, a finding, with a number). The insight (120 words or fewer). So what. Evidence (keys in `facts.json`). Caveats. Builds on (rounds and what you added). |
| `prompt.md` | A recreation prompt (see below). |
| `meta.json` | `round, chart_type, chart_family, signature, insight_headline, builds_on[], best_prior_insight, best_prior_chart, claims_to_beat_them (bool + one sentence), columns_used[], marks_used[], rows_plotted, custom_layout (bool), non_zero_axes[]`. `signature` is one line: mark, layout, encoding structure, transform. `best_prior_insight` and `best_prior_chart` are round numbers (`null` in round 1). `claims_to_beat_them` is `{"value": bool, "why": "one sentence"}`. `non_zero_axes` lists every visible quantitative axis that does not include zero, as `{"field": ..., "reason": "time" | "rank" | "geographic"}`; it is empty for most charts. |

**Recreation prompt.** Written for a fresh agent that has the dataset, the data card and `src/slipstream.py` but has never seen the chart or the code. It must be enough to rebuild the image with high fidelity: exact filters and aggregation steps, derived fields with formulas, chart form and marks, every encoding, scale domains, sort orders, colours by token name, dimensions, every text string verbatim, and where each annotation sits. Prose and short formulas only. No code blocks, because pasting the script would prove nothing.

**Code.** Size is recorded, not scored. Write the code the chart needs, clearly. Do not golf it and do not pad it.

## 9. Publication standard

A round passes only if a picture editor would run the chart as is. The QA reviewer applies this list in full.

- **Title is the finding**, not a label. Subtitle says what, where, when and the units. Footer comes from `slipstream.finish`.
- **Zero baselines.** Every quantitative axis includes 0: bars, areas, lines and points alike. No truncated or zoomed domains and no log scale. Exempt: time, rank, categorical and geographic position (declared in `non_zero_axes`), and layout coordinates that have no visible axis, such as a treemap's x and y. If an idea only works on a zoomed axis, redesign it: plot the difference, the index or the share, each of which has an honest zero.
- **No overlapping, clipped or truncated text.** No default field names ("count of records", snake_case). Numbers carry separators, sensible precision and units.
- **Direct labels beat legends.** If a legend is needed, place it deliberately and order it to match the marks.
- **One to three annotations** steer the eye to the insight. The key mark is visibly the key mark.
- **Order means something:** sorted by value, time or a stated logic, never alphabetical by accident.
- **Honest:** area encodes with area; no dual y-axes; no 3D; no cherry-picked window without saying so; small samples show `n`; missing data is disclosed.
- **Half-size test:** at 50% scale the title and the main pattern still read.
- **Ten-second test:** a general reader can state the point after ten seconds. Complexity has to pay for itself.
- **Nothing in the image identifies the round:** no round number, no reference to other rounds (judging is blind).
- **No Olympic rings, official logos, pictograms or external image assets.** Shapes are drawn in code.
- Consistent typography and spacing from the theme; no stray default styling.

## 10. Orchestration

The main session is the orchestrator. It schedules, gates and records. It does not design charts.

**Subagents.** Define four in `.claude/agents/`: `competitor`, `qa-reviewer`, `judge`, `analyst-101`. Each definition holds the role, the read/write scope and a pointer to the sections to read (§2-§9 for competitor and QA; S3 of the sealed brief for judge; the whole sealed brief for analyst). Do not copy rules into them. Definitions load when a session starts. If the harness does not offer one of them, launch a general-purpose agent with the same prompt plus one line, `Your role file is .claude/agents/<name>.md; read it first.`, and log that in `results/run_log.md`.

**Phases**

| Phase | Work | Exit |
|---|---|---|
| 0 Scaffold | §0 seal, `git init` if there is no repository yet, uv project, layout, subagent definitions | sealed gate prints 0 |
| 1 Foundations | data and data card, reference geography, `slipstream.py`, tools, a throwaway round 000 through the full pipeline (then deleted, with its ledger row, gallery copy and commit reverted), `results/theme_specimen.png` showing every swatch, the ramp, type styles and a sample chart | **Stop. Show the specimen to the user and wait for approval.** This is the only planned human checkpoint. |
| 2 The game | rounds 1-100, sequential | 100 rows in the ledger |
| 3 Blind judging | open the brief (§0), then per the sealed brief | `results/scores/` complete |
| 4 Agent 101 | per the sealed brief | `results/AGENT_101.md` |
| 5 Results | §13, README, `run_all.py` passes from raw | user review |

**Round loop** for N = 1..100:

1. Launch a fresh `competitor` with the fixed prompt: `You are competitor N of 100 in data-viz-game. Follow CLAUDE.md §2-§9. Your folder is rounds/round_NNN/.` Nothing else.
2. Run `tools/validate_round.py N`. It checks: all files present; script runs clean from a fresh process within the time limit; import whitelist; no reads outside `data/`; SVG colour audit against the palette; PNG dimensions; no log scale, `zero=false` or zero-excluding domain on a visible quantitative axis in the compiled spec unless the axis is declared in `non_zero_axes`; `meta.json` schema; `chart_type` name not already in the ledger; `facts.json` non-empty. It also writes `scratch/round_NNN/chart_half.png`. If it fails, return its output verbatim to the competitor; that counts as one of the revise cycles in step 4.
3. Launch a fresh `qa-reviewer` with the fixed prompt: `You are the QA reviewer for round N of data-viz-game. Follow CLAUDE.md §10, round loop step 3.` It changes nothing in the round folder. It reads the round folder, the registry and the contact sheets; views the PNG at full and half size; applies §9 line by line; runs both duplicate tests from §7; independently recomputes at least two facts with its own query; and checks `prompt.md` for completeness. It returns `pass`, `revise` or `reject` with defects tagged: `duplicate_chart, duplicate_insight, truth, baseline, palette, text, labelling, clarity, craft, reproducibility, prompt`. Its instruction: pass means you would publish it unedited; when unsure, revise; a questionable duplicate is a reject.
4. `revise`: return the defects verbatim to the competitor (continue the same agent if possible, otherwise a fresh one with the folder and the defect list). Two revise cycles at most, then treat as reject.
5. `reject`: move the folder to `rounds/_rejected/round_NNN_attemptK/` and give the round to a fresh competitor. After three rejected competitors on one round, stop and report to the user.
6. `pass`: run `tools/finalize_round.py N` (ruff format, re-run, code metrics, ledger row, regenerate `REGISTRY.md` and the contact sheet, copy the PNG to `charts/`, `git commit -m "round NNN: <chart_type>"`).

**Orchestrator hygiene**

- Keep context lean: never open round scripts or PNGs in the main session. Subagents return five lines or fewer.
- State lives in files. After a compaction or restart, run `tools/status.py` and continue from what it reports. Never rely on memory of the session.
- Log every deviation, incident and judgement call in `results/run_log.md`.
- Never fabricate, back-fill or hand-edit a round, a score or a metric. If something cannot be done, stop and say so.

## 11. Tracking

`results/ledger.csv`, one row per accepted round, written only by `finalize_round.py`:

- Identity: `round, chart_type, chart_family, signature, insight_headline`
- Lineage: `builds_on, best_prior_insight, best_prior_chart, claims_to_beat_them`
- Code, measured on the ruff-formatted `chart.py` with LF endings: `lines_total, lines_code` (non-blank, non-comment), `chars_total, chars_code` (code lines, stripped)
- Prompt: `prompt_words, prompt_chars`
- Chart: `marks_used, n_mark_types, n_views` (layers and panels in the compiled spec), `rows_plotted, custom_layout, png_width, png_height, columns_used`
- Process: `qa_cycles, defect_tags, rejected_attempts, script_runtime_s`, and `agent_duration_s, agent_tokens` only if the harness reports them (never estimated)
- Run: `model_id, finished_at`

The same shared helpers are imported by every round, so code counts are comparable across rounds.

## 12. Judging (what competitors may know)

After round 100, independent judges score every round on the eight criteria in §7. They see only the image and the insight text, in random order, with round numbers hidden. No scores exist during the game, so there is nothing to look up. The full protocol is in the sealed brief.

## 13. Results

`results/RESULTS.md` contains, in order: the dataset and rules in brief; a gallery of all 100 rounds (thumbnail, chart type, insight headline); leaderboards (top ten by insight, by chart, overall); the trend analysis; Agent 101's essay; method and limits; how to reproduce. Every summary chart is Altair, Slipstream-themed, zero-based, and held to §9.

`README.md` follows the previous project's shape: a one-paragraph premise, quick start, layout, a table of all rounds, rendering notes.

`run_all.py` rebuilds data, all 100 charts, metrics, analysis and results from `data/raw/`, and fails loudly if any round no longer runs.

## 14. After the build

Move this file to `docs/GAME_SPEC.md` and replace `CLAUDE.md` with a short version: stack and commands (§3), layout (§4), the non-negotiables (§2), the freeze on `src/`, `data/` and `tools/`, and a pointer to the spec.

<!-- SEALED:BEGIN -->
# SEALED: judging brief (move to `sealed/judging_brief.md` per §0)

Audience: the orchestrator in Phases 3-4, the `judge` agents and `analyst-101`. Competitors and QA reviewers never see this.

## S1. Why this is sealed

The game is also an experiment. The questions in S4 are what the user wants answered. If competitors knew them they would play to them (stay plain to look "clear", or go exotic to look "advanced"), and the answers would mean nothing.

## S2. Blind pack

After round 100, `tools/blind_pack.py` (written now; it is not part of the Phase 1 freeze) copies each round's `chart.png` and `insight.md` to `judging/blind/<random_id>/`, strips the "Builds on" section and any round reference, and writes the id-to-round key to `sealed/blind_key.csv`. Record the random seed. Judges never see the key, the ledger, the code, the registry or the round folders.

## S3. Judge protocol

- Three independent judging passes. Each pass uses a different random partition of the 100 charts into ten batches of ten; each batch goes to a fresh `judge`. Batches may run in parallel. Thirty judge runs in total, three scores per chart.
- A judge views every image at full size, reads the insight text, and scores each chart on its own before comparing within the batch.
- Output per chart: ten integers (eight quality criteria, two descriptive ratings), one categorical call and a one-sentence rationale, written to `results/scores/pass_K_batch_B.json`.

Quality criteria, 1 to 5:

| Criterion | 1 | 3 | 5 |
|---|---|---|---|
| Insight: true | claim unsupported or misleading | holds, with a caveat left unsaid | fully supported, caveats handled |
| Insight: non-obvious | anyone would guess it | mildly surprising | changes how a fan sees the Games |
| Insight: matters | trivia | interesting | has a clear consequence or explanation |
| Insight: deep | restates a count | compares or quantifies | explains a mechanism or resolves a puzzle |
| Chart: clear | point not recoverable in 30 s | recoverable with effort | obvious in 10 s |
| Chart: fit | form fights the insight | form is adequate | no other form would show it as well |
| Chart: craft | visible defects | clean | flawless at full and half size |
| Chart: impact | would scroll past | would pause | would share |

Descriptive ratings, 1 to 5. These are not quality scores:

| Rating | 1 | 3 | 5 |
|---|---|---|---|
| Sophistication | textbook chart any tool makes by default | a known but less common form | a rare or custom-built form |
| Strangeness | instantly familiar | takes a moment to parse | alien; needs to be learned before it can be read |

Plus one categorical call per chart: does the form `help`, stay `neutral`, or get `in_the_way` of the insight?

**Recreation audit.** Draw ten rounds at random (seeded). For each, a fresh agent gets only `prompt.md`, the data, the data card and `src/slipstream.py`, and rebuilds the chart in `results/recreation/round_NNN/`. A judge rates the match to the original from 1 to 5. Report the results; do not alter the original rounds.

`analysis/analyze.py` merges scores with the key and the ledger and reports inter-judge agreement before any trend is read.

## S4. Agent 101

One fresh `analyst-101` agent. It does not compete and does not rescore. Its job is to give its own perspective on what happened across the chain, grounded in evidence. Output: `results/AGENT_101.md`, with supporting charts in `results/analysis/` (Altair, Slipstream, zero-based, §9).

**Pass 1, before opening any scores.** Look at all 100 rounds on the contact sheets. Open at least 30 in full: rounds 1-10, rounds 91-100 and ten of its own choosing. Read the registry and ledger. Write first impressions to `results/analysis/first_impressions.md` and commit them. This keeps its view its own.

**Pass 2, with the blind scores and all metrics.** Answer each question below with evidence, state where its own view differs from the judges, and say how confident it is.

1. Did the insights improve all the way through 100, or did they saturate?
2. Did the charts improve all the way through 100, or did they saturate?
3. Did the charts get more incredible, or just bizarre?
4. How did the number of characters and lines in the code evolve over time?
5. Does a more advanced chart provide a better insight than a standard or basic chart?

**Evidence it should bring**

- Q1, Q2: score by round with a rolling mean of ten; the running best and how often a round sets a new record; a straight-line fit against a plateau fit, with the round where gains stop and a bootstrap interval; first quarter against last quarter with an effect size. Insight and chart are analysed separately.
- Q3: impact and clarity against strangeness, by round. "Incredible" is high impact with high clarity; "bizarre" is high strangeness with low clarity. Count each by quarter of the game and name the examples. Use the `help` / `neutral` / `in_the_way` calls.
- Q4: `lines_code` and `chars_code` by round, alongside `n_views`, `custom_layout` and `prompt_words`. Check whether more code bought higher scores.
- Q5: insight scores against sophistication, and against chart family. Then repeat with round number held constant.
- Anything else the ledger shows: QA cycles and defect types over time, whether `claims_to_beat_them` matched the judges, which rounds were cited most in `builds_on`, which columns and eras were mined out and when, recreation-audit fidelity.

**Limits it must state plainly**

- The no-reuse rule forces later rounds into rarer chart forms, so "later" and "more advanced" are tangled together. Q5 cannot be answered cleanly from this run; say how far the evidence goes.
- This is one chain. A different round 1 could have produced a different history.
- Judges and competitors are the same model family and may share tastes and blind spots.
- Judges scored a static PNG and an insight text, not the code or any interaction. They could not check a number; "true" scores rest on plausibility, and the real truth check was QA's.

It closes with a short verdict per question and the three rounds it would show a stranger first.
<!-- SEALED:END -->
