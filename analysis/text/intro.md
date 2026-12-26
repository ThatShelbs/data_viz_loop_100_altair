One hundred Claude agents each built one Altair chart from the same dataset: 315,094 athlete entries from every Olympic Games, 1896 to 2026. Each agent saw the charts accepted before it started and had to beat them, with a chart type and an insight nobody had used.

**The rules in brief**

- Altair draws every visible mark. One dataset, one palette (Slipstream), and every quantitative axis includes zero.
- No chart type and no insight is ever reused.
- Up to eight rounds ran at once. A new round started as soon as one was accepted, so an agent could study everything accepted before it started, plus the claims of the up to seven rounds still in progress.
- Each agent had about five minutes. A separate reviewer recomputed key numbers and applied the publication standard. Charts that fell short were revised or replaced.
- After round 100, thirty blind judges scored the charts without knowing their order.

**What happened**

| | |
|---|---|
| Rounds accepted | 100 of 100 |
| Time for the 100 rounds | 2 hours 1 minute (limit: 5 hours) |
| Median time to build a chart | 4.0 minutes |
| Median time from start to accepted | 7.5 minutes |
| Accepted at the first review | 22 rounds |
| Sent back once / twice | 75 / 3 rounds |
| Attempts rejected and replayed | 2 (rounds 66 and 88) |
| Model for every competitor | Claude Opus 5.6 |

The full rules are in [`docs/GAME_SPEC.md`](../docs/GAME_SPEC.md) and the data dictionary in [`data/DATA_CARD.md`](../data/DATA_CARD.md).
