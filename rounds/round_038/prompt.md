Build one Altair chart, a pair of bullseyes (concentric distance rings), using `src/slipstream.py` for theme, colours, title, footer and saving.

**Data.** Use `olympics`, `medal_table`, `editions` and `reference/noc.csv`. Keep Summer Games from 1960 to 2016. For every nation code and year compute two shares in percent: distinct athlete ids divided by the sum of those counts over all nations that year, and `medal_table` total divided by all medals that year (zero if the nation has no row). The target Games are 1964, 1968, 1972, 1992, 1996, 2000, 2004, 2008 and 2012. For each target year Y keep only nations with athletes at Y-4, Y and Y+4. The baseline of a share is the mean of its values at Y-4 and Y+4.

**Rings.** Great-circle distance (Earth radius 6,371 km) from the host city's lat/lon in `editions` to the nation's lat/lon in `noc.csv`. The host nation is its own group, ring 0. Other nations fall in five bands: up to 1,500 km, 1,500-3,000, 3,000-6,000, 6,000-9,000, and over 9,000. Drop non-host nations that hosted at Y-4 or Y+4. For each group and measure, sum the share at Y over all nations and Games, divide by the summed baseline, subtract 1 and express as a percentage. The 95% range resamples nations (each with its summed share and baseline) with replacement 4,000 times, seed 38, and takes the 2.5th and 97.5th percentiles.

Expected changes from host outward: medals +25, +3, −3, +1, −3, +2; team size +58, +7, +4, +7, −1, −6.

Also count the entries (one nation at one Games) in the ring up to 1,500 km for each Games: 1964 1, 1968 0, 1972 22, 1992 17, 1996 1, 2000 0, 2004 26, 2008 3, 2012 24. That is 94 in all, 89 of them from the four European Games, and the note states this limit.

**Canvas.** 1,240 by 640 pixels, no axes, coordinates in pixels with y running down. Medals bullseye centred at x 290, y 350; team-size bullseye at x 950, y 350. Boundary radii 62, 104, 146, 188, 230, 272: the centre disc is the host, then five rings of equal width from nearest to farthest.

**Marks.** Full-circle arc marks. Each ring has a `cloud` base with a thin 0.8 px `slate` outline, covered by a fill that is `blue` for a rise and `slate` for a fall, with opacity equal to the absolute change divided by 60, capped at 1. The medals host disc alone has a 3 px `ink` outline, because it is the key mark.

**Labels in the bullseyes.** In each ring, straight above the centre and halfway across the ring, print the rounded change with its sign (a true minus sign) and a percent sign, bold 18 px `ink`. In each centre disc print the change at bold 28 px, 9 px above centre, and "Host" at bold 14 px, 18 px below centre; `ink` on the medals disc, `white` on the team disc.

**Distance labels.** In the middle column at x 620, level with each ring's value, 14 px `ink`: "Under 1,500 km" (bold), "1,500-3,000 km", "3,000-6,000 km", "6,000-9,000 km", "Over 9,000 km", from nearest (lowest) to farthest (highest). Dashed 0.8 px `slate` rules join each label to the values, from x 318 to 558 and from x 682 to 922. Above the column at y 65, 12 px `slate`: "Distance from host city".

**Headings.** Centred over each bullseye at y 20, bold 20 px `ink`: "Medals won" and "Team size". Beneath at y 46, bold 15 px `blue`: "No clear boost beyond the host" and "Up out to 6,000 km, down beyond 9,000 km".

**Title, two lines.** "Olympic hosts win 25% more medals than usual," / "but the nations next door get no clear boost"

**Subtitle, two lines.** "Change in each group's share of all medals and of all athletes, compared with its average at the Games four years before and after." / "Nine Summer Games, 1964-2012. Each ring pools the nations at that distance from the host city. Blue is a rise, grey a fall; stronger colour, bigger change."

**Note, four lines, above the standard source line.** "Under 1,500 km, the 95% range is −5% to +10% for medals, so chance could explain it, and +2% to +14% for team size." / "That ring is mostly a European test: 89 of its 94 entries (one nation at one Games) come from Munich 1972, Barcelona 1992, Athens 2004 and London 2012; 1968 and 2000 have none." / "Rings are evenly spaced, not to scale. Distance runs from the host city to a central point in each country. Medals count once per event." / "Only nations present under one code at all three Games; those hosting the Games before or after are left out. 1976-1988 are not measured because of the 1980 and 1984 boycotts."
