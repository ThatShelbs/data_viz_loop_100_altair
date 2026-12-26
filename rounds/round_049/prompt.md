Build one Altair chart with the shared Slipstream theme from `data/olympics.parquet`: two side-by-side panels of box plots, with every couple shown as a dot.

**Data.** Keep sport "Figure Skating", years 1964 to 2014, and drop exact duplicate rows. Keep events whose name contains "Pairs" (pairs) or "Ice Dancing" (ice dance). Within each discipline and year, match the man and the woman who share the same `team` value; each match is one couple. Gap = man's height minus woman's height, in cm. Drop couples with either height missing: 212 of 242 pairs couples and 199 of 228 ice dance couples remain. Per discipline and year compute count, minimum, lower quartile, median, upper quartile (linear interpolation) and maximum. Pooled medians: pairs 1964 and 1968 together 14 cm (27 couples), pairs 2010 and 2014 together 25 cm (40), ice dance 1976 and 1980 together 12 cm (16), ice dance 2010 and 2014 together 17 cm (47). For the subtitle, singles events: mean height of men's entries minus mean height of women's entries, 1964 and 1968 together 13 cm (12.8), 2010 and 2014 together 10 cm.

**Layout.** Left panel pairs, 14 Games, 700 px wide; right panel ice dance, 11 Games from 1976, 550 px wide; both 600 px tall, 40 px apart. X is the index of the Games in time order, 0, 1, 2 and so on, equally spaced, domain -0.6 to (number of Games - 0.4), no axis. Y is the gap, linear, domain 0 to 54 in both, gridlines at 0, 10, 20, 30, 40 only, labelled "0 cm" to "40 cm" on the left panel and unlabelled on the right. No axis titles, no legend.

**Marks, back to front.** Pairs in blue, ice dance in slate.
1. Two full-height mist bands at 55% opacity in each panel, behind the first two and the last two Games (from -0.5 to 1.5, and the same width around the last two).
2. Whiskers: 1.5 px vertical rules at the Games' centre, minimum to lower quartile and upper quartile to maximum (full range, no outlier rule).
3. Boxes: lower to upper quartile, 0.34 x-units either side of the centre, a white rectangle under one filled with the panel colour at 20% opacity and a 1 px outline in that colour.
4. Median: horizontal rule as wide as the box, 4.5 px, panel colour.
5. Dots, drawn above the median rule so that couples on the median stay visible: one per couple, circle size 24, white fill, 1.2 px outline in the panel colour, full opacity. Within a Games sort by gap then team, number them k = 0, 1, 2 and so on, and offset x by (fractional part of 0.382 k, minus 0.5) times 0.52.
6. Pairs only: open ink rings, stroke 1.8 px, size 90, around the couple with the largest gap (2014, 41 cm) and the smallest (1964, 0 cm).

**Text in the panels.** Below the baseline, centred on each Games: the year in ink 13 px at y = -1.8, and the number of couples in slate 11 px at y = -3.7 (pairs 10, 17, 16, 9, 5, 12, 11, 16, 16, 20, 20, 20, 20, 20; ice dance 6, 10, 17, 12, 16, 20, 23, 24, 24, 23, 24). At the top of each band, centred: slate 12 px at y = 52, then bold 24 px in the panel colour at y = 49.3. Pairs: "1960s median" over "14 cm", "2010s median" over "25 cm". Ice dance: "1976-80 median" over "12 cm", "2010s median" over "17 cm".

**Annotations (pairs panel, slate 12 px, thin 1 px slate leader lines to the ringed dots).**
- Right-aligned at x = 10.85, first line at y = 45.4: "Widest gap, 41 cm: Simon Shnapir (193 cm)" / "and Marissa Castelli (152 cm), United States". Leader from (10.95, 44.6) to just left of the ring at y = 41.3.
- Left-aligned at x = 1.85, y = 1.9: "No gap: Vivian and Ronald Joseph, United States, both 159 cm". Leader from just right of the ring at y = 0 to (1.75, 1.6).

**Panel titles, left-aligned above each panel, 12 px offset.** 18 px bold in the panel colour with a 13 px slate line under it: "Pairs skating" / "Partners perform overhead lifts and throws"; "Ice dance" / "Olympic event since 1976; no overhead lifts or throws".

**Title.** "The height gap between Olympic pairs skaters grew from 14 cm in the 1960s to 25 cm in the 2010s"

**Subtitle, two lines.** "Man's height minus woman's height, in centimetres, for couples at the Winter Olympics, 1964-2014. One dot is one couple. Box: middle half of couples; thick line: median;" and "thin line: full range. Among singles skaters, the average gap between men and women did not grow: 13 cm in the 1960s, 10 cm in the 2010s."

**Note, three lines above the standard source footer.** "Small number under each year: couples with both heights recorded, 212 of 242 in pairs and 199 of 228 in ice dance.", "Coverage is thinner in the 1960s pairs baseline (27 of 35 couples; 10 of 17 in 1964), and thinnest for pairs in 1980 (5 of 11) and ice dance in 1976 (6 of 18)." and "1960s = 1964 and 1968; 2010s = 2010 and 2014. Medians pool both Games (27 and 40 couples in pairs, 16 and 47 in ice dance). A couple counts once at each Games it entered. Stops at 2014: later entries do not say who skated with whom."

Use the `finish` and `save` helpers for the title block, footer and export.
