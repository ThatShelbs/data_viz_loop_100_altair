Rebuild this chart in Altair with the Slipstream theme from `src/slipstream.py`.

**Data.** `data/olympics.parquet`. Keep season Summer, drop sport Art Competitions, keep one row per id and year (first row). Then = 1960, 1964, 1968, 1972. Now = 2004, 2008, 2012, 2016. Keep rows with a weight. Treat men (M) and women (F) separately.

**Percentiles.** For every whole percentile p from 5 to 95, find the weight at p in each period from a smoothed distribution: the cumulative curve is the average, over athletes, of a normal cumulative curve centred on the athlete's weight with standard deviation 1.5 kg, evaluated on a grid from 20 to 260 kg in steps of 0.4 and inverted by linear interpolation. Gain = now minus then.
Dashed series: keep only sports present in both periods for that sex; give each 2004-16 athlete the weight (1960-72 athletes in the sport) / (2004-16 athletes in the sport); repeat the calculation with those weights and subtract the unweighted 1960-72 percentiles for the same sports.

**Layout.** Two panels side by side, men left and women right, each 560 wide and 430 high, 50 apart. Under each, 4 px below, a two-row text table 560 by 58 on the same x scale. x = percentile, linear 0 to 100, no gridlines, no axis title, labels at 10, 25, 50, 75, 90 reading 10th, 25th, Middle, 75th, 90th at 13 px. y = gain in kg, linear -4 to 13, mist gridlines at -3, 0, 3, 6, 9, 12, labels on the left panel only: −3 kg, 0, +3 kg, +6 kg, +9 kg, +12 kg. No axis title.

**Marks, back to front, in each panel.** Area from 0 to gain at 16% opacity; slate rule at 0, 1.5 px; dashed ink line (2 px, dash 6-5) for the fixed-mix series; solid gain line, 5 px; dots at p = 10 and 90, size 190, white 2 px outline. Men are blue, women pine.

**Panel titles.** "Men" in blue and "Women" in pine, 18 px bold, left.

**Value labels.** 22 px bold in the panel colour, centred, 6 px up: men "+2.3 kg" at p 10, 1.0 above the line, and "+9.7 kg" at p 81, 0.7 above the 90th-percentile gain; women "+0.1 kg" at p 10, 1.4 above the line, and "+5.6 kg" at p 81, 0.7 above the 90th-percentile gain.

**Notes, 13 px, left aligned at p = 3.** Bold ink heading at y = 11.3, slate body starting just under y = 10.75.
Men: "How to read it" / "Line up all the men by weight, then and now, and compare" / "the men standing in the same place in each line."
Women: "Dashed: if the mix of sports had not changed" / "New sports do not explain it: the heavy end" / "still gains more, among men and women."
In both panels at y = -3.6, slate: "← Lightest" left aligned at p = 2 and "Heaviest →" right aligned at p = 98.

**Table.** 15 px text, one decimal and "kg", centred at p = 10, 25, 50, 75, 90. Row 1 in slate: men 59.3, 66.1, 73.3, 81.2, 89.0; women 50.0, 53.9, 58.9, 64.3, 70.3. Row 2 in the panel colour: men 61.6, 69.3, 77.9, 88.4, 98.7; women 50.2, 55.3, 61.4, 68.6, 75.9. Row labels at the far left only, 13 px: "1960-72" and "2004-16".

**Title (two lines).** "In 44 years, the heavy end of the men's Olympic field" / "gained 10 kg; the light end gained only 2 kg"

**Subtitle (two lines).** "Change in body weight between the Summer Games of 1960-72 and 2004-16, from the lightest athletes (left) to the heaviest (right)." / "Light end (10th): heavier than 10% of the field. Heavy end (90th): heavier than 90% of it."

**Note above the standard footer (three lines).** "Athletes with a recorded weight: 19,346 men and 3,040 women in 1960-72, 24,155 and 18,347 in 2004-16 (at least 97% of competitors). Each counts once per Games." / "The lightest and heaviest 5% are not drawn. Gains use unrounded weights. Weights are lightly smoothed because many are recorded as round numbers." / "Dashed: sports held in both periods, with 2004-16 athletes weighted to the 1960-72 mix. Stops at 2016 because later weights are mostly missing."

Use `slipstream.finish` for title, subtitle and note, and `slipstream.save` to write the files.
