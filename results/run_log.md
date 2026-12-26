# Run log

Deviations, incidents and judgement calls, newest last. Times are local.

## Setup, 2026-12-23

- **Dataset:** `moderndive/olympicAthletes` at commit `aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a`. Shapes and hashes match the spec.
- **Competitor model:** `claude-opus-5-6`, named explicitly on every launch. The orchestrating session began on `claude-fable-5-2` and moved to `claude-opus-5-6` during setup, before any competitor was launched.
- **Spec:** proofread before kickoff; the frozen kickoff copy is `starting_point/CLAUDE.start.md`. The only later change to `CLAUDE.md` is the removal of the sealed block (§0).
- **Seal:** the block is out of `CLAUDE.md` (gate prints 0). The `Read` deny rules are in `.claude/settings.json`, but this session does not enforce them: a test read of the sealed file succeeded for the orchestrator and for a subagent. As §0 allows, the run relies on the scoped agent briefs.
- **Parent folder:** the main checkout above this worktree still holds the original, unsealed `CLAUDE.md`. A probe agent confirmed that subagents are given no `CLAUDE.md` text at startup, from either folder. Competitors read the sealed version here by path and are barred from reading outside the repository.
- **Runtime:** loading pandas, SciPy and Altair takes 10-30 s on this machine, which counts towards a round's 60 s limit.
- **Agent types:** the definitions in `.claude/agents/` were created in this session, which cannot launch them by name. Agents are launched as general-purpose agents told to read their role file first (§10).
- **Pipeline test:** a throwaway round 000 went through validation, a real QA review and the accept step. QA correctly returned `revise`; the final `pass` was entered by hand only to test the accept step. The round, its ledger row, gallery copy and events were deleted. A second, deliberately broken round was failed by the validator on every planted fault.

## The game

- **Checkpoint:** the user approved the theme specimen on 2026-12-23 and asked for all 100 rounds, blind judging and agent 101 without stopping. `src/`, `data/` and `tools/` are frozen from this point.
- **Usage figures:** `agent_duration_s` and `agent_tokens` come from the harness's completion notices. Its token count for a resumed agent is cumulative, so each revision is recorded as the increase over that agent's previous count.

## Redesign and restart, 2026-12-23

- **Why:** the user stopped the first run after one accepted round (about 15 minutes) and set a limit: at most 5 hours for the 100 rounds, about 5 minutes per round, at most 1 hour for agent 101, using parallel subagents. The strictly sequential game could not meet that.
- **What changed in the spec:** rounds now run in a rolling window of up to eight; a claim board prevents duplicates between rounds in progress; each build has a five-minute clock; a workflow script does the scheduling. The quality standard (§9) and the independent review did not change.
- **What changed in the tools:** a pool of warm Python workers (a query takes 0.1 s instead of 10-30 s), parallel-safe accept and commit, and automatic notes on overlapping text.
- **Data card:** two caveats added after the first run exposed them: medal-table totals include Art Competitions medals for 1912-1948, and at least 1,000 returning athletes have a new id from 2018.
- **Clean start:** the first run's rounds, ledger and registry were removed from the working tree and are only in git history, which competitors may not read. The game restarts at round 1 with an empty registry.
- **`agent_tokens` dropped:** workflow agents do not report tokens per round. Times now come from timestamps written by the tools.
- **Theme approval** from the first start stands: the theme has not changed.
- **2026-12-24, 70 rounds accepted: review audit.** Median time from submit to verdict fell from about 90 s to about 45 s, so the workflow transcripts of all 133 reviews so far were checked. Every review ran its own query on the data and opened the chart image; the median number of tool calls stayed at 10-14. The speed-up is not from skipped checks. Whether each recomputed the two facts §10 asks for was not checked. First rejection: round 66, attempt 1 (duplicate insight and chart).
- **2026-12-24, Phase 2 done:** 100 rounds accepted in 2 h 1 min (limit 5 h), none left to replay. 183 reviews: 100 pass, 81 revise, 2 reject (rounds 66 and 88, first attempts; archived in `rounds/_rejected/`).
- **2026-12-24, Phase 3:** brief opened in `judging/`, blind pack built with seed 20261223. One insight text had a sentence that mentioned another round; the pack leaves that sentence out. The recreation audit writes to `judging/recreate/<id>/` instead of `results/recreation/round_NNN/`, so the agents rebuilding a chart are not told its round.
- **2026-12-24, judging done:** 30 judge runs, three scores for each of 100 charts. The transcripts show that every judge opened all ten images in its batch and none opened the key or the ledger.
- **2026-12-24, protocol slip in judging:** nine of the 30 judges printed the whole brief instead of S3 only, so they saw the research questions in S4 (pass_1 batches 03, 06; pass_2 05, 07, 09; pass_3 02, 03, 05, 09). They still did not know any chart's round. For the 70 charts scored both by such a judge and by one who had not seen S4, the mean difference is under 0.1 point on every criterion. The scores were kept.
- **2026-12-24, recreation audit:** ten of ten recreations rated 5 of 5 by a judge comparing the two images by eye. One agent got 0.55 where round 81 prints 0.54; round 81's figure is what its script computes, so this is a difference in method.
- **2026-12-24, Phase 4 done:** agent 101's essay is in `results/AGENT_101.md`. Its calculations are in `analysis/agent_101.py`; a re-run gave the same figures.
- **2026-12-24, design weakness, seen after the game:** `tools.brief` shows which rounds earlier competitors named best. 86 of 98 named round 1 as best chart and 86 named round 3 as best insight. The judges rank round 3 first for insight but round 1 only 43rd for charts, so votes probably followed earlier votes. A variant game should hide them. The replay kit keeps them, because it is the same game.
- **2026-12-24, Phase 5:** the spec moved to `docs/GAME_SPEC.md` and `CLAUDE.md` is now the short version (§14).
- **2026-12-24, final check:** `run_all.py` rebuilt everything from `data/raw/`. All 100 charts reproduced and no committed file changed.
