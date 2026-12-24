Build one image with two spiral charts side by side, showing how many Olympic footballers were born in each year, coiled so that one full turn is four birth years.

**Data.** Use `data/olympics.parquet`. Keep sport "Football", season "Summer", years 1992 to 2016. Sort by id and year and keep the first row of each id, so each player counts once. Birth year = year minus age. Keep birth years 1973 to 1992 and count players by sex and birth year. Position in the cycle q = (birth year minus 1973) modulo 4: 0 is age 23 at a Games, 1 is age 22, 2 is age 21, 3 is age 20. Sum the counts by sex and q. Men: 430, 418, 267, 203. Women: 130, 131, 173, 137. The ratio in the men's sub-heading is the q 0 total over the q 3 total for men, one decimal (2.1).

**Canvas.** Main panel 1,420 wide by 800 tall in logical pixels, one unit per pixel, no visible axes; x runs 0 to 1420, y runs -400 to 400 with up positive. Above it a heading strip 1,420 by 48, spacing 14. Slipstream theme, title block and footer from `slipstream.finish`.

**Spiral geometry.** Men's coil is centred at x 350, y 0; women's at x 1070, y 0. Angle theta is measured clockwise from 12 o'clock, x = centre + r sin(theta), y = r cos(theta). The baseline is r = 34 + 52 x theta / (2 pi). Birth year b starts at theta = (b - 1973) x pi / 2 and covers a quarter turn, with 0.012 radians trimmed at each end. Its band is a filled polygon from the baseline out to baseline + 0.46 pixels per player, 40 points along each edge. Both coils use the same scale. Thickness therefore starts at zero on the spiral line.

**Marks, back to front.**
1. Cross-hairs through each centre in mist, 1.5 px: horizontal from 330 left to 330 right, vertical from -380 to 380.
2. The filled bands without stroke. Men blue, women pine. Quarters q 0 and 1 (the right half) at full opacity; q 2 and 3 (the left half) at 0.3 opacity.
3. The spiral baseline as a continuous slate line, 1.5 px, over five full turns.
4. One label per band at the middle angle of the band, 12 px semibold, centred on its point: birth year, colon, player count, for example "1973: 89". On the outermost turn (birth years 1989 to 1992) add the word "players", for example "1989: 79 players". Rotate each label to follow its band: 45 degrees clockwise for q 0 and q 2, 45 degrees anticlockwise for q 1 and q 3. If the band is at least 19 px thick, centre the label in the band (white on the full-strength bands, ink on the pale ones). Otherwise centre it 12 px outside the band's outer edge in ink.

**Corner text for each coil.** Four blocks of three lines, one per quarter, in the corner next to that quarter: q 0 top right, q 1 bottom right, q 2 bottom left, q 3 top left. Right blocks are right-aligned at centre + 345, left blocks left-aligned at centre - 345. First line at y 385 (top) or -340 (bottom), the second 22 px lower, the third 40 px lower than the first. Line one is 20 px bold, "430 players" and so on, blue (men) or pine (women) for the right quarters and slate for the left. Line two is 12 px ink. Line three is 12 px slate.
- Men, line two: q 0 "Age 19, then 23 at the next Games"; q 1 "Age 18, then 22 at the next Games"; q 2 "Age 21, then over the limit at 25"; q 3 "Age 20, then over the limit at 24".
- Women, line two: "Age 23 at one Games", "Age 22 at one Games", "Age 21 at one Games", "Age 20 at one Games" for q 0 to 3.
- Line three, both: q 0 "Born 1973, 1977, 1981, 1985, 1989"; q 1 "Born 1974, 1978, 1982, 1986, 1990"; q 2 "Born 1975, 1979, 1983, 1987, 1991"; q 3 "Born 1976, 1980, 1984, 1988, 1992".

**Heading strip.** 16 px semibold, left-aligned, two lines each, men's at x 5 and women's at x 725. Men, blue: "Men: limited to age 23, plus up to three older players from 1996", then in slate "The best birth years give 2.1 times as many players as the worst". Women, pine: "Women: no such age limit", then in slate "The men's lucky years bring no advantage".

**Title.** "The right birth year doubles a man's chance of playing Olympic football: 430 players against 203"

**Subtitle, two lines.** "Olympic footballers at the 1992-2016 Games, by birth year. Each coil starts at the centre with 1973 and runs clockwise to 1992." and "One full turn is four birth years, the gap between Games. The thicker the band, the more players: each label gives the birth year, then the number of players."

**Note, two lines above the standard footer.** "Each player counts once. Birth year is Games year minus age, so “1974” means roughly August 1973 to July 1974. Women's football began in 1996." and "“Chance” assumes similar numbers of boys were born in each year of the cycle. Stops at 2016: many returning players have a new id in the data after that."
