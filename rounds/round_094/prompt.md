Build a tug-of-war pictogram: ten ropes, one per rival nation, each pulled by drawn figures, with a knot whose position shows the head-to-head result against the United States.

**Data.** Use `data/olympics.parquet`, `data/medal_table.parquet` and `data/reference/noc.csv` (display names). In both the main table and the medal table, keep only years up to 2016 (many team medals are missing from the main table after that) and drop the games "1900 Summer" and "1906 Summer". Set aside the sport Art Competitions.

1. Gold-silver finishes: keep rows with a medal, and drop duplicates on games, sport, event, noc and medal. For each games-sport-event, keep it only if exactly one nation has gold and exactly one has silver. Keep events where exactly one of those two nations is USA. The other is the rival.
2. Count finishes per rival and keep the ten with the most: Great Britain 100, Australia 95, Canada 89, Soviet Union 77, Germany 75, France 59, Japan 50, East Germany 44, Italy 43, China 43. NOC codes are used as they are, with no merging.
3. US share = finishes won by the US / all finishes with that rival x 100, rounded to one decimal for the knot position.
4. Golds: for each rival, take the games labels where both USA and the rival have athletes (rows outside Art Competitions with a non-null noc). Sum `gold` in the medal table for each nation over those games, and subtract its Art Competitions golds (distinct games, event, noc). Ratio = US golds / rival golds, one decimal. US and rival golds by row: Italy 1,103 and 233; East Germany 167 and 145; Australia 1,044 and 148; Soviet Union 315 and 393; Canada 1,092 and 125; Japan 947 and 152; Germany 725 and 304; China 612 and 237; Great Britain 1,103 and 252; France 1,103 and 212.
5. A two-sided binomial test against 50% gives the leads that are clear at the 5% level.
6. Sort rows by unrounded US share, lowest first, with finishes US–rival: Italy 18–25, East Germany 19–25, Australia 53–42, Soviet Union 43–34, Canada 52–37, Japan 30–20, Germany 47–28, China 27–16, Great Britain 63–37, France 39–20.

**Canvas.** One layered view, 1,240 wide by 802 tall, x from 0 to 1,240 and y from 0 at the top, axes hidden. The first 62 px are the header; each row is 74 px. In each row the ground line is 56 px below the row's top and the rope 19 px above the ground.

**Knot.** x = 545 minus 7 x (US share - 50). It is a circle (area 190, no outline) on the rope, with a 5 px vertical ribbon of the same colour running from the centre of the circle down to the ground, so knot and ribbon join without a gap. `blue` if the US share is above 50, otherwise `ink`.

**Figures.** One figure per 100 golds, plus one lighter figure for any remainder, placed last, farthest from the knot. The US team stands left of the knot: first figure 48 px from it, the rest every 19 px further left, in `blue`, the lighter one in `sky`. The rival team mirrors it on the right in `ink`, the lighter one in `slate`. Each figure is about 34 px tall and leans away from the knot, drawn with 3.6 px round-capped lines. For the left team, as offsets (right, up) from its foot point: front leg (10,0) (2,7) (-4,13); back leg (1,0) (-3,6) (-4,13); body (-4,13) (-9,25); arms (-9,24) (-1,18) (6,19); head a circle of area 62 at (-11,32). Mirror the horizontal offsets for the right team. The rope is a `slate` 2.5 px line reaching 12 px beyond the foot point of the outermost figure on each side, drawn behind the figures.

**Background.** A `cloud` band across the whole Australia row, from x = -10 to 1,250. A `mist` 2 px ground line from x = 110 to 715 in every row. Vertical guide lines from y = 52 to the bottom: a dashed `slate` line at x = 545 and thin `mist` lines at 475, 615 and 405.

**Header text.** At y = 14: "United States" (16 px bold `blue`, x = 0); "Who won more of their gold-silver finishes" (12 px `slate`, centred at x = 510); "Rival" (16 px bold `ink`, x = 740). At y = 40, 12 px `slate`, centred on the guide lines: "70% US" (405), "60% US" (475), "Even" in bold (545), "60% rival" (615). Centred at x = 985: "All golds won," (13 px bold `ink`, y = 5) over "US to rival" (13 px `slate`, y = 23). Centred at x = 1,165: "When they finished 1st" over "and 2nd, US–rival", same styles.

**Row text**, vertically centred on the rope. x = 0: US golds as "1,044 golds" (13 px `slate`). x = 740: rival name (16 px bold `ink`, 9 px above the rope) over its golds (13 px `slate`, 11 px below). Centred at x = 985: the ratio as "7.1 to 1". Centred at x = 1,165: the result as "53–42" with an en dash. Both are 17 px bold `ink`, but 22 px bold `blue` in the Australia row.

**Callouts**, 13 px `ink`, left-aligned at x = 125, first line bold, 28 and 45 px below the row's top. East Germany row: "Knot right of the dashed line:" / "the rival won more of the finishes". Soviet Union row: "Fewer golds than the Soviets," / "but ahead when they went 1st and 2nd".

**Title** (two lines): "The US outscored Australia 7.1 to 1 in Olympic golds," / "but only 53–42 when they finished first and second".

**Subtitle** (two lines): "The ten nations that most often shared the top two places with the United States, Summer and Winter Games, 1896-2016." / "One figure is 100 golds; a lighter one is part of 100. The knot shows who took gold more often when the two finished first and second."

**Note** (five lines, then the standard footer from `slipstream.finish`): "Gold-silver finishes only cover events where the rival was good enough to reach the top two, so some evening-out is expected." / "Only the US leads over Germany, Great Britain and France are too large to put down to luck (5% level)." / "Golds: medal table, at Games both nations attended. Finishes: events with one gold and one silver nation. Art competitions and the 1906 Games are left out." / "The data stops at 2016 because many team medals are missing from the athlete records after that. 1900 is left out because the medal table omits Australia's golds." / "Nations as coded in the data: Germany leaves out East and West Germany (1968-1988) but includes the united team of 1956-1964; the Soviet Union is 1952-1988."

There is no legend. Use the Slipstream theme and save with `slipstream.save`.
