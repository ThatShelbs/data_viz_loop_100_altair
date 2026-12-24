Build a forest plot in Altair with the `src/slipstream.py` theme that shows how often a beaten Olympic champion nation wins the title straight back.

**Data.** Use `data/olympics.parquet`. Drop year 1906, years after 2016 and the sport "Art Competitions". Recode noc EUN and RUS to URS; merge nothing else.

**Streaks.** For each event name, list the years it was held in order. For each nation that ever won gold in it, walk through those years. A streak is an unbroken run of held editions in which the nation won gold (shared golds count). The defeat is the first held edition after the run in which it did not win gold. The follow-up is the next held edition after the defeat. Keep a streak only if the nation had at least one entry in the event at the defeat, and a follow-up exists by 2016. "Won back" is true if the nation won gold at the follow-up. A nation that did not enter the follow-up counts as not won back.

**Rows.** For each row compute k = won back, n = streaks, share = k / n, and the 95% Wilson interval (z = 1.96). First block, by streak length: One title (276 / 2,149, 13%), Two in a row (78 / 403, 19%), Three in a row (25 / 112, 22%), Four in a row (17 / 44, 39%), Five in a row (11 / 20, 55%), Six or more in a row (12 / 25, 48%). Second block: "USA, one title" (60 / 286, 21%), "USA, four or more in a row" (23 / 45, 51%), "All others, one title" (216 / 1,863, 12%), "All others, four or more in a row" (17 / 44, 39%).

**Layout.** One layered chart, 1,120 px wide and about 634 px high, drawn in layout coordinates with hidden axes: x from 0 to 1,120 px, y in row units of 44 px, from 0 at the top to 14.4. The percent scale runs from 0% at x = 420 to 80% at x = 1,000. First-block rows sit at y = 1.6, 2.6, 3.6, 4.6, 5.6, 6.6; second-block rows at 9.6, 10.6, 11.9, 12.9.

**Marks.** Vertical `mist` gridlines at 0, 20, 40, 60 and 80%, running from y = 0.95 to 7.1 and again from 9.1 to 13.8, so there is a gap between the blocks. A dashed `slate` vertical line (dash 5, 4) at the one-title share, continuous from 0.95 to 13.8. In each row, a horizontal rule 5 px thick at 40% opacity spans the interval, with a filled circle at the share. Highlighted rows ("Six or more in a row" and the two "four or more in a row" rows) are `blue` with circles of size 260 and bold labels. The others are `slate` with circles of size 150 and `ink` labels in normal weight.

**Text columns.** Row label left-aligned at x = 0, 15 px. "k / n" with thousands separators, right-aligned at x = 370, `slate`, 15 px. Share as a whole percent, left-aligned at x = 1,045, bold 18 px, in the row colour. Percent tick labels, `slate` 13 px, centred at y = 14.15.

**Headings** at y = 0.5: "Titles in a row before defeat" (bold 16 px `ink`, x = 0); "Won back / beaten" (13 px `slate`, right-aligned at 370); "Share that won the title back at the next Games" (13 px `slate`, x = 420); "Share" (13 px `slate`, x = 1,045). At y = 8.6, x = 0: "Not just American strength" (bold 16 px `ink`). At y = 7.55, 8 px right of the dashed line: "Dashed line: 13%, the rate after a single title" (13 px `slate`).

**Title, two lines:** "Beaten Olympic dynasties bounce back: after six or more titles in a row," / "48% won it back at the next Games, against 13% after a single title".

**Subtitle, two lines:** "When a nation holding an Olympic title was beaten, how often did it win that event back at the next Games?" / "Every event, Summer and Winter, 1896-2016. Dots are the observed share, bars the 95% confidence interval."

**Note, four lines above the standard source line from `slipstream.finish`:**
"In a row means each time the event was held. Next Games means the next time it was held. Shared titles count. Defeats with no later edition by 2016 are left out."
"Defeats where the nation did not enter are left out, including two long Soviet gymnastics streaks that ended in 1984. The Soviet Union, the 1992 Unified Team and Russia count as one."
"A nation that did not enter the event next time counts as not winning back. Without those cases the shares are 50% after six or more and 15% after one."
"Some streaks overlap in time and nation, so the intervals are a guide. Art Competitions and the 1906 Games are left out. Stops at 2016 because event names change after it."
