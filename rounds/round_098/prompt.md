Build a parallel coordinates plot from `data/olympics.parquet`, using `src/slipstream.py` for theme, colours, title block (`finish`) and saving. One line per nation crosses five vertical axes, each with its own unit and each starting at zero.

**Data.** Drop exact duplicate rows. Keep Summer Games 2004-2016 (four Games) and exclude Art Competitions. For each NOC code, unmerged, total over the four Games:

- Athletes sent: distinct athlete-and-year pairs.
- Events entered: distinct year-and-event pairs. Events won: those pairs in which any of the nation's rows has a medal.
- Medals won: distinct combinations of year, event and medal colour among medal rows.
- Medals per 100 athletes = 100 x medals / athletes.
- Success rate = 100 x events won / events entered.

For the later-Games text only, use Summer 2020 and 2024, where 23% of rows have a null NOC and none of those has a medal. Fill a null NOC from the same athlete's other rows at the same Games when those rows agree on one code (47% of the nulls); leave the rest null and out of the counts. Then compute the same success rate. For 2020 and 2024 together: Ethiopia 8 of 29 (28%), United States 162 of 490 (33%), Kenya 18 of 50 (36%). For 2004-2024: Ethiopia 37%, Kenya 37%, United States 36%. Without filling, the US has 162 of 419 (39%) in 2020 and 2024 and 38% over 2004-2024, while Ethiopia is unchanged. The lines and the value table show 2004-2016 only.

Keep nations with 20 or more medals in 2004-2016: 44. Check values, in the order athletes, entered, medals, per 100, rate: Ethiopia 123, 52, 29, 23.6, 42%; Kenya 218, 92, 46, 21.1, 38%; United States 2,206, 1,002, 435, 19.7, 38%.

**Layout.** Three stacked strips, each 1,200 wide with a shared pixel x scale of 0 to 1,200 and 10 px between them: headers (40 tall), plot (560 tall), value table (80 tall). The axes stand at x = 250, 440, 630, 820 and 1,010. Vertical position is value divided by the axis maximum, from 0 at the bottom to 1 at the top. Maxima: 2,400; 1,200; 480; 28; 48%.

**Headers.** Bold ink, 14 px, centred over each axis on two lines: "Athletes / sent", "Events / entered", "Medals / won", "Medals per / 100 athletes", "Entered events / that ended in a medal".

**Axes.** Thin slate vertical rules, with 8 px tick dashes at each quarter of the maximum and 11 px slate tick labels (2,400, 1,800, 1,200, 600 and so on; percent signs on the last axis) starting 6 px right of the axis and centred 8 px above the tick. The exception is the 21 on the fourth axis, 10 px below its tick so that it clears Kenya's dot. A small white rectangle behind each tick label hides the pale lines there. A thin slate line along the bottom joins the axes at zero.

**Lines.** 41 context nations in slate, 1.2 px, 28% opacity. On top, 4 px lines with dots (size 110) at every axis: United States in ink, Kenya in sky, Ethiopia in blue, drawn in that order.

**Right-hand labels.** At x = 1,056, level with the line's end on the last axis: "Ethiopia 42%" bold blue 14 px; "Kenya 38%" (nudged up 8 px) and "United States 38%" (nudged down 10 px) bold ink 14 px; and in 12 px slate "China 31%" (up 7 px), "Russia 31%" (down 10 px), "Jamaica 27%", "Great Britain 24%", "Argentina 7%".

**Left-hand notes**, from x = 0, 12 px slate lines about 18 px apart, each under a 13 px bold heading.

- Heading at 97% of the plot height, in ink: "One line, one nation". Lines: "Follow it from left to", "right. Every scale", "starts at zero.", "Grey: the other 41 nations", "with 20 or more medals."
- Heading at 62% of the plot height, in blue: "Where Ethiopia won". Lines: "It won a medal in all", "16 of its 5,000 m and", "10,000 m events, men's", "and women's. In all its", "other events: 6 of 36."
- Heading at 35% of the plot height, in ink: "The lead did not last". Lines: "At the 2020 and 2024", "Games Ethiopia won a", "medal in 8 of 29 events", "(28%), the US in 162", "of 490 (33%)."

**Value table.** Three rows 25 px apart, 14 px. Bold names at x = 0: "Ethiopia" (blue), "Kenya" (ink), "United States" (ink). The five check values are centred under their axes in the row's colour, with the last column bold.

**Title**, two lines: "In 2004-2016 Ethiopia won a medal in 42% of the Olympic events it entered," / "more often than the US (38%)".

**Subtitle**, two lines: "The 44 nations with 20 or more medals, totals for the four Summer Games of 2004-2016." / "The US led on size and total medals. Ethiopia, with 52 entries to its 1,002, led on success rate."

**Note**, four lines above the standard source line: "Events entered: one per nation, event and Games, however many athletes it had there. A team medal counts once. Medals are as recorded in the athlete data, so some later stripped may remain." / "Why the lines stop at 2016: 23% of the 2020 and 2024 rows name no nation, and none of those rows has a medal, so leaving them out inflates success rates." / "The 2020 and 2024 figures fill blanks from the same athlete's other rows at those Games (47% of blanks could be filled). Ethiopia's figures are the same without this." / "Over 2004-2024 Ethiopia and Kenya are level at 37%, the US at 36%. Over 1996-2016: Ethiopia 41%, the US 36%. With only 52 entries, a few results would move Ethiopia's rate." The 1996-2016 rates use the same method over those years; Ethiopia ranks first among nations with 25 or more medals.
