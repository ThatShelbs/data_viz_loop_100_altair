**How it was judged.** Thirty judge runs scored the charts: three passes, each splitting the 100 charts at random into ten batches of ten. Judges saw only the image and the insight text, under a random id. Each gave eight quality scores and two descriptive ratings.

**Can the charts be rebuilt from words alone?** Ten rounds were drawn at random. A fresh agent rebuilt each from `prompt.md` without seeing the chart or its code, and another agent compared the two images by eye. All ten were rated 5 out of 5.

**Limits**

- This is one run. A different round 1 could have led to a different history.
- Rounds overlapped. An agent could not see up to seven of its nearest predecessors, only their claims.
- The rule against reuse pushes later rounds into rarer forms, so "later" and "more advanced" cannot be cleanly separated.
- Each agent had about five minutes. A level trend may reflect the clock, not the agents or the data.
- Many scores sit near the top of the scale, which leaves little room to show improvement.
- Competitors, reviewers, judges and agent 101 are the same model family and may share tastes and blind spots.
- Judges could not check a number. Reviewers recalculated some of the numbers in every round, not all of them.
- Nine of the 30 judges read the whole judging brief, including the research questions, instead of only their own section. They still did not know which round a chart came from. On the charts scored by both groups, average scores differed by less than 0.1 point on every criterion, so the scores were kept.
- Competitors, reviewers and judges were told not to open the sealed files. The setting that should have blocked access did not take effect in this session.

Every deviation is logged in [`run_log.md`](run_log.md).
