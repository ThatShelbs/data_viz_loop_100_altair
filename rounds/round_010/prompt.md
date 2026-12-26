# Recreation prompt

Build one Altair chart with the Slipstream theme: a Lorenz-style plot of concentration curves, plot area 980 wide by 720 tall. Use `data/olympics.parquet` and `data/medal_table.parquet`.

**Data.** Keep Summer rows with year 2000 to 2016 in both tables. A team is one `noc` in one `year`. Team size = distinct athlete `id` in that team. Left-join the medal table's `total` on year and noc; missing means 0. This gives 1,017 teams, 53,799 athletes and 4,743 medals. Group teams by exact size and, for each size, sum the number of teams, athletes and medals. Sort by size ascending, take cumulative sums and divide each by its overall total. Put a (0, 0, 0) row first. Small teams have 10 athletes or fewer; large teams have more than 200.

**Axes.** Both run 0 to 1 with no rounding, as percentages, ticks at 0, 25, 50, 75 and 100%. x is the cumulative share of teams, titled "Share of teams, counted from the smallest to the largest", no grid. y is titled "Share of all athletes, or of all medals", mist gridlines.

**Marks, back to front.**
1. Area between the athletes curve and the medals curve, blue at 14% opacity.
2. Straight diagonal from (0, 0) to (1, 1), slate, 1.5 px, dashed 5-5.
3. Two vertical ink rules, 1.25 px. One at x = small teams / all teams (0.498), from 0 up to the diagonal. One at x = 1 minus large teams / all teams (0.921), from 0 up to the athletes curve.
4. Athletes curve, slate, 3 px. Medals curve, blue, 5 px. Straight segments.
5. Where each rule meets each curve, a filled dot of size 130 with a 1.5 px white outline, slate on athletes and blue on medals.

**Text.** Positions are (x, y) in axis fractions and mark the top of the text; line height is 1.4 times the font size.
- Left-aligned at x 0.03: "506 teams of ten athletes or fewer" (y 0.95, ink, bold, 20 px); "49.8% of all teams" (0.89, ink, bold, 16); "4.7% of all athletes" (0.85, slate, bold, 16); "0.5% of all medals" (0.81, blue, bold, 16); then two lines at 0.73 in slate 14: "Medals in line with their athletes would" / "have meant about 224. They won 25."
- Right-aligned at x 0.486, ink bold 14: "Teams of ten or fewer" (0.15) and "end here" (0.12).
- Right-aligned at x 0.921: two ink bold 14 px lines at 0.665: "80 teams of more than 200 athletes" / "run from this line to the right edge"; three slate 14 px lines at 0.605: "8% of all teams. Their share is the climb" / "from each dot up to 100%:" / "51% of athletes, 66% of medals".
- Line names: "If every team were equal" right-aligned at (0.655, 0.72), slate 14; "Athletes" right-aligned at (0.70, 0.225), slate, bold, 17; "Medals" left-aligned at (0.80, 0.105), blue, bold, 17.

No legend.

**Title, two lines.** "Half of Summer Olympic teams brought ten athletes or fewer," / "and together they won 25 of 4,743 medals"

**Subtitle, two lines.** "Running share of athletes and medals as teams are added from smallest to largest. Five Summer Games, 2000-2016." / "A team is one delegation at one Games: 1,017 teams, 53,799 athletes."

**Note, two lines, then the standard source line from `slipstream.finish`.** "A team-sport medal counts once, however many athletes share it. Teams of equal size are added together." / "Athletes are counted once per Games. Stops at 2016 because many later entries have no country recorded. Includes independent and refugee teams."
