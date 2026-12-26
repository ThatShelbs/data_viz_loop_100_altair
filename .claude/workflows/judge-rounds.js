export const meta = {
  name: 'judge-rounds',
  description: 'data-viz-game: 30 blind judges, a 10-round recreation audit, and agent 101\'s first pass, all in parallel',
  phases: [{ title: 'Judge' }, { title: 'Recreate' }, { title: 'First impressions' }],
}
// args: { recreate: ["1a2b", ...] }
const MODEL = 'opus'
const PY = '.venv/Scripts/python.exe'
const DONE = { type: 'object', properties: { done: { type: 'boolean' }, note: { type: 'string' } }, required: ['done', 'note'] }
const MATCH = { type: 'object', properties: { match: { type: 'integer', minimum: 1, maximum: 5 }, differences: { type: 'string' } }, required: ['match', 'differences'] }

const batches = []
for (let k = 1; k <= 3; k++) for (let b = 1; b <= 10; b++) batches.push(`pass_${k}_batch_${String(b).padStart(2, '0')}`)

const judge = name => agent(
  `You are a blind judge for data-viz-game. Your role file is .claude/agents/judge.md; read it first. Your batch is judging/batches/${name}.json: ten ids, each a folder judging/blind/<id>/ with chart.png and insight.md. Write results/scores/${name}.json: a JSON list with one object per id, in batch order, with exactly these keys: id, insight_true, insight_non_obvious, insight_matters, insight_deep, chart_clear, chart_fit, chart_craft, chart_impact, sophistication, strangeness (integers 1-5), form ("help", "neutral" or "in_the_way"), rationale (one sentence). Open every image. Use the whole scale: 3 is the middle, 5 is rare.`,
  { label: name, phase: 'Judge', model: MODEL, schema: DONE })

const recreate = async (i, k) => {
  const made = await agent(
    `Recreate a chart from a written prompt, for a reproducibility audit. Read judging/recreate/${i}/prompt.md, data/DATA_CARD.md and src/slipstream.py, and nothing else: do not open rounds/, charts/, results/, judging/blind/ or git history. Write judging/recreate/${i}/chart.py so that it follows the prompt as literally as possible and ends with ss.save(chart, "judging/recreate/${i}"). Use paths relative to the repository root. Run it with: ${PY} -m tools.run ${900 + k} judging/recreate/${i}/chart.py (pandas and Altair are already loaded there). Fix errors, but where the prompt is unclear make a reasonable choice and note it. About five minutes.`,
    { label: `recreate ${i}`, phase: 'Recreate', model: MODEL, schema: DONE })
  if (!made || !made.done) return { id: i, match: null, note: made ? made.note : 'agent failed' }
  const m = await agent(
    `Compare two images: the original judging/blind/${i}/chart.png and a recreation from a written prompt, judging/recreate/${i}/chart.png. Open both. Rate the match from 1 to 5: 1 a different chart, 3 same form and story with visible differences in data, layout or text, 5 practically identical. Name the differences that matter in one or two sentences.`,
    { label: `match ${i}`, phase: 'Recreate', model: MODEL, schema: MATCH })
  return { id: i, ...(m || { match: null }), note: made.note }
}

const first = () => agent(
  `You are agent 101 of data-viz-game. Your role file is .claude/agents/analyst-101.md; read it first. Do Pass 1 of S4 in judging/brief.md now and only that: do not open results/scores/ or judging/blind/. Write results/analysis/first_impressions.md. Name rounds as "round 042". Take about ten minutes; open several images per step. Do not commit.`,
  { label: 'agent 101, pass 1', phase: 'First impressions', model: MODEL, schema: DONE })

const [scores, audit, impressions] = await Promise.all([
  parallel(batches.map(b => async () => (await judge(b)) || (await judge(b)))),
  parallel(args.recreate.map((i, k) => () => recreate(i, k))),
  first(),
])
return { judged: scores.filter(s => s && s.done).length, audit, impressions }
