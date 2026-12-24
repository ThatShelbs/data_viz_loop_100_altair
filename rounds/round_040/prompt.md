Recreate this chart with Altair, using `data/olympics.parquet` and the helpers and colour tokens in `src/slipstream.py`.

**Idea.** Two stacked histograms of recorded body weight in 1 kg bins. The United States is on top, the rest of the world below. Bars at round numbers are highlighted: multiples of 10 pounds in the top panel, multiples of 5 kilos in the bottom one. A smoothed line shows what a spread without favourite numbers would look like.

**Data.** Drop the sport Art Competitions and keep years up to 2016. Keep rows with a weight, sort by year, season (alphabetical) and id with a stable sort, and keep the first row per athlete id. Round weight to the nearest whole kilo, halves up. Split into noc equal to USA (7,284 athletes) and all others (93,395).

**Derived values, for each group.** Percent in each kilo bin = 100 x athletes in the bin / all athletes in the group, including those above 120 kg. Expected percent = the same series over bins 0 to 259 smoothed with scipy's one-dimensional Gaussian filter, standard deviation 3 bins. Ten-pound bins: every multiple of 10 lb from 60 to 400 x 0.45359237, rounded to the nearest kilo, halves up (so 100 lb is 45, 110 is 50, 120 is 54, 130 is 59, 140 is 64, 150 is 68, 160 is 73, 170 is 77). Five-pound bins do the same for 65, 75, ... 395 lb. Five-kilo bins: multiples of 5 from 25 to 180. A group's share is the sum of actual percent over its round bins; its expected share is the sum of the smoothed percent over the same bins. For the note, recompute both shares without Boxing, Wrestling, Weightlifting, Judo and Taekwondo.

**Panels.** Each is 1,210 wide by 290 high, stacked with spacing 34. X runs from 0 to 121, linear, not nice, no gridlines, ticks labelled every 10 as "0 kg" to "120 kg"; the axis title "Recorded weight, one bar per kilogram" is on the bottom panel only. Y runs from 0 to 6, labelled 0% to 5% by 1, mist gridlines, no title.

**Marks, bottom to top.**
1. One vertical bar per kilo from 25 to 120, spanning the kilo plus and minus 0.42, from zero to its percent. Round bins are `blue` at full opacity; the rest are `slate` at 0.3 opacity.
2. The expected percent as an `ink` line, width 1.8, for kilos 25 to 120.
3. Bold 12 px `blue` labels centred over the blue bars, 8 px above the higher of the bar's percent and the expected percent two kilos to the right. Top panel: "100 lb", then 110, 120 and so on to 240. Bottom panel: "45 kg", then 50, 55 and so on to 110.
4. White rectangles that hide the gridlines behind the notes. Pixel corners: (0, 28) to (250, 150) in both panels; (1005, 54) to (1211, 198) in the top; (1005, 74) to (1211, 124) in the bottom.
5. Notes, left-aligned with a top baseline.

**Left notes, at x = 14 px in each panel.** Panel name at y = 4, bold 17 px `ink`: "United States" / "Rest of the world". Big number at y = 34, bold 44 px `blue`: "34%" / "30%". Three lines at y = 90, 13 px `slate`, line height 19:
- Top: "sit on a multiple of 10 pounds." / "A smooth spread would put 22% there." / "7,284 athletes"
- Bottom: "sit on a multiple of 5 kilos." / "A smooth spread would put 20% there." / "93,395 athletes"

**Right notes, at x = 1,015 px, 13 px, line height 19.**
- Top panel: bold `ink` "Grey spikes are pounds too" at y = 60, then in `slate` from y = 80: "70 and 75 kg are 155 and" / "165 lb, round in both units;" / "57, 61, 66 and 79 kg are" / "125, 135, 145 and 175 lb." / "Fives and tens: 67%," / "against 44% if smooth"
- Bottom panel, `ink`, from y = 80: "Black line: a smooth spread," / "with no favourite numbers"

**Title, two lines:** "US Olympians' weights cluster on round pounds, 34% at a multiple of ten;" / "everyone else's cluster on round kilos"

**Subtitle, two lines:** "Share of athletes at each recorded weight, Summer and Winter Games, 1896-2016. All weights are stored in kilograms." / "Blue bars: round numbers, in pounds for the United States and in kilos for everyone else."

**Footer notes, three lines, passed to `slipstream.finish`, which adds the source line:**
- "One weight per athlete, from the first Games where it is recorded; 75% of athletes have one. Pounds are converted and rounded to the nearest kilo."
- "Not drawn: 63 US and 566 other athletes above 120 kg; they count in the percentages. The black line smooths the bars (Gaussian, 3 kg)."
- "Without boxing, wrestling, weightlifting, judo and taekwondo the shares are 35% and 30%. Art Competitions are excluded."

Use the slipstream theme and save with `slipstream.save`.
