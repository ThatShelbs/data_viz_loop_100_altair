# Recreation prompt

Build a diverging unit grid in Altair with the Slipstream helpers (`enable`, `finish`, `save`). One small square is one event entered by a Summer Olympic host.

## Data

Read `data/olympics.parquet`. Keep Summer rows from 1948 to 2016 and drop rows whose city is "Stockholm". Use 15 hosts, in time order, as year, NOC, label: 1952 FIN Finland; 1956 AUS Australia; 1960 ITA Italy; 1964 JPN Japan; 1968 MEX Mexico; 1972 FRG West Germany; 1976 CAN Canada; 1988 KOR South Korea; 1992 ESP Spain; 1996 USA United States; 2000 AUS Australia; 2004 GRE Greece; 2008 CHN China; 2012 GBR Great Britain; 2016 BRA Brazil. 1980 is omitted because the United States, West Germany and Japan boycotted, which eased the way to medals for the host, the Soviet Union. 1984 is omitted because the host, the United States, did not compete in 1980, so there is nothing to compare.

For each host take the distinct event names it entered at home. Compare with the Games four years earlier:

- "regular": the host also entered that event name four years earlier.
- "added": some country entered that event name four years earlier, but the host did not.
- If nobody entered that event name four years earlier, the event was not listed under the same name four years earlier. Leave it out of the chart, but count these (230) and how many brought the host a medal (68, or 30%). They are not all new events: some were held at earlier Games or were relabelled.

An event is "won" if any host athlete has a medal in it at the home Games. Check totals: regular 422 won of 1,844; added 51 won of 889.

## Layout

Plot 1,210 by 1,120 logical pixels, one data unit per pixel, no axes. The x domain runs from -790 to 420. The y domain runs from -58 at the top to 1,062 at the bottom. Hosts are stacked top to bottom in time order, 73 units apart, starting at y = 0.

Each host has two blocks of squares, five squares high, filling column by column from top to bottom. Squares sit on a 12-unit pitch and are inset 1 unit on every side, so each is 10 by 10. The regular block grows left from x = -7; the added block grows right from x = 7. Within each block, won events come first, next to the spine, then the rest; ties go by event name.

Marks: rectangles. Won squares are `blue`, fully opaque. Other squares are `slate` at 0.24 opacity. The spine is a vertical `ink` rule at x = 0, 1.5 px wide, over the full height.

## Text in the plot

- At x = -790, left-aligned, for each host: the country label, bold 14 px `ink`, 9 units above the middle of the block (the middle is 30 units below the block top), and the year, 13 px `slate`, 10 units below the middle.
- Left of each regular block, 10 units beyond its outermost column, right-aligned, 13 px `slate`: "won of total", for example "15 of 78".
- Right of each added block, 10 units beyond its outermost column, left-aligned, bold 13 px `ink`: for example "3 of 47".
- Headings at y = -44, bold 16 px `ink`: "Already entered at the previous Games", right-aligned at x = -14, and "Added for the home Games", left-aligned at x = 14.
- Below them at y = -22, bold 14 px `blue`, with the same alignment: "Medal in 422 of 1,844 events (23%)" and "Medal in 51 of 889 events (6%)".

Expected added counts in host order: 3 of 47, 4 of 71, 6 of 58, 1 of 46, 6 of 78, 3 of 14, 0 of 39, 3 of 106, 5 of 59, 0 of 7, 1 of 34, 5 of 106, 7 of 67, 4 of 64, 3 of 93.

## Title block and footer

Title: "On average, Olympic hosts add 59 events they skipped last time and medal in just 3"

Subtitle, line 1: "Events entered by 15 Summer hosts, 1952-2016. One square is one event: blue if the host won at least one medal in it, grey if not."

Subtitle, line 2: "Left, events the host had also entered four years earlier. Right, events that were on the programme four years earlier but the host had skipped."

Note, line 1: "Left out: 230 entries in events not listed under the same name four years earlier. Hosts won a medal in 68 of them (30%)."

Note, line 2: "1980 is omitted because the United States, West Germany and Japan boycotted, which eased the way to medals for the host, the Soviet Union."

Note, line 3: "1984 is omitted because the host, the United States, did not compete in 1980, so there is nothing to compare. The 1956 equestrian events, held in Stockholm, are excluded."

The standard source line follows from `finish`. There is no legend.
