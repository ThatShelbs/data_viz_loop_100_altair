# Recreation prompt

Build a vertical waterfall chart in Altair showing where Great Britain's extra Summer gold medals came from, with the shared theme and helpers in `src/slipstream.py`.

## Data

Read `data/olympics.parquet`. Keep Summer rows with medal Gold and year 1980 or later. Collapse teammates by keeping one row per distinct year, sport, event and noc. For the chart use noc GBR and years to 2016. Count golds per sport in two periods: before = 1980-1996, after = 2000-2016 (five Games each). Change = after minus before. The totals are 21 and 95 and must match the gold column of `data/medal_table.parquet` (GBR, Summer).

Seated sports: Cycling, Sailing, Rowing, Equestrianism, Canoeing. All others form the second group. For the benchmark, take the golds of all nations in 2000-2016 and compute the share in the five seated sports: 323 of 1,511, 21%.

## Columns, left to right (14)

1. 1980-1996: from 0 to 21.
2. Seated group, by descending change: Cycling +24 (1 to 25), Sailing +11 (1 to 12), Rowing +7 (5 to 12), Equestrian +6 (0 to 6), Canoeing +5 (0 to 5).
3. Other group, by descending change: Boxing +6 (0 to 6), Athletics +3 (9 to 12), Gymnastics +2, Taekwondo +2, Tennis +2, Triathlon +2 (each 0 to 2), then "4 more" +4, which pools the sports with a change of 1 (diving, golf, modern pentathlon, swimming).
4. 2000-2016: from 0 to 95.

Each step's rectangle starts at the running total and ends at the running total plus its change. Hockey and shooting did not change and are not drawn.

## Form and scales

Plot area 1,240 by 600. Horizontal position is the column index 0 to 13, domain -0.5 to 13.5, no axis. Rectangles span index plus or minus 0.38. The vertical scale is linear, 0 to 106, not niced, ticks and mist gridlines at 0, 20, 40, 60, 80, 100, axis title "Gold medals". A slate rule 1 px thick joins the top right corner of each column to the next column at the running total. Behind everything, a blue rectangle at 7% opacity runs from index 0.5 to 5.5 over the full height, marking the seated group.

Fills: the two totals ink, seated sports blue, other sports slate, all solid. No legend.

## Text on the chart

- Above each column, centred, 13 px above its top, bold: "21" and "95" in ink at 24 px; "+24", "+11", "+7", "+6", "+5" in blue at 16 px; the rest in slate at 15 px.
- Below the zero line, centred: the name in bold ink 13 px (18 px down) and under it (37 px down) a slate 12 px line. That line is "five Games" for the totals, the two counts such as "1 to 25" for sports, and "+1 each" for "4 more".
- Left-aligned at index 0.65, height 95.5: "Sitting down: +53", bold blue 22 px. At height 90, ink 14 px, two lines: "72% of the rise, from five sports that" / "award only 21% of all Summer golds".
- Left-aligned at index 5.62, height 54: "All other sports: +21", bold slate 18 px. At height 49.5, slate 14 px: "These sports award the other 79% of golds".

## Title, subtitle, footer (through `finish`)

Title, two lines: "Britain's Summer Olympic golds jumped from 21 to 95," / "and 72% of the rise came in sports done sitting down"

Subtitle, two lines: "Gold medals won by Great Britain at the five Summer Games of 1980-1996 and the five of 2000-2016." / "Each step is one sport's extra golds. Under each name: its golds in the first period and in the second."

Note, one empty line and then three lines: "Sitting down is our label for the main position: sprint cyclists also stand, sailors also lean out, and one of the five canoeing golds came in a kneeling boat." / "4 more: diving, golf, modern pentathlon, swimming. No change: hockey and shooting. One gold per event, however many teammates. Boycotts thinned the field in 1980 and 1984." / "Stops at 2016 because later team golds are missing from the athlete records: they hold 14 of Britain's 22 golds from Tokyo 2020." The standard source line follows.

Save with `save`.
