Recreate a ROC chart: four curves in a square showing how quickly four clues find Olympic medallists, with a list of hit rates to its right.

Data. Use the main olympics table. Remove exact duplicate rows. Keep Summer Games up to 2016, without 1906 and without Art Competitions. Recode nation: URS and EUN to RUS, FRG and GDR to GER, TCH to CZE, YUG and SCG to SRB.

Individual events. For each year and event, count medal rows per medal and nation and take the median of those counts. Keep the event if the median is exactly 1 and its name contains none of: Team, Relay, Doubles, Pairs, Synchronized, Two Person, Fours, Eights. Study all entries in these events at 1996, 2000, 2004, 2008, 2012 and 2016: 49,101 entries, 1,309 events, 4,170 medals.

Clues, each computed only from Games before year Y; higher is ranked first.
- Flag: medals won by the athlete's nation in the same sport at Y-4 and Y-8, in all events, counting each distinct combination of nation, sport, year, event and medal once. Subtract the combinations in which this athlete was the nation's only medallist.
- Own record: 100 times the athlete's number of earlier Summer medal rows (any sport), plus the number of distinct earlier Summer Games.
- Height in cm. Drop entries with no height, for this clue only.
- Age in years.

Placement. For each medallist and clue, within the same year and event, a = share of non-medallists with a strictly higher value and t = share with an equal value. Hit rate = 100 times (1 minus the mean of a + t/2). Results: flag 71%, own record 62%, height 53%, age 51%. Repeating the flag calculation with only athletes who had no earlier Summer Games, on both sides, gives 74%.

Curves. For x from 0 to 1 in steps of 0.01, y = mean over medallists of (x - a)/t limited to 0-1; when t is 0 use 1 if x is at least a, otherwise 0. Add a starting point at 0, 0, so each curve first rises straight up the left edge. Multiply both by 100.

Canvas. One plane 1,180 px wide and 660 px tall. Both scales are linear from 0 and use the same length per unit, so 0-100 forms a 660 px square at the left; x runs on to 178.8 without ticks to hold the list. Ticks at 0, 20, 40, 60, 80, 100 with a percent sign. X title, aligned to the start: "Share of non-medallists passed on the way down the list". Y title: "Share of medallists found". Horizontal mist gridlines from x = 0 to 100 only, no vertical gridlines, no legend.

Marks, back to front.
- Area between the flag curve and the diagonal, blue at 10% opacity.
- Diagonal from 0, 0 to 100, 100: slate, dotted, 1.5 px.
- Curves: age slate 2 px, height slate 2 px, own record ink 3.5 px, flag blue 6 px.
- Dotted blue vertical rule at x = 20 from 0 up to the flag curve (49.4), with a blue dot, size 150, white outline, on the curve.

Labels in the square (x, y in data units; left-aligned unless stated). "The flag" blue bold 16 px, right-aligned at 28, 64. "Own record" ink bold 13 px at 55.5, 78. "Height" slate bold 13 px, right-aligned at 28.5, 38.3. "Age" slate bold 13 px at 48, 44. "Coin toss" slate 13 px at 71, 66. At 22, 9, ink 13 px, two lines: "Pass 20% of the non-medallists" / "and the flag has found 49% of the medallists".

List to the right, left-aligned at x = 111, with names and descriptions at x = 131. Heading at y = 96, ink bold 16 px: "Which of two rivals won a medal?". At y = 91.5, slate 13 px: "How often each clue picks the right one". Each row has a large bold number, a bold 15 px name 2.4 units above the row centre in the same colour, and a slate 13 px description 1.4 units below it.
- y = 78: "71%" blue 46 px; "The flag"; two lines "Medals compatriots won in the sport" / "at the last two Games". At y = 68.6, ink 13 px: "Among first-time Olympians: 74%".
- y = 58: "62%" ink 30 px; "The athlete's own Olympic record"; "Past medals, then past Games".
- y = 41: "53%" slate 30 px; "Height"; "Taller first".
- y = 27: "51%" slate 30 px; "Age"; "Older first".
- y = 15: "50%" slate 30 px, regular weight; "A coin toss"; "The dotted diagonal".

Title, two lines: "The flag is a better clue to an Olympic medallist than the athlete's" / "own record: right 71% of the time, against 62%".

Subtitle, two lines: "Each clue ranks everyone in an event from most to least promising. The faster its curve climbs, the sooner it finds the medallists." / "4,170 medals in 1,309 individual events, Summer Games 1996-2016. Clues use only what was known before each Games."

Note, four lines above the standard footer: "Each medallist is compared with every non-medallist in the same event; when a clue rates the two level, it counts as half right." / "The flag clue leaves out the athlete's own individual medals and counts a team medal once. Past Games are Summer only." / "Soviet and 1992 Unified Team medals count for Russia, East and West German for Germany, Czechoslovak for the Czech Republic, Yugoslav for Serbia." / "Height is known for 97% of entries. Stops at 2016 because many later rows have no country code."

Use the slipstream theme, and its finish and save helpers.
