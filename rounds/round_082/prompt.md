Build a pair of side-by-side volcano plots from `data/olympics.parquet`, using `src/slipstream.py` for theme, colours, title block and saving.

**Data.** Drop exact duplicate rows. Keep Summer Games from 1960 to 2016. An athlete "won" if medal is not null. An event is individual if its average number of medal rows per Games is below 5 (computed before dropping missing heights). Then keep rows with a known height.

**National height.** Using all remaining Summer rows, team events included, compute each row's height minus the mean height of the same Games, event and sex. For each athlete, take the mean of this value over all rows of the same NOC and sex, leaving out all the athlete's own rows. Drop rows where no compatriot rows remain. Now keep individual events only.

**Event test.** Run it twice: once on height, once on height minus national height. Subtract the mean of the value within the same Games, event and sex. For each event with at least 20 medallist rows and 20 other rows, gap = mean of medallists minus mean of others; standard error = square root of (sample variance of medallists / their count + sample variance of others / their count); evidence = absolute value of gap / standard error. Evidence above 1.96 is clear: "taller" if the gap is positive, "shorter" if negative. Everything else is "unclear". This gives 186 events: 60 taller, 11 shorter, 115 unclear on height; 40, 17 and 129 after the adjustment.

**Layout.** Two panels, each 590 wide by 540 tall, 70 apart, on white. Left is height; right is adjusted height. Same scales in both.
- x: gap, linear, -6 to 10, ticks every 2, no gridlines. Tick labels "−6 cm", "−4 cm", "−2 cm", "Same height", "+2 cm" up to "+10 cm", every label centred on its tick, the end ones included (label flushing off). Axis title "Medallists shorter  ←   average height gap   →  Medallists taller".
- y: evidence, linear, 0 to 10, ticks every 2 with mist gridlines. Axis title on the left panel only: "Strength of evidence (gap ÷ its standard error)".
- A thin slate vertical rule at gap 0. A dashed ink horizontal rule at 1.96, width 1.2, dash 5 and 4.

**Marks.** One circle per event. Unclear: slate, opacity 0.3, size 62. Clearly shorter: ink, opacity 0.9, size 85. Clearly taller: blue, opacity 0.8, size 85. In the right panel, the 21 events that were clearly taller on the left and no longer are: hollow blue rings, stroke 1.8, size 62. Draw in the order unclear, rings, shorter, taller.

**Event labels** (ink, 13 px, two lines 16 px apart: name, then that panel's gap to one decimal with a true minus sign). Left values, then right values:
- "Men's 50 m freestyle": +9.3 cm, +6.9 cm. Left panel: below the dot, right-aligned to just past it. Right panel: centred above.
- "Men's 100 m freestyle": +6.9 cm, +5.0 cm. Left: centred above. Right: left of the dot, right-aligned.
- "Men's 1,500 m freestyle": +5.5 cm, +4.2 cm. Right of the dot in both.
- "Balance beam" (women's): −2.9 cm, −3.3 cm. Left of the dot in both, right-aligned, just below the gridline at 4 in the right panel.
- "Flyweight lifting" (men's weightlifting): −2.5 cm, −3.9 cm. Left panel: left of the dot, right-aligned. Right panel: below the dot, first line 18 px down, centred 24 px left of it.

**Counts in each panel.** At the top left (x −5.9), a bold 34 px ink number at y 9.55 ("11" left, "17" right) with 14 px ink lines at y 8.85 and 8.5: "events: medallists" and "clearly shorter". Just right of the zero rule (x 0.35), the same arrangement in blue: "60" left, "40" right, with "events: medallists" and "clearly taller". At the right edge (x 9.95, right-aligned, 12 px slate), at y 1.62 "Below the line: no clear gap", and at y 1.2 "115 events" left, "129 events" right.

**Panel titles** (17 px bold, start-aligned with the plot, 13 px slate subtitle).
- Left: "Compared with everyone else in the event"; two-line subtitle "Average gap across all 186 events: +1.05 cm" / "Blue: medallists clearly taller. Black: clearly shorter. Grey: no clear gap".
- Right: "The same athletes, after allowing for nationality"; two-line subtitle "Average gap: +0.47 cm. Rings: 21 events no longer clearly taller" / "1 event becomes clearly taller: women's badminton singles (60 − 21 + 1 = 40)".

**Title**, two lines: "Medallists were clearly taller than their rivals in 60 of 186 Olympic events." / "Allow for nationality, and it is 40"

**Subtitle**, two lines: "Each dot is one individual event at the Summer Games, 1960-2016. Further right: medallists taller than the other entrants." / "Higher up: a gap less likely to be luck. Dots above the dashed line are clear gaps."

**Note**, three lines above the standard source footer: "Nationality: each athlete's height is reduced by how far compatriots of the same sex stood above or below rivals in their own events (Dutch men +3.5 cm, Japanese men −4.4 cm)." / "Heights are compared within the same Games, event and sex. Clear means a gap of more than 1.96 standard errors; luck alone would put about 5 events on each side." / "Events with at least 20 medallists and 20 others of known height. Height is known for 96% of entries in individual events. Stops at 2016 because height is sparse after that."

The Dutch and Japanese figures are the plain mean of height minus field mean over all men's rows of NED and JPN.
