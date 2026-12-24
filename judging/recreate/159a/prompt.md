Rebuild this chart in Altair with the olympics table, data/reference/noc.csv and src/slipstream.py.

**Rows.** Keep years 1948 to 2016, drop Art Competitions and exact duplicate rows. Surname of each athlete: remove anything in brackets or double quotes, turn commas into spaces, drop the words Jr, Sr, II, III, IV, take the last remaining word in lower case and strip hyphens at its ends.

**Pairs.** Keep an event at a Games if more than one distinct athlete won gold. Group by games, year, sport, event, noc and team and count distinct athletes. Keep events whose median entry size at that Games is 2, and in them only entries of exactly 2 athletes (7,018). Drop entries of nations whose continent in noc.csv is Asia (810), leaving 6,208. An entry is shared if both surnames are equal (364). It has a medal if either row has one.

**Chance.** For each national team at each Games, over its distinct athletes in all sports: sum of c x (c - 1) over surnames, divided by N x (N - 1), where c is the number with a surname and N the team size. Average this over the 6,208 entries; its inverse is 421.

**Rates.** 1 in N, where N = entries / shared entries, for all sports together and by sport, rounded to a whole number. Draw sports with at least 7 shared entries, smallest N first: Artistic swimming (Synchronized Swimming in the data) 8, Luge 9, Sailing 9, Figure skating 10, Tennis 20, Canoeing 22, Rowing 23, Table tennis 23, Beach volleyball (Volleyball) 37, Bobsleigh 74.

**Form.** Pictogram queues. Every mark is one small glyph of two people side by side (each a round head above a round-shouldered block body), drawn as a custom SVG path for a filled point mark, about 12 px wide and 14 px tall. Plot area 1,370 px wide and about 590 px tall, both positions in pixels with y downward, no axes, no gridlines. Glyphs start at x = 178 and sit 14.6 px apart. Each row has N glyphs: all but the last in slate at 32% opacity, the last slightly larger in solid blue. Straight after it comes bold blue text "1 in N".

- Row "All sports" (bold, 16 px) at y = 20 with 17 glyphs, then "1 in 17" at 20 px and, in slate 14 px, "364 of 6,208 pairs".
- Ten sport rows from y = 78, 35 px apart, sport name at x = 0 in ink 15 px, "1 in N" at 16 px.
- A mist horizontal line across the full width below them.
- "By chance" (bold, 16 px) with "Two random members" and "of the same team" beneath in slate 13 px. Beside it 421 glyphs wrapped at 75 per line, lines 21 px apart, the last glyph in ink, followed by bold ink "1 in 421" at 20 px.

**Named pairs**, slate 13 px, after the rate in the same row: the same-surname pair with most medals won together in that sport if it has at least two; on ties, the pair whose last medal is the most recent. Give every nation the medals were won for, in order of first medal, joined by "and".

- Artistic swimming: "Karen and Sarah Josephson, United States: 2 medals"
- Luge: "Andreas and Wolfgang Linger, Austria: 3 medals"
- Sailing: "Tõnu and Toomas Tõniste, Soviet Union and Estonia: 2 medals"
- Figure skating: "László and Marianna Nagy, Hungary: 2 medals"
- Tennis: "Serena and Venus Williams, United States: 3 medals"
- Canoeing: "Pavol and Peter Hochschorner, Slovakia: 4 medals"
- Rowing: "Caroline and Georgina Evers-Swindell, New Zealand: 2 medals"

**Annotations** in the empty right side at x = 985, bold ink 16 px headings over slate 14 px lines 19 px apart.

- At y = 84: "How to read a row", then "Each figure is a pair of Olympic partners." / "Walk along the row: on average, the blue pair" / "is the first whose partners share a surname." / "A shorter row means it happens more often."
- At y = 212: "Same-surname pairs win no more medals", then "15% of same-surname pairs won a medal." / "The average for all pairs in their events: 17%." The second figure gives each shared entry the medal rate of all kept entries (Asian teams excluded) in its event at that Games, then averages.

**Title:** "1 in 17 Olympic pairs share a surname, 25 times more often than chance"

**Subtitle, two lines:** "Two-person teams in every Summer and Winter event for pairs, 1948-2016, such as doubles tennis, two-man bobsleigh and double sculls. Asian teams are left out." / "Named: the same-surname pair with the most Olympic medals won together in that sport (at least two; the most recent if tied)."

**Note, four lines above the standard footer of slipstream.finish:** "A shared surname suggests siblings, spouses or cousins but does not prove it. Relatives with different surnames are missed, including Russian couples whose names end differently." / "A pair counts once per event at each Games; the 364 entries are 261 different pairs. Chance: two random members of the same national team at the same Games, averaged over all pairs." / "Asian teams are left out of every figure because name order varies (19 of 810 pairs match). Counted in All sports but too few to show: badminton (4 of 224), cycling (2 of 147), cross country skiing (1 of 109), diving (1 of 133)." / "Stops at 2016 because many later pairs have no team recorded. The data drops accented letters; they are restored in the names shown."

Save with slipstream.save.
