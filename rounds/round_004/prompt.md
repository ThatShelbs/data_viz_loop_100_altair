# Recreate this chart

Build a three-column Sankey diagram in Altair with the Slipstream theme enabled. It shows what individual Olympic champions did in the same event at the next Games.

## Data

Read `data/olympics.parquet`. Drop Art Competitions, keep years 1948 to 2016 (both seasons), and drop exact duplicate rows.

1. For each year, season and event, count distinct athlete ids per medal colour. The event is individual if the smallest of those counts is 1.
2. Take gold rows in individual events, one per athlete, year and event. Each is a title.
3. The next Games is the following edition of the same season in the data. Drop titles won at the last edition of each season (Summer 2016, Winter 2014), so the titles kept run from 1948 to 2012.
4. Set aside titles whose event name does not appear at the next Games (87). From the rest, set aside Summer titles whose next Games is 1980 or 1984 (288). 2,994 titles remain.
5. Outcome of each title: if the same id has a row in the same event at the next Games, use the best medal there: gold (336), silver (201), bronze (148) or no medal (810). Otherwise, if the id appears in any event at the next Games of that season, "other" (182). Otherwise "absent" (1,317).
6. Percentages are shares of 2,994, rounded to whole numbers. Boxing: 163 titles, of which 120 (74%) have the outcome "absent".

## Layout

Plot area 1,160 wide by 600 tall, both axes hidden, x domain 0 to 1,160, y domain 600 to 0 so y runs downwards. Heights are 0.17 px per title. Nodes are 14 px wide rectangles with left edges at x = 170, 540 and 900.

- Left column: one continuous stack from y = 45, in the order gold, silver, bronze, no medal, other, absent.
- Middle column: gold, silver, bronze and no medal stacked without gaps from y = 20; "other" starts at y = 352; "absent" starts at y = 422.
- Right column: gold starts at y = 0, silver at 97, bronze at 171, no medal at 236.

Ribbons are area marks from the right edge of one node to the left edge of the next, with constant vertical thickness, 41 points each, and smoothstep easing: y = start + (end - start) * t * t * (3 - 2t). The four defended outcomes have a ribbon in both gaps, so each colour runs from left to right. "Other" and "absent" have only the first.

## Colour

Gold `ink`, silver `blue`, bronze `sky`, and the other three `slate`. Nodes are solid. Ribbon fill opacity: gold 0.92, silver and bronze 0.65, no medal 0.3, other and absent 0.16. White background, no legend, no strokes.

## Text

All text is middle-baselined. Bold labels are `ink`; secondary lines are 13 px `slate`.

- Right-aligned at x = 156, centred on the left stack (y about 299): "2,994" bold 26 px, 14 px above the centre; "individual titles" 14 px below it.
- Right-aligned at x = 554, y = 4, bold 16 px: "Defended the title: 1,495, 50% of all".
- Left-aligned at x = 928, centred on each right-hand node, label above and count below: "Won it again" (bold 22 px, offsets 13 px) with "336 titles, 11% of all"; then with bold 16 px labels and 11 px offsets, "Took silver" with "201 titles, 7% of all", "Took bronze" with "148 titles, 5% of all", "Defended, no medal" with "810 titles, 27% of all".
- Left-aligned at x = 568, centred on the "other" node, bold 16 px: "Back, in other events only" with "182 titles, 6% of all".
- Left-aligned at x = 568 beside the "absent" node: "Not at the next Games" bold 22 px at y = 510; "1,317 titles, 44% of all" at y = 536; "In boxing: 120 of 163 titles, 74%" at y = 558.

Title, through `slipstream.finish`: "Half of Olympic champions don't defend their title, and only 1 in 9 wins it again"

Subtitle, two lines: "What individual gold medallists did in the same event at the next Games, Summer and Winter, titles won 1948-2012." and "Band thickness shows the number of titles."

Note, two lines above the standard footer: "Left out: 87 titles in events not listed under the same name at the next Games, and 288 whose defence fell at the boycotted 1980 and 1984 Summer Games." and "An athlete with several titles counts once for each. Stops at 2016 because event names change in the data after that."

Save with `slipstream.save`.
