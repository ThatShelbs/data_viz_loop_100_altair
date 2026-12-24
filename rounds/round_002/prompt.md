Recreate a single-panel line chart with confidence bands using `data/olympics.parquet`, Altair and `src/slipstream.py`.

**Data.** Drop exact duplicate rows. Keep Summer, years 2000 to 2016 for every sport (2000 was taekwondo's first Games as a medal sport; too few heights are recorded after 2016), sports Taekwondo, Weightlifting, Boxing, Judo and Wrestling. Remove events whose name contains "Heavyweight" or "Open Class", except names containing "Light-Heavy", "Middle-Heavy" or "Half-Heavy", which stay. Drop rows with no height. A competition is one games plus event. Within each competition, rank height ascending with average ranks for ties, compute position = (rank - 0.5) / number of entrants, and third = floor(3 x position), capped at 2 (0 shortest, 1 middle, 2 tallest). A win is any medal. For each sport, share = medals in that third / all medals in the sport. For 95% intervals, take the matrix of medals per competition (rows ordered by games, then event) and third, resample competitions with replacement 5,000 times using numpy default_rng seed 2, one generator shared by the sports in alphabetical order, recompute the shares each time, and take the 2.5 and 97.5 percentiles. Height gap = height minus the competition mean, averaged by third over all five sports. For the last note line only, repeat the weightlifting shares on 1960 to 1996.

**Canvas.** Plot area 1080 by 560 px, slipstream theme, `finish` and `save`.

**Axes.** x is the third as a number, domain -0.42 to 2.72, no title or grid, 15 px `ink` two-line labels (line height 20) at 0, 1, 2: "Shortest third / 5 cm below class average", "Middle third / at class average", "Tallest third / 5 cm above class average". y is share, domain 0 to 0.65, ticks 0%, 20%, 40%, 60% at 13 px, title "Share of the sport's medals".

**Marks, back to front.**
1. A dashed (5, 4) `slate` horizontal rule at one third, from x -0.42 to 2.03, with "Even share: 33%" 13 px `slate`, left-aligned at x -0.42, 10 px above it.
2. Interval bands (area, opacity 0.12) for Taekwondo in `blue` and Weightlifting in `ink`.
3. Boxing, Judo and Wrestling as 2 px `slate` lines at 0.4 opacity, no points.
4. Taekwondo (`blue`) and Weightlifting (`ink`) as 5 px straight lines with filled points of size 170.
5. Bold 17 px percentage labels in the line's colour. At the shortest third they sit left of the point (right-aligned, 14 px gap): 26% taekwondo, level with its point, and 32% weightlifting, 9 px lower than its point so that it clears the dashed rule. At the middle third taekwondo's 24% is 22 px below the point and weightlifting's 39% is 20 px above.
6. Left-aligned text at x = 2.07, at these y values: 0.505 "Taekwondo: 50%" (20 px bold `blue`); 0.468 "as many as the other two" and 0.442 "thirds put together"; 0.282 "Weightlifting: 29%" (20 px bold `ink`); 0.247 "within the margin of error" and 0.221 "of an even share"; 0.172 "Grey lines: boxing 31%," and 0.146 "wrestling 29%, judo 28%". Unmarked ones are 14 px `slate`.

No legend.

**Title (two lines).** "In the same weight class, the tallest third won 50% of taekwondo" / "medals but 29% of weightlifting medals"

**Subtitle (two lines).** "Share of medals won by the shortest, middle and tallest third of entrants in each weight class," / "Summer Games 2000-2016. Shaded bands are 95% intervals."

**Note (four lines, above the standard footer).** "Data starts in 2000, taekwondo's first Games as a medal sport, and stops at 2016 because too few heights are recorded after that." / "Entries with a recorded height: taekwondo 450, weightlifting 915, boxing 1,220, judo 1,645, wrestling 1,223; at least 95% coverage in every sport." / "Heavyweight, super-heavyweight and open classes are left out because many have no upper weight limit. Intervals resample whole competitions." / "Weightlifting's gap between shortest (32%) and tallest (29%) is also within the margin of error. In 1960-1996 it was wider: 43% and 23%."
