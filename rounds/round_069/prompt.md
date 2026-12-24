Build a left-to-right icicle chart (partition chart) of the Rio 2016 programme with Altair, using the Slipstream theme from `src/slipstream.py`.

**Data.** From `data/olympics.parquet` keep season Summer and years 1964 and 2016, and take the distinct combinations of year, sport and event. That gives 163 events in 1964 and 306 in 2016. For each event derive two fields from its name:

- Sex category: the first whole word Men, Women or Mixed in the event name after the sport name is removed.
- Contest: the event name with the leading sport name removed, then "Men's", "Women's" and "Mixed" removed. In boxing, judo, taekwondo, weightlifting and wrestling also remove a leading weight class (any word ending in "weight", hyphens allowed, or "Open Class") and the comma after it. In rowing remove "Lightweight". In sailing, drop "Heavyweight" from the one-person and two-person dinghies ("Two Person Heavyweight Dinghy" becomes "Two Person Dinghy"). Rename a contest that starts with 80, 100 or 110 metres Hurdles to "Sprint hurdles". Treat "Team Pursuit, 4,000 metres" as "Team Pursuit".

For each year compute: events; contests = distinct sport and contest pairs; extra events from sex = distinct sport, contest and sex triples minus contests; extra events from weight = events minus those triples. Expected: 1964 is 163, 105, 26, 32; 2016 is 306, 143, 102, 61.

Then split the rise in events (143) by matching sport and contest pairs across the two years. Pairs in 2016 but not 1964: 50, with 94 events. Pairs in 1964 but not 2016: 12, with 12 events. Pairs in both: 93, with 151 events in 1964 and 212 in 2016. Share of the growth from contests not held in 1964 = (94 - 12) / 143 = 57%. Share from contests held in both years = (212 - 151) / 143 = 43%.

**Order (2016).** Sports by events per contest descending, then events descending, then name. Within a sport, contests by number of events descending, then name. Within a contest, men, women, mixed, then event name.

**Canvas.** 1,250 px wide, 1,342 px high, pixel coordinates with the origin at top left, no visible axes. Every event is 4.1 px high. The three columns start at y = 84, touch the same rows, and are 1,254.6 px tall.

**Columns (rectangles with a white stroke).**

1. Sports, x 170 to 290, one block per sport, all `sky`, stroke 1.4.
2. Contests, x 292 to 520, one block per contest, stroke 1. `ink` if the contest has more events than sex categories (weight classes), `slate` if it has several events but only by sex category, `mist` if it has one event.
3. Events, x 522 to 720, one block per event, stroke 0.7. Men `blue`, women `pine`, mixed `mint`.

**Column heads.** Bold `ink` 34 px numbers at y = 34, left-aligned with each column: "31", "143", "306". Below at y = 64, 14 px `slate`: "sports", "different contests", "gold medal events".

**Sport labels.** Right-aligned at x = 139, 13 px, `slate`; the five weight-class sports are bold `ink`. Centre each on its block, then move labels by the least amount that keeps neighbours 16 px apart. Join each label (x 144) to its block's centre (x 167) with a 0.8 px `slate` line at 60% opacity. Display names: Athletics is "Track and field", Football is "Soccer", Hockey is "Field hockey", Equestrianism is "Equestrian"; other names are in sentence case ("Modern pentathlon", "Rugby sevens", "Synchronized swimming", "Table tennis", "Water polo").

**Labels in the contest blocks.** On `ink` blocks with four or more events, bold white 13 px at x = 302, centred vertically: "Weightlifting: 15 events", "Judo: 14 events", "Boxing: 13 events", "Freestyle: 12 events", "Greco-Roman: 6 events", "Taekwondo: 8 events", "Double sculls: 4 events".

**Bracket.** A 1.5 px `ink` square bracket right of the events column, from x 730 to 742 and back, spanning the first 68 events (the five weight-class sports).

**Right-hand text, left-aligned at x = 790.**

- y = 170, bold 26 px `ink`: "6 contests, 68 events". Then 15 px `slate` at y = 206, 228, 250, 272: "Boxing, judo, taekwondo and weightlifting are one" / "contest each, and wrestling is two. Weight classes and" / "separate men's and women's divisions turn those six" / "contests into 22% of all the events in Rio."
- Key. y = 480, bold 17 px: "How to read the columns". y = 512, bold 14 px: "Each contest, by how it is divided", with square swatches (size 190, x = 797) and 14 px `slate` text at x = 816: y = 540 `ink` "Into weight classes", y = 566 `slate` "By sex category only", y = 592 `mist` "Not divided: one event". y = 630, bold 14 px: "Each gold medal event", then y = 658 `blue` "Men's event", y = 684 `pine` "Women's event", y = 710 `mint` "Mixed or open event".
- Table. y = 900, bold 17 px: "Since 1964: events up 88%, contests up 36%". Column heads "1964" and "2016" in 14 px `slate`, right-aligned at x = 1150 and 1225, y = 938. Rows at y = 972, 1006, 1040, 1074 with 14 px `slate` labels: "Gold medal events" 163, 306; "Different contests" 105, 143; "Extra events: more than one sex category" 26, 102; "Extra events: weight classes" 32, 61. The 1964 values are `slate`, the 2016 values bold `ink`, both 15 px. `mist` rules from x 790 to 1225 at y = 955, 989, 1023, 1057.
- 15 px `slate` at y = 1116, 1138, 1160, 1182: "Contests not held in 1964 supply 57% of the added events," / "after subtracting the 12 contests dropped since. The" / "other 43% comes from more sex categories and weight" / "classes in contests held in both years." Both shares are defined under Data.

**Title (via `finish`).** "Rio 2016 had 306 gold medal events but only 143 different contests"

**Subtitle, two lines.** "All events at the 2016 Summer Olympics. A contest is an event with its sex category and weight class set aside: the men's and" / "women's 100 metres are one contest, and so are all 14 judo events. Block height is the number of events; most divided sports on top."

**Footnote, three lines, then the standard source line.** "Different distances, strokes, apparatus, boats, and team or individual versions count as different contests. Contests are matched on event names in the data." / "Also treated as one contest: the sprint hurdles (80, 100 and 110 m), the two team pursuits, lightweight and open rowing, and heavyweight and other dinghies with the same crew." / "Decathlon and heptathlon stay separate. Judo's open class in 1964 counts as a weight class."
