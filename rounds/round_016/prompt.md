# Recreation prompt

Build two stacked world maps, Summer above Winter, each 1,140 px wide and 526 px tall with 8 px between them, using Altair and the Slipstream theme and helpers. White background, no axes, no legend.

## Data

1. Read `noc.csv` and drop entries without a latitude. A nation is tropical if the absolute value of its latitude is below 23.44.
2. Medals per nation and season: the sum of `total` in `medal_table` over all editions, 1896-2026. Do not merge historical codes.
3. Appearances: from `olympics`, drop the sports Alpinism and Art Competitions. Replace each row's `noc` with the first non-null `noc` of the same `id` and `games`. Keep one row per `id` and `games`, then count per nation and season.
4. For each season keep nations with a medal or an appearance; missing counts are 0.
5. Medals per 100 = 100 x medals / appearances, over the tropical nations. The Winter yardstick is Winter tropical appearances x the Summer tropical medals per 100 / 100 (about 17).
6. The number of Winter athletes with no nation is the count of Winter id-and-games pairs still without a `noc` after step 3 (932).
7. Border nations are MEX, TPE, BAN, KSA and UAE; sum their medals per season.

## Projection

Equal Earth with scale 212 and the point 0 N, 0 E at x = 550, y = 291 in each map. Place circles and text with the same projection, computed in pixels (y downwards). Draw the Natural Earth 110m countries without Antarctica (id 010), clipped to the map frame.

## Layers in each map, bottom to top

1. Tropics band: a rectangle across the full width from 23.44 N to 23.44 S, `blue` at 9% opacity.
2. Land: `slate` at 17% opacity with 0.5 px `white` borders.
3. Medal winners outside the tropics: filled circles, `slate` at 50% opacity, largest drawn first.
4. Tropical nations with no medal: hollow `blue` rings, area 26 square px, stroke 1.3 px, opacity 90%.
5. Tropical medal winners: filled circles, `blue` at 85% opacity.
6. Text, 12 px `ink` unless stated.

Circle area in square px = pi x 1.12 squared x medals, the same in both maps, so radius = 1.12 x the square root of medals. Circles with 10 or more medals have a 0.8 px `white` outline; smaller ones have none.

## Text in the Summer map

- At x = 0, y = 12, bold 20 px: "Summer Games".
- At x = 14: y = 262, bold 24 px `blue`, "1,122 medals"; then 13 px lines at y = 284 and 301, "won by nations in the tropics," and "6% of all Summer medals".
- Centred inside their circles, weight 600, on two lines 16 px apart: "United States" and "2,806"; "China" and "727".
- "Australia 597" centred 38 px below its point.
- To the right of their circles, weight 600 `blue`: "Cuba 244" (18 px right, 6 px up), "Brazil 170" (16 px right), "Kenya 124" (14 px right).
- "Tropics", weight 600 `blue`, right-aligned at x = 1,134, 11 px below the top edge of the band.

## Text in the Winter map

- At x = 0, y = 12, bold 20 px: "Winter Games".
- At x = 14: y = 262, bold 24 px `blue`, "1 medal"; then 13 px lines at y = 284, 301 and 318, "for 42 tropical nations, in at least", "377 athlete appearances. At their" and "Summer success rate: 17 medals".
- Callout: an `ink` ring (area 200 square px, stroke 1.5 px) around Brazil's tiny dot. A 1 px `ink` line runs from 7 px right and 4 px below the point to 50 px right and 32 px below it. The label starts 54 px right of the point: "Brazil, 2026" in bold 13 px `blue`, 34 px below it, and "Tropics' only Winter medal", 51 px below it.
- "Norway 447" right-aligned 26 px left of and 8 px above its point. "United States 363", "China 92" and "Australia 25" centred 30, 20 and 16 px below their points.
- "Tropics" as in the Summer map.

## Title, subtitle and footer

Title: "The tropics have won 1,122 Summer Olympic medals but only one Winter medal"

Subtitle, two lines:

"Medals won by each nation, 1896-2026. Circle area shows medals, on the same scale in both maps."

"Blue: nations in the tropics. Blue ring: a tropical nation that competed but never won. Grey: medal winners elsewhere."

Footer, five lines followed by the standard source line from `slipstream.finish`:

"A nation is in the tropics if its map label point lies within 23.44 degrees of the equator. One medal per event, IOC convention."

"Mexico, Taiwan, Bangladesh, Saudi Arabia and the UAE sit just outside the line; they have 126 Summer medals and no Winter medals."

"Nations are shown as they competed, on modern borders. Neutral, refugee and mixed teams have no location and are not drawn."

"Athletes are counted once per Games. 932 Winter athletes since 2018 have no nation in the data, so tropical entries may be higher."

"India's 1924 alpinism prize, given to a mixed team, is left out."
