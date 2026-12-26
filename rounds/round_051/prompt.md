Build one Altair chart from `data/olympics.parquet` with the Slipstream theme (`src/slipstream.py`): split violins of body weight by race distance, in three side-by-side panels.

**Data.** Keep years 1996 to 2016. Drop duplicates on id, games and event. Use these exact event names for both sexes (Men's and Women's), where they exist:

- Panel "On foot": "Athletics Men's 100 metres" and likewise 200, 400, 800, 1,500, 5,000 and 10,000 metres (names use a thousands comma). No hurdles, steeplechase, walks, relays or marathon.
- Panel "On ice": "Speed Skating Men's 500 metres" and likewise 1,000, 1,500, 3,000, 5,000 and 10,000 metres. Men have no 3,000 and women no 10,000.
- Panel "In water": "Swimming Men's 50 metres Freestyle" and likewise 100, 200, 400, 800 and 1,500 metres Freestyle, plus "Swimming Men's 10 kilometres Open Water" as 10,000. Men have no 800 and women no 1,500.

That is 9,080 entries, 8,721 with a weight. For each panel, sex and distance, compute the mean weight over all entries with a weight.

**Shapes.** For each panel, sex and distance, fit a Gaussian kernel density to the weights with a bandwidth of 2.2 kg. Evaluate it at 90 evenly spaced weights from the 1st to the 99th percentile. Distances sit at equally spaced slots 0, 1, 2 and so on, shortest first. Draw a filled horizontal area from the slot centre outward by 6.4 times the density (in slot widths): men to the left in `blue`, women to the right in `pine`, both at 0.55 opacity with no outline. A distance raced by one sex gets only that half.

**Averages.** On each slot centre put an `ink` dot (size 70, white outline 1.2) at the mean weight for each sex. Join the dots of each sex with a 2 px `ink` line, skipping distances that sex did not race.

**Axes.** Shared y: weight, domain 0 to 118, gridlines at 0, 20, 40, 60, 80 and 100 in all panels. Labels "0 kg" to "100 kg" on the left panel only, no axis title. x: domain from -0.62 to the number of slots minus 0.38, no grid, `ink` 12 px labels showing the distance with a thousands comma, title "Race distance (metres)". Each panel is 60 px per slot wide (420, 360, 420) and 600 px tall, with 26 px between panels. Order: On foot, On ice, In water.

**Text in each panel**, left-aligned at x = -0.55:

- y = 113: panel name, 19 px bold `ink`.
- y = 30.5: 20 px bold `blue`. "Men: 16 kg lighter", "Men: 1 kg lighter", "Men: 3 kg lighter".
- y = 25: 13 px `slate`. "74.6 kg at 100 m, 58.7 kg at 10,000 m"; "78.8 kg at 500 m, 77.9 kg at 10,000 m"; "80.3 kg at 50 m, 77.0 kg at 10,000 m".
- y = 14.5: 15 px bold `pine`. "Women: 9 kg lighter", "Women: 1 kg lighter", "Women: 1 kg lighter".
- y = 9.5: 13 px `slate`. "58.3 kg at 100 m, 48.9 kg at 10,000 m"; "63.1 kg at 500 m, 62.0 kg at 5,000 m"; "62.6 kg at 50 m, 61.2 kg at 10,000 m".

The kg differences are the unrounded mean at the shortest distance minus the mean at the longest, then rounded. No legend.

**Title** (two lines, through `slipstream.finish`): "Male Olympic runners are 16 kg lighter at 10,000 m than at 100 m;" / "for speed skaters, going from 500 m to 10,000 m makes 1 kg of difference"

**Subtitle** (two lines): "Body weight of Olympic entrants by race distance, 1996-2016. Each shape is widest at the most common weights: men on the left in blue, women on the right in green." / "Black dots and lines: the average. A half shape means only one sex raced that distance."

**Note** (two lines, above the standard source line): "Flat track races, long-track speed skating and freestyle swimming, plus the 10 km open-water swim (from 2008). 8,721 of 9,080 entries have a recorded weight (96%). Shapes leave out the lightest and heaviest 1%; averages include them." / "The 95% margin on the men's gap is 15 to 17 kg on foot; on ice it runs from 1 kg heavier to 3 kg lighter, so there may be no gap at all. Stops at 2016 because few weights are recorded later."

The margins are the difference of the two means plus or minus 1.96 times the square root of the summed squared standard errors. Save with `slipstream.save`.
