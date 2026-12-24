<!-- SEALED:BEGIN -->
# SEALED: judging brief (move to `sealed/judging_brief.md` per §0)

Audience: the orchestrator in Phases 3-4, the `judge` agents and `analyst-101`. Competitors and QA reviewers never see this.

## S1. Why this is sealed

The game is also an experiment. The questions in S4 are what the user wants answered. If competitors knew them they would play to them (stay plain to look "clear", or go exotic to look "advanced"), and the answers would mean nothing.

## S2. Blind pack

After round 100, `tools/blind_pack.py` (written now; it is not part of the Phase 1 freeze) copies each round's `chart.png` and `insight.md` to `judging/blind/<random_id>/`, strips the "Builds on" section and any round reference, and writes the id-to-round key to `sealed/blind_key.csv`. Record the random seed. Judges never see the key, the ledger, the code, the registry or the round folders.

## S3. Judge protocol

- Three independent judging passes. Each pass uses a different random partition of the 100 charts into ten batches of ten; each batch goes to a fresh `judge`. All thirty judge runs go in parallel, three scores per chart. Allow a judge about five minutes.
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

**Recreation audit.** Draw ten rounds at random (seeded). For each, a fresh agent gets only `prompt.md`, the data, the data card and `src/slipstream.py`, and rebuilds the chart in `results/recreation/round_NNN/`. A judge rates the match to the original from 1 to 5. The audit runs in parallel with the judges. Report the results; do not alter the original rounds.

`analysis/analyze.py` merges scores with the key and the ledger and reports inter-judge agreement before any trend is read.

## S4. Agent 101

One `analyst-101` agent. It does not compete and does not rescore. It has at most one hour, which includes the wait for the judges: pass 1 runs while they work, and `analysis/analyze.py` hands it every statistic and draft chart at the start of pass 2. Its job is to give its own perspective on what happened across the chain, grounded in evidence. Output: `results/AGENT_101.md`, with supporting charts in `results/analysis/` (Altair, Slipstream, zero-based, §9).

**Pass 1, before opening any scores.** Look at all 100 rounds on the contact sheets. Open at least 30 in full: rounds 1-10, rounds 91-100 and ten of its own choosing. Read the registry and ledger. Write first impressions to `results/analysis/first_impressions.md` and commit them. This keeps its view its own.

**Pass 2, with the blind scores and all metrics.** Answer each question below with evidence, state where its own view differs from the judges, and say how confident it is.

1. Did the insights improve all the way through 100, or did they saturate?
2. Did the charts improve all the way through 100, or did they saturate?
3. Did the charts get more incredible, or just bizarre?
4. How did the number of characters and lines in the code evolve over time?
5. Does a more advanced chart provide a better insight than a standard or basic chart?

**Evidence it should bring**

- Q1, Q2: score by round with a rolling mean of ten; the same against `rounds_visible`, which is what a competitor could actually learn from; the running best and how often a round sets a new record; a straight-line fit against a plateau fit, with the round where gains stop and a bootstrap interval; first quarter against last quarter with an effect size. Insight and chart are analysed separately.
- Q3: impact and clarity against strangeness, by round. "Incredible" is high impact with high clarity; "bizarre" is high strangeness with low clarity. Count each by quarter of the game and name the examples. Use the `help` / `neutral` / `in_the_way` calls.
- Q4: `lines_code` and `chars_code` by round, alongside `n_views`, `custom_layout` and `prompt_words`. Check whether more code bought higher scores.
- Q5: insight scores against sophistication, and against chart family. Then repeat with round number held constant.
- Anything else the ledger shows: QA cycles and defect types over time, whether `claims_to_beat_them` matched the judges, which rounds were cited most in `builds_on`, which columns and eras were mined out and when, recreation-audit fidelity.

**Limits it must state plainly**

- The no-reuse rule forces later rounds into rarer chart forms, so "later" and "more advanced" are tangled together. Q5 cannot be answered cleanly from this run; say how far the evidence goes.
- This is one chain. A different round 1 could have produced a different history.
- Rounds overlapped: a competitor could not see up to seven of its nearest predecessors, only their claims. Neighbouring rounds are closer to independent tries than to answers to one another.
- Each competitor had about five minutes. A plateau may be a limit of the clock, not of the agents or the data.
- Judges and competitors are the same model family and may share tastes and blind spots.
- Judges scored a static PNG and an insight text, not the code or any interaction. They could not check a number; "true" scores rest on plausibility, and the real truth check was QA's.

It closes with a short verdict per question and the three rounds it would show a stranger first.
<!-- SEALED:END -->
