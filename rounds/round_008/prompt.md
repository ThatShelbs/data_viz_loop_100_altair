Build a funnel plot in Altair with the Slipstream theme (`slipstream.enable`, `finish`, `save`), showing which nations' share of gold among their Olympic medals differs from chance.

**Data.** Read `data/medal_table.parquet`. Keep year 1952 or later, both seasons, and drop noc `MIX`. Sum `gold` and `total` per `noc`, without merging any codes. The pooled share p is all golds divided by all medals over every remaining nation (about 0.324), computed before the next filter. Keep nations with total of at least 10 (88 nations). share = 100 * gold / total. z = (gold - p * total) / sqrt(total * p * (1 - p)). A nation is "above" if z > 1.96 (5), "below" if z < -1.96 (19), otherwise "within" (64). Names come from `data/reference/noc.csv`.

**Two separate side checks for the footnotes.** Each repeats the test with its own pooled share and the same 10-medal minimum.
1. Shorter window, every sport: the same `medal_table` rows, stopping at 2016. The United States, the Soviet Union, China and East Germany are above; Norway is inside (123 golds of 335, z 1.66).
2. Combat sports, within 1952-2016: from `data/olympics.parquet`, years 1952-2016, medal rows only, one row per distinct games, event, noc and medal. Run the test on all of these rows, then again without Boxing, Judo, Wrestling and Taekwondo. The same four nations are above both times, and South Korea is added in the second run. Norway is inside in both, so its change is not due to combat sports.

**Canvas and axes.** Plot 1180 wide by 620 high. X is total medals on a square-root scale, domain 0 to 2500, ticks at 0, 10, 50, 100, 200, 500, 1,000, 1,500, 2,000 and 2,500 with thousands separators, no vertical grid, title at the left end: "Medals won, 1952-2026 (square-root scale, so small nations are not squeezed together)". Y is the gold share in percent, linear, domain 0 to 62, ticks every 10 to 60 with a % sign, horizontal `mist` grid, no title.

**Marks, back to front.**
1. Funnel: an area from 100 * (p - h) to 100 * (p + h), where h = 1.96 * sqrt(p * (1 - p) / n), for n from 10 to 2500 at 200 points evenly spaced in the square root of n. Fill `mist` at 60% opacity.
2. Its two edges as `slate` dashed lines (width 1.2, dash 5 and 4), and a solid `slate` horizontal line (width 1.5) at 100 * p, from n = 10 to 2500.
3. One filled circle per nation with a thin white outline: within = `slate`, size 60, 55% opacity; below = `pine`, size 95; above = `blue`, size 230.

**Nation labels** (name and rounded share).
- Bold 15 px `blue`: "United States 39%", "Soviet Union 39%" and "China 40%" centred above their dots; "Norway 38%" to the left of its dot; "East Germany 37%" to the right and slightly up, clear of the funnel edge.
- 13 px `pine`: "Canada 27%" and "Poland 25%" centred below their dots; "France 29%" below right; "Mexico 16%" to the right; "Azerbaijan 16%" below right; "Mongolia 6%" to the right. Just above the three dots on the zero line, starting at x = 12.5 and y = 1.9: "Kyrgyzstan, Malaysia and Moldova: no gold".
- 12 px `slate`, names only, above their dots: "Germany" and "Japan".
- 12 px `slate`, just above the centre line starting at x = 1330: "All nations together: 32% of medals are gold".

**Annotations.** Each is a bold 16 px heading with 14 px `slate` lines (19 px line height) directly below, left-aligned.
- Heading at x = 180, y = 48.4, `ink`: "Inside the funnel, luck is enough". Text: "64 of 88 nations fall in the shaded area. Their gold / share is no further from average than luck alone allows." A thin vertical `ink` leader line (width 1.2) at x = 180 runs from y = 43.6, just under the text, down to y = 36.6, ending inside the shaded funnel.
- Heading at x = 1240, y = 48.4, `blue`: "Above it: five sporting powers". Text: "The United States has 142 more golds than / an average nation with as many medals." The 142 is gold minus p * total.
- Heading at x = 620, y = 18.3, `pine`: "Below it: strong on silver and bronze". Text: "19 nations, 499-medal Canada among them. Some, such as / Mongolia and Azerbaijan, win much of their total in / combat sports, which usually award two bronzes."

A slash marks a line break.

**Title:** "Only 5 of 88 nations turn Olympic medals into gold more often than chance predicts"

**Subtitle, two lines:**
"Share of each nation's medals that were gold, Summer and Winter Games 1952-2026. One dot is one nation with at least 10 medals."
"The shaded funnel is where 95 in 100 nations would land if every medal had the same chance of being gold. It narrows as medals add up."

**Footer notes, four lines above the standard source line:**
"With 88 nations, about 2 would land above the funnel by luck alone. The United States, the Soviet Union and China also pass a stricter test that allows for this."
"Norway is above only when the Games since 2018 are counted. In 1952-2016, with every sport included, it is inside the funnel and the other four are above."
"A separate check for 1952-2016 leaves out combat sports: the same four stay above and South Korea joins them."
"One medal per event, IOC convention. Nations are kept as they competed, so East, West and unified Germany, and the Soviet Union and Russia, are separate. Mixed-nation teams are left out."
