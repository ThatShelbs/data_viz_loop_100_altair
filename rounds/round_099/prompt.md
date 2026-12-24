Build one Altair chart, about 1,300 px wide and 836 px tall inside the title and footer, using `data/olympics.parquet` and the Slipstream theme and helpers. It shows two Galton boards (bean machines) side by side: balls fall through a triangle of pegs into six bins. All positions are computed; no axes are visible.

**Data**

1. Keep rows with year up to and including 2016. Drop the sport Art Competitions. Keep 1906 and both seasons.
2. Reduce to one row per athlete id and Games, with won = 1 if the athlete has any medal at that Games, otherwise 0. Order each athlete's Games by year, Winter before Summer in the same year.
3. Keep athletes with exactly five Games: 545 people. Number their Games 1 to 5.
4. The medal rate at each Games number is the mean of won: 25.3%, 32.8%, 37.8%, 31.9%, 22.0%.
5. Real board: at each Games n, count athletes by k (Games with a medal before it) and by won. The final bins hold the number of athletes with 0, 1, 2, 3, 4 and 5 medal-winning Games: 203, 105, 100, 68, 37, 32.
6. Luck board: start with 545 at the top. At Games n, a share equal to that Games' medal rate goes right and the rest goes left, whatever happened before. Expected bins are 90.25, 197.39, 169.70, 71.62, 14.83, 1.20. Round to whole athletes that sum to 545 by largest remainder: 90, 197, 170, 72, 15, 1.
7. Main sport of an athlete = the sport entered at the most Games, ties broken alphabetically. Count athletes and those with no medal per sport.
8. Luck by sport: for each athlete take p = the average over their sport's athletes of (medal-winning Games / 5). Sum (1 - p) to the fifth power for the expected number with none (129.5, shown as 130) and p to the fifth power for the expected number with all five (6.9, shown as 7).

**Layout (pixels, y downward from 0 to 836)**

- Luck board centred on x = 290, real board on x = 1010. Horizontal step 92, vertical step 58, first peg at y = 70.
- Node for n Games played and k medals sits at x = centre + (k - n / 2) times 92, y = 70 + 58n. Pegs exist for n = 0 to 4; the paths of the fifth Games end at n = 5, above the bins.
- Bin k is 92 wide, centred on the n = 5 position. Bin floor at y = 700. Bin walls run from y = 368 to 700.

**Marks, back to front**

- Every step of the lattice as a thin mist rule, width 1.5.
- The same steps as rules with round caps, thickness = athletes / 545 times 34 px, no minimum. The left edge (never a medal so far, and none now) is ink. The right edge (a medal every time) is blue. All other steps are slate at 30% opacity.
- Pegs: white circles, size 70, with an ink outline of 1.5.
- Bin walls: slate rules at 50% opacity. Floor: slate rule 1.5 thick, across the six bins.
- Balls: one circle per athlete, size 58, spaced 9.4 px both ways, eight to a row, filled from the bottom left; the first row's centre is 6 px above the floor. A bin with fewer than eight balls is centred. Bin 0 is ink, bin 5 is blue, the others slate at 40% opacity.
- The count above each pile, 16 px above its top: bins 0 and 5 in 28 px bold in their own colour, raised another 4 px; the others 15 px slate.

**Text on the chart**

- Under the floor (y = 718, 13 px): "Never" in bold ink, "1", "2", "3", "4" in slate, "All five" in bold blue. Centred below at y = 740, 12 px slate: "Games with a medal, out of five", on both boards.
- Board headings, centred, bold ink 19 px at y = 14: "If every medal were luck" and "What happened". Under them at y = 38, slate 13 px: "Same medal rates, but past results make no difference" and "The real careers of the same 545 athletes".
- On each board at y = 92, slate 12 px, centred 105 px left and right of the board centre: "No medal" and "Medal".
- Between the boards, centred on x = 650, one pair of lines beside each row of paths: bold ink 13 px "First Games", "Second Games", "Third Games", "Fourth Games", "Fifth Games"; slate 12 px below each: "25% medalled", "33% medalled", "38% medalled", "32% medalled", "22% medalled".
- Bottom left from x = 14: at y = 777, bold ink 15 px, "Sport explains part of the gap, not all of it". At y = 801, slate 14 px, "Five-time Olympians who never won a medal: rowing 1 of 27, fencing 2 of 33, track and field 22 of 59, shooting 40 of 71." At y = 823, slate 14 px, "Give every athlete the average medal rate of their own sport, and luck would still leave only 130 with none and 7 with a medal at all five."

**Title block and footer (through `finish`)**

- Title, two lines: "If medals were luck, 1 of 545 five-time Olympians would have won" / "one at every Games. In fact 32 did, and 203 never won any"
- Subtitle, two lines: "Each ball is an athlete who went to exactly five Olympics, Summer or Winter, 1896-2016. At each Games it falls right for a medal, left for none." / "Thicker paths carry more athletes."
- Note, two lines: "A medal in any event counts, team events included. The luck board gives every athlete the average medal rate of the group at each Games; its counts are expected values, rounded." / "Careers are counted to 2016 because many athletes have a new id in the data after that. Art Competitions are excluded; the 1906 Games are included."
- The standard source line follows from the helper. No legend.
