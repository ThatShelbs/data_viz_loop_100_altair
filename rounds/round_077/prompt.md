Build one mirrored stream chart (stacked areas above and below a shared zero line) with a column of text and two small tables to its right. Use Altair and the Slipstream helpers.

**Data.** From the medal table keep Summer editions from 1952 to 2024. Sum `total` by year and NOC (1956 has two edition ids; add them). Missing combinations are 0. Upper group: BUL then ROU. Lower group: GBR, then FRA, then ITA. Each side is stacked outward from zero in that order. From the main table keep Summer rows for BUL and ROU in 1988 and 2016: count distinct athlete ids per year (240 and 146), and count medals per sport after keeping one row per year, NOC, event and medal. The medal fall from 1988 is 88% to 2016 and 73% to 2024.

**Canvas.** Two views side by side, 50 px apart: the chart, 860 by 660 px, and the text column, 290 by 660 px.

**Chart.** x is the year, linear, domain 1952 to 2024, no title, no gridlines, labels at 1952, 1964, 1976, 1988, 2000, 2012, 2024. y is medals, linear, domain -180 to 80, axis title "Medals at each Games", gridlines and labels at -150, -100, -50, 0 and 50 printed without the minus sign. Upper bands are positive, lower bands negative. Straight segments between Games, each band with a 1 px white outline. Bulgaria in 1984 is 0. Fills: Bulgaria blue, Romania sky, Britain ink, France slate at 75% opacity, Italy slate at 35% opacity. A 4 px white horizontal rule lies on zero.

**Labels in the chart.** Position is given as (year, y value).
- 22 px bold: "1988: 59" in blue, centred at (1988, 71); "1988: 54" in ink, centred at (1988, -115); "2024: 16" in blue, right-aligned at (2024, 25); "2024: 169" in ink, right-aligned at (2021, -167).
- Two vertical 2 px rules at 1988: blue from 59 to 65, ink from -54 to -108.
- Above the 1984 notch, 13 px regular ink, three centred lines at x = 1984: "Bulgaria" at y 47, "boycotted" at 40.7, "in 1984" at 34.4. Under them a vertical 2 px ink rule at 1984 from 29 down to 7, pointing at the notch.
- 18 px bold, left-aligned: "Bulgaria and Romania" in blue at (1953, 70); "Britain, France and Italy" in ink at (1953, -92).
- 14 px bold band names: "Bulgaria" in white, starting at (1974, 10); "Romania" in ink, centred at (1996, 25); "Britain" in white at (2008, -22); "France" in white at (2008, -71); "Italy" in ink at (2008, -107), the last three left-aligned.

**Text column.** Positions are px from the top; all left-aligned at x = 0 unless stated. Headings are 16 px bold ink, body text 14 px. Table rows are 26 px apart; the two number columns are right-aligned at x = 220 and x = 290, bold ink, under slate year headings.
- 40: heading "Smaller teams are only part of it". At 66, 86, 106, 126 and 146 in slate: "From 1988 to 2016 the two nations sent" / "39% fewer athletes (240 to 146)" / "but won 88% fewer medals (59 to 7)." / "2016 was the low since 1988. By 2024 the" / "medal fall was 73% (59 to 16)."
- 206: heading "Their top sports faltered in 2016". Table from 234, years 1988 and 2016: Gymnastics 12, 1; Rowing 10, 1; Wrestling 9, 2. Below it in 12 px slate, at 340 and 357: "Rowing crew medals after 2016 are missing" / "from the athlete data, so 2024 is not shown."
- 417: heading "Not every communist state sank". Table from 445, years 1988 and 2024: Hungary 23, 19; Poland 16, 10; Czechoslovakia* 8, 6 (TCH, then CZE plus SVK); Yugoslavia* 12, 17 (YUG, then SRB, CRO, SLO, MKD, MNE, KOS and BIH).
- 575, 12 px slate: "* 2024: the countries that succeeded it".

**Title, two lines.** "In 1988 Bulgaria and Romania won more Olympic medals than" / "Britain, France and Italy combined. By 2024 it was 16 to 169"

**Subtitle.** "Medals won at each Summer Games, 1952-2024. Band thickness is the number of medals, on the same scale above and below the line."

**Note, three lines above the standard source line.**
"One medal per event, however many athletes shared it. Bulgaria boycotted the 1984 Games; Romania went. Many Western nations stayed away in 1980."
"The Games grew from 739 medals in 1988 to 1,044 in 2024. As a share of all medals, the two went from 8.0% to 1.5% and the three from 7.3% to 16.2%."
"France hosted in 2024 and Britain in 2012. Team size and sports stop at 2016: after that, many team entries in the athlete data lack a nation or a medal."
