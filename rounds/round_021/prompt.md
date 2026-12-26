Build a Lexis diagram (age against calendar year, one life line per athlete) in Altair with the Slipstream theme.

**Data.** Use the olympics table. Keep Summer rows, drop the sport Art Competitions, drop 1906 and keep years up to 2016. Sort by year, id, sport and keep the first row per id and year, so each athlete counts once per Games. For a start year S, the returners are the ids present at S and also at S + 12. The rate is returners divided by all athletes at S. The chart shows S = 1912, 1924, 1936, 1948 and 1960. The peacetime rate pools S = 1924, 1948 and 1960 (sum of returners over sum of athletes). Repeat the 1936 and pooled rates without athletes whose sport at S is Fencing, Shooting, Sailing or Equestrianism. Also compute the 1936 rate using only athletes whose noc appears in the 1948 data.

**Lines.** One straight line per returner, from (S, age at S) to (S + 12, age at S + 12). Leave out the 13 with a missing age, which gives 740 lines. Ages are whole years, so spread them: within each S and starting age, order by id and add (position - 0.5) / group size to both ends.

**Layout.** One panel, 1240 by 720. X is the year, linear from 1911 to 1973, no title, no vertical gridlines, a label every four years from 1912 to 1972; 1916, 1940 and 1944 carry a second label line, "cancelled". Y is age, linear from 0 to 84, title "Age (years)" anchored at the start, labels at 0, 20, 40 and 60, axis gridlines off because they are drawn as marks (item 2 below).

**Marks, back to front.**
1. A cloud rectangle over 1936 to 1948, full height.
2. Horizontal mist gridlines at ages 0, 20, 40 and 60, 1 px, from 1911 to 1973, drawn above the cloud rectangle so they run unbroken across it.
3. Thin slate vertical rules at 1912, 1924, 1936, 1948, 1960 and 1972, full height, 1 px, opacity 0.5.
4. Life lines for the four other spans in slate, 0.9 px, opacity 0.5.
5. Life lines for 1936 to 1948 in blue, 0.9 px, opacity 0.75.
6. Dashed ink vertical rules (4 on, 4 off, 1.2 px, opacity 0.7) at 1916, 1940 and 1944, from age 13 to 61.
7. The line of Ilona Elek (1936 to 1948, age 29 to 41) in ink, 4 px.

**Text under each span,** centred at S + 6. At y 9.6 the rate in bold: "5.3%", "2.4%", "6.9%", "3.1%", "2.9%". At y 5.7 the counts: "125 of 2,377", "74 of 3,067", "272 of 3,959", "127 of 4,074", "155 of 5,352". At y 3.3: "one Games cancelled", "none cancelled", "two Games cancelled", "none cancelled", "none cancelled". The 1936 span uses a 34 px blue rate and bold 14 px ink lines; the others use a 26 px slate rate and 13 px slate lines.

**Annotations,** left-aligned at x 1936.5, top-aligned at the y given. Headings are 14 px bold, body text 13 px slate with 17 px line height.
- y 82.5, blue heading: "Not only sports with long careers". y 80, four lines: "Without fencing, shooting, sailing / and riding, 4.2% still came back, / against 1.6% in the three spans / with no cancelled Games".
- y 70, ink heading: "Black line: Ilona Elek, Hungary". y 67.5: "Won the foil at 29 and again at 41".

**Title,** two lines: "Olympians of 1936 lost two Games to war, yet 6.9% were back in 1948," and "more than double the peacetime rate of their era".

**Subtitle,** two lines: "Each line is one athlete who competed at two Summer Games 12 years apart, rising from their age at the first to their age at the second." and "Percentages: share of all athletes at the first Games who competed again exactly 12 years later, whether or not they competed in between."

**Note,** three lines above the standard source line: "Peacetime rate: 2.8%, the 1924, 1948 and 1960 athletes combined, with no Games cancelled. It has since risen to 5.0-5.3% (athletes of 1992-2004)." then "The 1936 total includes 636 athletes from nations absent in 1948, Germany and Japan among them. Without them the rate is 8.1%." then "Art Competitions are excluded. 13 returning athletes with no recorded age are counted in the percentages but have no line. Lines are spread within each year of age."
