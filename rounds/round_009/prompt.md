# Recreation prompt

Build a matrix of nested proportional circles in Altair with the Slipstream helpers (`enable`, `finish`, `save`). Each pair of circles compares the team a European nation sent to a Games in Australia with its usual team size.

## Data

Read `data/olympics.parquet`. Keep Summer rows for 1952, 1956, 1960, 1996, 2000 and 2004. Drop the sports Art Competitions and Equestrianism. Count distinct athlete ids per NOC and year, with 0 where a NOC has none. Join `data/reference/noc.csv` on NOC and keep continent Europe. Do not merge any NOC codes.

- Usual team for 1956 = mean of 1952 and 1960. Usual team for 2000 = mean of 1996 and 2004.
- Change = 100 x (sent / usual - 1).
- Row totals: sum sent and usual over every European nation with at least one athlete at all three Games of that set. 1956: 24 nations, 1,585 sent, 2,988 usual, down 47%. 2000: 48 nations, 5,161 sent, 5,138 usual, 0%.
- Nations shown: at least one athlete at all six Games, and a usual team of at least 70 for 1956. This gives 14, sorted by the 1956 usual team, largest first: Italy, Great Britain, Germany, France, Finland, Hungary, Sweden, Poland, Belgium, Denmark, Austria, Romania, Bulgaria, Norway.
- Distance: great-circle km (radius 6,371) from each shown nation's label point to the host city in `editions`, using Melbourne and not Stockholm for 1956; unweighted mean rounded to the nearest thousand. Both give 16,000.

## Layout

Plot 1,530 by 424 logical pixels, one data unit per pixel, y pointing down, no axes. The left 214 px hold row labels. The nations sit in 14 columns 94 px wide, circles centred in each column (first centre at x = 261). Circle centres are at y = 98 for Melbourne 1956 and y = 316 for Sydney 2000. A 1 px horizontal `mist` rule crosses the full width at y = 218.

## Marks

Circle area is proportional to athletes, on one scale for both rows. The largest value of all (Germany's usual team for 2000, 439) has a radius of 46 px. All circles in a pair are concentric. Draw in this order:

1. Usual team: filled `mist` circle, no outline.
2. Team sent: filled `blue` circle, fully opaque.
3. Usual team again: unfilled circle with a 1.4 px `ink` outline, so the ring stays visible where the disc is larger.

No legend.

## Text in the plot

- Nation names, centred on each column at y = 26, bold 13 px `ink`, once, above the first row.
- Change for each pair, centred, 70 px below the circle centre, bold 16 px `ink`, whole percent, always signed, with a true minus sign, such as "−48%" and "+4%".
- 19 px below that, centred, 13 px `slate`: sent and usual as whole numbers (halves round up), such as "129 vs 250".
- Row labels, left-aligned at x = 0. Row name, bold 17 px `ink`, 28 px above the circle centre: "Melbourne 1956" and "Sydney 2000". Verdict, bold 25 px `blue`, 4 px below the centre: "47% smaller" and "Full size". Totals, 13 px `slate`, line height 17, starting 27 px below the centre, on two lines: "All 24 nations: 1,585 sent," / "2,988 usual" and "All 48 nations: 5,161 sent," / "5,138 usual".

All text sits on an alphabetic baseline.

## Title, subtitle, note

Title: "Europe sent 47% smaller teams than usual to Melbourne in 1956, but full-size teams to Sydney in 2000"

Subtitle, two lines:

- "Athletes sent by European nations to two Games about 16,000 km away. Blue disc: the team sent. Black ring: the nation's usual team, the average of the Games before and after."
- "Circle area shows the number of athletes. Shown: the 14 nations at all six Games whose usual team in the 1950s was at least 70 athletes. Below each: change, then sent vs usual."

Note, three lines, above the standard data line added by `finish`:

- "Usual team: average of 1952 and 1960 for Melbourne, 1996 and 2004 for Sydney. The row totals cover every European nation present at all three Games of that set."
- "The Soviet Union, not shown because it had dissolved by 2000, sent 272 athletes in 1956 against a usual 280. Left out: the Netherlands, Spain and Switzerland, which boycotted Melbourne over the Soviet invasion of Hungary, and Liechtenstein and Monaco, which sent nobody."
- "Equestrian sport is excluded because its 1956 events were held in Stockholm; Art Competitions are excluded too. Germany was a joint East-West team in 1956 and 1960, and West Germany only in 1952."
