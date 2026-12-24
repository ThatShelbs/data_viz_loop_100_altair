export const meta = {
  name: 'play-rounds',
  description: 'data-viz-game: play the listed rounds in a rolling window of competitors, each reviewed by an independent QA agent',
  phases: [{ title: 'Build' }, { title: 'QA' }, { title: 'Revise' }],
}

// args: { rounds: [1, 2, ...], window: 8 }
const queue = [...args.rounds]
const WINDOW = args.window || 8
const MODEL = 'opus'
const REVIEWS = 3
const ATTEMPTS = 4

const BUILD = {
  type: 'object',
  properties: { submitted: { type: 'boolean' }, summary: { type: 'string' } },
  required: ['submitted', 'summary'],
}
const VERDICT = {
  type: 'object',
  properties: {
    verdict: { enum: ['pass', 'revise', 'reject'] },
    recorded: { type: 'boolean', description: 'tools.review ran without an error' },
    defects: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'recorded', 'defects'],
}

const id = n => String(n).padStart(3, '0')
const bullets = list => list.map(d => `- ${d}`).join('\n')
const competitor = n =>
  `You are competitor ${n} of 100 in data-viz-game. Your role file is .claude/agents/competitor.md; read it first, then follow CLAUDE.md §2-§9. Your folder is rounds/round_${id(n)}/.`
const reviewer = n =>
  `You are the QA reviewer for round ${n} of data-viz-game. Your role file is .claude/agents/qa-reviewer.md; read it first.`

const build = (n, k) => agent(competitor(n), { label: `build ${id(n)}${k > 1 ? ` try ${k}` : ''}`, phase: 'Build', model: MODEL, schema: BUILD })
const revise = (n, defects) =>
  agent(`${competitor(n)}\n\nYou are revising this round. Defects, verbatim:\n${bullets(defects)}`, { label: `revise ${id(n)}`, phase: 'Revise', model: MODEL, schema: BUILD })
const review = (n, i, defects) => {
  const again = i > 1 ? `\n\nThis is review ${i} of at most ${REVIEWS}. The previous review returned these defects:\n${bullets(defects)}\nCheck that each is fixed and that the fixes broke nothing. Raise something new only if it is truth, baseline or a duplicate.` : ''
  const last = i === REVIEWS ? ' This is the last review: pass or reject, no revise.' : ''
  return agent(reviewer(n) + again + last, { label: `qa ${id(n)}${i > 1 ? ` #${i}` : ''}`, phase: 'QA', model: MODEL, schema: VERDICT })
}

async function attempt(n, k) {
  let built = await build(n, k)
  let defects = []
  for (let i = 1; i <= REVIEWS; i++) {
    if (!built || !built.submitted) {
      built = await revise(n, defects.length ? defects : ['reproducibility: tools.submit has not printed SUBMITTED for this round. Finish the missing files, fix every FAIL line and submit.'])
      if (!built || !built.submitted) return false
    }
    let v = await review(n, i, defects)
    if (!v || !v.recorded) v = await review(n, i, defects)
    if (!v) return false
    if (v.verdict === 'pass') return v.recorded
    if (v.verdict === 'reject' || i === REVIEWS) return false
    defects = v.defects
    built = await revise(n, defects)
  }
  return false
}

const accepted = [], failed = []
async function play(n) {
  for (let k = 1; k <= ATTEMPTS; k++) {
    if (await attempt(n, k)) {
      accepted.push(n)
      log(`round ${id(n)} accepted, ${accepted.length} of ${args.rounds.length}`)
      return
    }
    log(`round ${id(n)}: attempt ${k} did not make it`)
  }
  failed.push(n)
}

await new Promise(done => {
  let active = 0
  const pump = () => {
    while (queue.length && active < Math.min(WINDOW, 2 + accepted.length + (args.warm || 0))) {
      const n = queue.shift()
      active++
      play(n).catch(e => { failed.push(n); log(`round ${id(n)} error: ${e.message}`) }).finally(() => { active--; pump() })
    }
    if (!active && !queue.length) done()
  }
  pump()
})
return { accepted: accepted.length, failed }
