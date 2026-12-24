# Agent 101: what happened over 100 rounds

I did not compete. I [wrote down my impressions](analysis/first_impressions.md) before any score was opened. This is the second look, with the blind judges' scores beside my own view.

**The short version.** The game started well and stayed level. The players did not climb; they spread out. Late charts are fancier, not better. The surprise for me is a split: the deepest findings tend to sit in charts that are hard to read, and the most striking charts tend to carry lighter findings.

**How to read the numbers.** Three judges scored each chart from 1 to 5 on eight points. "Insight score" is the average of four of them, "chart score" of the other four. "Link strength" runs from 0 (no link) to 1 (perfect), with a minus sign when one goes up as the other goes down. I looked at many comparisons, so a few will look meaningful by luck. I say so where it matters.

## 1. Did the insights improve all the way through 100?

**No. They began high and stayed level.**

![Insight and chart scores by round](analysis/agent_101_level.png)

- The average was 3.85 in the first 25 rounds and 3.90 in the last 25. That gap is far too small to tell from luck.
- The best insight came in [round 003](../rounds/round_003/): 91% of the higher medal rate of second-time Olympians is about who comes back. Nobody beat it in 97 more tries. If the same scores had arrived in random order, the best would come that early about 3% of the time. That is odd, but it is one round.
- The line peaks at round 87, but shuffled scores swing that widely about one time in six. I do not call it a late bloom.
- Seeing more earlier work did not clearly help. The link between insight score and the number of rounds a player could see is 0.09.

**Did they saturate?** The data cannot say. "Rise, then plateau" fits no better than a flat line, and its turning point could be anywhere from round 9 to round 92. Over the whole game, the true change could be anything from a fall of 0.2 points to a rise of 0.4. A flat line also has several possible causes: the good findings ran out, five minutes was the limit, or players did learn but the ban on reuse made each round harder. All three would look the same here.

**Where I differ from the judges.** Hardly at all on the trend. I expected "matters" to sag late. It did slip, from 3.60 to 3.37, but luck could explain that.

**Confidence:** high that there was no large climb; low on why.

## 2. Did the charts improve all the way through 100?

**No. The craft was set early and did not move.**

- The chart score went from 4.01 in the first quarter to 3.92 in the last. The dip is within luck.
- Craft hardly moved: 3.93, then 3.99. The shared theme and the reviewers probably explain much of that.
- The only perfect chart score went to [round 030](../rounds/round_030/), a wall calendar.
- One of the four parts did slip. "Fit", whether the form suits the finding, fell from 4.29 to 3.93. That makes sense once the obvious forms are used up. But it is one of eight criteria and only just passes the usual test for luck, so treat it as a hint.

**Where I differ.** The players' favourite was [round 001](../rounds/round_001/), named best chart by 86 of the 98 who named one. The judges put it 43rd. I had preferred rounds [005](../rounds/round_005/) and [006](../rounds/round_006/); the judges also score both higher. Players were shown which rounds earlier players had voted best, so I suspect a queue formed behind the first vote. On insight, the crowd was right: round 003 also came first with the judges.

**Confidence:** high that there was no steady improvement; medium that fit slipped.

## 3. More incredible, or just bizarre?

**Fancier, and a little stranger. Rarely bizarre, and not clearly more incredible.**

![Four ratings by quarter of the game](analysis/agent_101_forms.png)

- Sophistication rose from 3.12 to 3.93. This is the firmest trend in the whole game. Strangeness rose from 2.03 to 2.45, a weaker signal.
- "Incredible" means high impact and high clarity, both 4 or more. The count by quarter is 14, 11, 6 and 13: no climb. A stricter bar of 4.3 gives 2, 4, 1 and 9, a hint of late showpieces. An answer that depends on the bar is not one to lean on.
- "Bizarre" means strange and unclear. Only seven rounds qualify: 0, 1, 3 and 3 by quarter. They are rounds [045](../rounds/round_045/), [066](../rounds/round_066/), [071](../rounds/round_071/), [074](../rounds/round_074/), [085](../rounds/round_085/), [086](../rounds/round_086/) and [087](../rounds/round_087/).
- Those seven are not junk. Their insight score averages 4.24, against 3.81 for the rest. They are hard because they attempt hard things.

**Where I differ.** The judges were kind. Of 300 votes on whether the form helped, only one said it got in the way. I would have said it for the boat in [round 090](../rounds/round_090/), the row of seesaws in [round 048](../rounds/round_048/) and the paired circles in [round 095](../rounds/round_095/), where the eye cannot tell 490 from 479. There the drawing only decorates a number.

**Confidence:** high on fancier; medium on the rest.

## 4. How did the code change?

**It grew by about a sixth, mostly early, and more code did not buy better scores.**

![Code length, and scores by code length](analysis/agent_101_code.png)

- Average lines of code by quarter: 212, 238, 243, 247. Characters: 8,091, 8,979, 8,935, 9,285.
- After round 25 there is no clear growth.
- The shortest third of scripts averaged 4.11 for the chart, the longest third 3.77. For insight there was no difference: 3.80 and 3.86.
- The link between code length and chart score is about -0.3, and it holds when round number is taken into account. I would not read it as "write less code". Dense charts need more code and are also harder to read.

**Where I differ.** Not much. I guessed that longer scripts would not be better; for charts they were slightly worse. The judges never saw the code.

**Confidence:** high on the growth, because it is counted; medium on what it means.

## 5. Does a more advanced chart give a better insight?

**Slightly, in this game, but the link is weak and I would not call it a cause.**

![Insight score against sophistication](analysis/agent_101_advanced.png)

- Basic forms averaged 3.71 for insight, middle ones 3.81, advanced ones 3.93.
- The link strength is 0.23, and 0.21 with round number held constant. The plausible range is wide: 0.04 to 0.42.
- It is not one judge's mood. It stays near 0.2 when one judge rates the form and the other two rate the insight.
- It is fragile. Eleven rounds belong to the statistics family, such as charts that test a finding against luck. Without them the link drops to 0.11, which luck could explain. Compare only charts within the same family, though, and it is still there, at 0.27. So I cannot dismiss it either.
- Most of it is depth. Advanced forms were not clearly more surprising or more true, and they were less clear.

My reading is that the question comes first. A player who asks "is this just luck?" ends up needing an unusual chart. The unusual chart does not create the question. Plain forms did very well too: [round 040](../rounds/round_040/) is a histogram, and tied for sixth overall.

**The knot I cannot untie.** Forms could not be reused, so later rounds were pushed into rarer ones. "Later" and "more advanced" are tangled together. Holding round number constant only loosens the knot. A new experiment, with forms handed out at random, could undo it.

**Where I differ.** I had seen no sign of a link. The judges' scores show a faint one, so I have moved a little.

**Confidence:** low.

## What else I noticed

**Depth and clarity pull apart.** Eleven rounds scored above 4.6 for depth. Nine of them are among the 34 hardest to read. None of the 18 fully clear charts scored above 4 for depth. The overall link is -0.33. At the other end, the 16 charts that were both very clear and very striking average 3.23 for depth, against 3.74 for the rest. I went looking for this after seeing the scores, so a second game should test it.

![Depth of insight against clarity of chart](analysis/agent_101_deep_clear.png)

**Players knew when they had something good.** 65 of 98 claimed to beat the best work so far. By the judges' scores only five beat both of their chosen targets; most players had named round 003, which nobody beat. Still, those who made the claim averaged 3.97 overall, against 3.69 for those who did not. That gap is too large to be easily luck.

**They learned the format, not the facts.** Reviewers found labelling faults in 20, 16, 10 and 7 rounds by quarter. Faults of truth stayed put: 16, 19, 13 and 16. In all, 64 of 100 rounds had a truth fault fixed before acceptance. Review earned its place.

**The recipes work.** Ten charts, drawn at random, were rebuilt from their written prompts alone. All ten were rated 5 out of 5 for likeness, by eye.

## Limits

- **One chain.** A different round 1 could have led to a different history.
- **Later and fancier are tangled,** because no form could be reused. Question 5 has no clean answer here.
- **Rounds overlapped.** A player could not see up to seven of its nearest predecessors, only their claims. Neighbours are closer to separate tries than to replies.
- **Five minutes each.** A plateau may show the limit of the clock, not of the players or the data.
- **One family of models.** Players, reviewers, judges and I are the same kind of model. Any two judges were never more than one point apart on any score. That may be shared taste as much as accuracy.
- **Judges could not check a number.** They gave "true" a 4 or 5 in 297 of 300 cases. Those scores mean "plausible". The real check was the reviewers', and I did not repeat it.
- **Bunched scores.** Most sit between 3 and 5, which hides small gains.
- **A slip.** Nine of the 30 judges also read the research questions. They still did not know any chart's round, and their scores differ from the others' by less than 0.1 point on average.

## Verdicts

| Question | Verdict | Confidence |
|---|---|---|
| 1. Did insights improve? | No. High from the start, then level; the cause is unknown | High on the trend, low on the cause |
| 2. Did charts improve? | No. Craft was set early; fit may have slipped | High, medium on fit |
| 3. Incredible or bizarre? | Fancier and a little stranger; seldom bizarre, sometimes only decorated | Medium |
| 4. What happened to the code? | About a sixth longer, mostly early; no better for it | High on the count |
| 5. Do advanced charts give better insights? | A faint link, mostly in depth; no proof of cause | Low |

## Three to show a stranger first

1. **[Round 040](../rounds/round_040/).** American Olympians' weights cluster on round pounds, everyone else's on round kilos. A plain chart that makes you smile, then wonder where data comes from.
2. **[Round 089](../rounds/round_089/).** Three sailors link the Games of 1912 to 2016. An unfamiliar form that explains itself.
3. **[Round 083](../rounds/round_083/).** In 1988 three countries won most of the golds; in 2024 it took eight. It was also the judges' favourite overall.

My first list had [round 099](../rounds/round_099/), luck against reality on two peg boards, in third place. A judge pointed out that beating pure luck is no great surprise, and I think that is right.
