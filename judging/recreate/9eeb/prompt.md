# Recreation prompt

Draw two pyramids of tilted diamond cells in Altair with the Slipstream helpers, like the triangular mileage chart in a road atlas turned on its corner. Race distances sit along the bottom, and each cell stands for a pair of distances. The left pyramid is running, the right one freestyle swimming.

## Data

Use the main athletes table, Summer Games 1988 to 2016. For each distance collect the set of distinct athlete ids, men and women together, from the individual events with exactly these names ("Athletics Men's 400 metres" and so on).

- Running (sport Athletics): 100, 200, 400, 800, 1,500, 5,000 and 10,000 metres, and Marathon. The women's 3,000 metres, held only in 1988 and 1992, is left out. Eight distances with 973, 743, 684, 622, 530, 490, 479 and 1,242 athletes.
- Swimming (sport Swimming): 50, 100, 200 and 400 metres Freestyle, plus 800 and 1,500 metres Freestyle joined as one distance. Five distances with 870, 708, 586, 469 and 384 athletes.

For every pair of distances within a sport: both = athletes in both sets; share = both divided by the smaller of the two set sizes, times 100. Neighbours in running from left to right give 39, 10, 3, 16, 9, 28 and 23%; in swimming 52, 33, 42 and 62%. The 400 m and 800 m sets share 17 athletes out of 1,289 in either (2.7% of 622). Of the 4,963 athletes at any of these eight running distances, 17 raced both a distance up to 400 m and one from 800 m up; they are the same 17, and none has a medal at 400 or 800 metres. Over the ten Summer Games of 1948 to 1984, 64 of the 1,196 athletes at 400 m or 800 m raced both, 10.8% of the smaller of those two fields.

## Layout

One layered view, 1,380 px wide and 562 px high, no visible axes, x from 0 to 1,380 and y from -62 to 500 in units of one pixel. The half-diagonal of a cell is 50. Number the distances from 0. Distance i sits at x = start + 50 + 100 i on y = 0, where start is 0 for running and 880 for swimming. The cell for distances i and j (j larger) is centred at x = start + 50 (1 + i + j), y = 50 (j - i). Cells therefore touch corner to corner and edge to edge, neighbours form the bottom row, and the running pyramid has seven rows, the swimming one four.

## Marks, back to front

1. Cells: diamond points of size 10,000, fill cloud, outline mist.
2. Inner diamonds, only where both is above zero: same centre, sky, full opacity, size 10,000 times share / 100, so the filled area is the share of the cell.
3. Outline around the running cells that pair 100, 200 or 400 m with 800 m or longer: a closed blue line, width 3, through (300, 0), (150, 150), (400, 400), (550, 250) and back to (300, 0).
4. Cell labels, ink, 14 px, centred: "0" where nobody is shared, "<1%" below one percent, otherwise the whole-number share with a percent sign. Where the share is above zero but below 14%, the label sits 24 px below the cell centre, under the small diamond. The 400 m and 800 m cell is the exception: its "3%" is bold blue at 20 px and sits 23 px above the cell centre, over the small diamond, clear of the blue outline.
5. Under each distance: its name in bold ink 14 px, 20 px below y = 0, and its number of athletes in slate 12 px, 40 px below. Names: "100 m", "200 m", "400 m", "800 m", "1,500 m", "5,000 m", "10,000 m", "Marathon"; "50 m", "100 m", "200 m", "400 m", "800/1,500 m".

## Text inside the view

All left-aligned, with the top of the text at the given point. Headings are 18 px bold ink; body text is 13 px slate with 19 px line spacing.

- (0, 490) heading: "On the track". (0, 462): "Each diamond pairs the two distances" / "at the foot of its diagonals".
- (520, 440), 15 px bold blue: "The wall between 400 m and 800 m". (520, 416): "Only 17 of 4,963 runners at these eight distances raced" / "on both sides of it. None won a medal at 400 m or 800 m." / "The wall was lower in 1948-1984: 64 of 1,196 runners at" / "400 m or 800 m raced both, or 10.8% of the smaller field" / "against 2.7% in 1988-2016 (ten Games against eight)."
- (930, 490) heading: "In the pool (freestyle)". (930, 462): "No wall: neighbouring distances share 33% to 62%" / "of the smaller field".

## Title, subtitle and notes (through the finish helper)

- Title: "Of 1,289 Olympic 400 m and 800 m runners in 1988-2016, only 17 raced both"
- Subtitle, line 1: "How many athletes at one distance also raced the other, at any Summer Games 1988-2016. Men and women, individual events."
- Subtitle, line 2: "The more of a diamond is filled, the more athletes the two distances share (a full diamond would be 100%)."
- Note, line 1: "Shares are of whichever distance had fewer athletes; the number under each distance is how many athletes raced it."
- Note, line 2: "Left out: relays, hurdles, steeplechase, walks and the women's 3,000 m, a flat race held only in 1988 and 1992."
- Note, line 3: "The longest pool race was 800 m for women and 1,500 m for men. The women's 5,000 m began in 1996."
- Note, line 4: "The window opens in 1988, when the 50 m freestyle joined the programme, and closes in 2016 because event names and some athlete ids change after that."
- The standard source footer follows.
