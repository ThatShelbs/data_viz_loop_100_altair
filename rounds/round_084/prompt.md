# Recreation prompt

Draw a pictorial lane diagram in Altair with the Slipstream helpers: a swimming pool seen from above on the left, with one lane per Olympic pool race in which a medal was shared, and a running track on the right at the same lane height, with one lane per such track race.

## Data

Use the main athletes table. Keep Summer Games 1972 to 2024, drop exact duplicate rows, and keep rows with a medal.

- Pool races: sport Swimming, event name containing "metres", excluding names containing Relay, Team, "4 x", "4 ×", Open Water or Marathon. This gives 356 races (a race is one year plus one event).
- Track races: sport Athletics, same rules, also excluding Walk. This gives 261 races.
- A tie is a race in which one medal was won by two or more athletes and a gold was awarded. This leaves out the women's 100 metres of 2000 (two silvers, no gold). Result: 13 pool ties and 2 track ties.
- For each tie record the year, sex, distance and stroke, the shared medal, how many shared it, and the medal (silver or bronze) that nobody received.
- Rates: races divided by ties, rounded, so 1 in 27 and 1 in 130.
- Shorter races: pool events of 50, 100 and 200 metres (268 races, medleys included) and track events of 100, 110, 200, 400 and 800 metres, hurdles included (165 races).
- Earlier Games, for the note only: the same rules applied to 1896 to 1968 (1906 included) give no tie in 144 pool races and 2 ties in 186 track races, both for bronze: the men's 100 metres of 1896 and the men's 400 metres of 1956.
- Ten of the 13 pool ties were at the Games of 2000 to 2016.

## Canvas

One layered view 1,500 wide and 696 tall, both axes hidden, x from 0 to 1,500, y from 0 at the top to 696 at the bottom, in pixel units. All text is left-aligned and vertically centred on the stated position. Lanes are 48 tall and start at y = 66.

## Pool (x 0 to 800)

- Water: one rectangle from x 0 to 800, y 66 to 690, sky at 16% opacity.
- Lane ropes: a horizontal dashed line (7 on, 6 off, 3 thick, round caps, blue at 45% opacity) at the top and bottom of every lane, 14 in all.
- Finish wall: a vertical ink line, 5 thick, round caps, at x = 800, from 5 above the water to 5 below it.
- In each lane, centred vertically: the year at x = 14 (ink, bold, 14 px), the race at x = 62 (ink, bold, 13 px), the names at x = 276 (slate, 13 px).
- To the right of the wall at x = 812: the shared medal in ink bold 13 px, 8 above centre if a second line follows, else centred; the second line, in slate 12 px, 9 below centre, says which medal was not awarded.

Lanes from top to bottom, as year, race, names, result:

1. 1984, Women's 100 m freestyle, "Nancy Hogshead USA, Carrie Steinseifer USA", 2 golds, no silver
2. 1988, Women's 50 m freestyle, "Katrin Meissner GDR, Jill Sterkel USA", 2 bronzes
3. 2000, Men's 50 m freestyle, "Anthony Ervin USA, Gary Hall Jr. USA", 2 golds, no silver
4. 2000, Women's 100 m freestyle, "Jenny Thompson USA, Dara Torres USA", 2 bronzes
5. 2004, Women's 200 m backstroke, "Antje Buschschulte GER, Reiko Nakamura JPN", 2 bronzes
6. 2008, Men's 100 m backstroke, "Hayden Stoeckel AUS, Arkady Vyatchanin RUS", 2 bronzes
7. 2008, Men's 100 m freestyle, "César Cielo BRA, Jason Lezak USA", 2 bronzes
8. 2012, Men's 100 m butterfly, "Yevgeny Korotyshkin RUS, Chad le Clos RSA", 2 silvers, no bronze
9. 2012, Men's 200 m freestyle, "Park Tae-hwan KOR, Sun Yang CHN", 2 silvers, no bronze
10. 2016, Men's 100 m butterfly, "László Cseh HUN, Chad le Clos RSA, Michael Phelps USA", 3 silvers, no bronze
11. 2016, Women's 100 m backstroke, "Fu Yuanhui CHN, Kylie Masse CAN", 2 bronzes
12. 2016, Women's 100 m freestyle, "Simone Manuel USA, Penny Oleksiak CAN", 2 golds, no silver
13. 2024, Men's 100 m breaststroke, "Nic Fink USA, Adam Peaty GBR", 2 silvers, no bronze

## Swimmers

One figure per athlete who shared the medal, stacked in the lane around its centre: 20 apart for two, 15 apart for three. Each faces right with the hands on the wall. Colour is the shared medal: gold = ink, silver = blue, bronze = sky.

- Body: a tapered trail along the swimmer's centre line, at 74, 56, 40, 30 and 24 px left of the wall, with widths 1.5, 4, 6, 8.5 and 6.
- Arms: two 3 px round-capped lines, mirrored above and below the centre line, through the points 29, 14 and 2 px left of the wall at offsets 3, 4 and 2.
- Head: a circle of area 75 with a 1.5 px white outline, 20 px left of the wall.

## Track (x 990 to 1,364)

Same construction, two lanes: a slate rectangle at 16% opacity from y 66 to 162, solid white lane lines 3 thick, and an ink finish line at x = 1,364. The year sits at x = 1,004 (bold, 14 px), the race at x = 1,052 (bold, 13 px) 9 above centre, the names beneath it in slate 11.5 px 9 below centre, and the results at x = 1,376.

1. 1984, Women's 100 m hurdles, "Michèle Chardonnet FRA, Kim Turner USA", 2 bronzes
2. 2008, Women's 100 m, "Sherone Simpson JAM, Kerron Stewart JAM", 2 silvers, no bronze

Runners, two per lane, 20 apart: a trail at 44, 28, 12 and 8 px left of the line with widths 1.5, 4, 7 and 7; shoulders as a vertical 3 px round-capped line 14 tall, 10 px left of the line; the same head circle 7 px left of the line. Same medal colours.

## Headings and side text

- At x = 0: "In the pool" (y 14, blue, bold, 19 px) and "13 of 356 individual races" (y 40, slate, 14 px).
- At x = 990: "On the running track" (y 14, ink, bold, 19 px) and "2 of 261 individual races" (y 40, slate, 14 px).
- At x = 990, y 236: "How often a medal was shared" (ink, bold, 16 px). At y 280, 34 px bold: "1 in 27" in blue at x = 990 and "1 in 130" in ink at x = 1,190. Beneath each at y 312, slate 14 px: "pool races" and "track races".
- At x = 990, y 372: "Why the pool?" (ink, bold, 16 px). From y 398, slate 14 px, 21 px apart: "Swimmers are timed to a hundredth of a second," / "and equal times share the medal. On the track, a photo" / "finish can split runners a thousandth of a second apart."
- At x = 990, y 502: "Only in the short races" (ink, bold, 16 px). From y 528, slate 14 px, 21 px apart: "All 13 pool ties came over 50 to 200 metres, and" / "10 of them came in the five Games from 2000 to 2016." / "Counting only shorter races, the pool still leads: 13 of 268" / "at 50 to 200 metres, against 2 of 165 on the track at 100 to 800."

There is no legend; the medals are named beside every lane.

## Title block and footer (standard helper)

- Title: "Medals were shared in 13 Olympic pool races since 1972, but in only 2 on the running track"
- Subtitle: "Every individual race with a tie for a medal, Summer Games 1972-2024. One lane is one race; the athletes shown at the finish shared the medal."
- Note, line 1: "Why 1972: those were the first Games with official times to a hundredth of a second in both sports. Before that (1896-1968) the pool had no shared medal in 144 such races,"
- Note, line 2: "while the track had 2 in 186: the men's 100 metres of 1896 and men's 400 metres of 1956."
- Note, line 3: "Pool: individual races of 50 to 1,500 metres. Track: individual running and hurdles races of 100 to 10,000 metres. Relays, open water, marathons and walks are left out."
- Note, line 4: "Not counted as a tie: the women's 100 metres of 2000, where the data lists two silvers and no gold. The timing rules are the sports' own and are not in the data."
- Note, line 5: "Letters after each name are the national Olympic committee."
- The helper adds the standard data source line beneath.
