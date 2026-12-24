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
