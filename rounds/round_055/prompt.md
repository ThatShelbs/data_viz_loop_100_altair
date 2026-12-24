# Recreation prompt

Draw a horizontal dendrogram of 17 Summer Olympic sports, clustered by which teams win them, using `data/olympics.parquet`, `data/reference/noc.csv` and `src/slipstream.py`.

## Data

1. Keep Summer rows from 1960 to 2016 with a medal. Stop at 2016 because for 2020 and 2024 the table has no relay, pair, crew or doubles medals, nor team medals in individual sports such as riding and fencing (ball-game teams do have theirs). Keep one row per games, event, medal and noc, so a team medal counts once. Do not merge any noc codes.
2. Keep sports with at least 100 such medals and at least 9 different Games: 17 sports.
3. Build a table of medals, teams (noc) by sports. Keep teams with at least 30 medals in these sports: 49 teams, 9,550 medals.
4. Expected medals = team total x sport total / grand total. Surplus = (medals - expected) / square root of expected. A team overperforms at a sport when medals exceed expected.
5. Take the Spearman correlation of the surplus columns between every two sports, across the 49 teams. Distance = 1 - correlation. Cluster with average linkage. Cutting into two clusters gives the riding family (9 sports) and the lifting family (8 sports).
6. Order the leaves: at each join, the branch whose sports have the higher mean of (correlation with Equestrianism minus correlation with Weightlifting) goes on top. The result, with the three teams of largest surplus for each sport in order, is: Equestrianism: Switzerland, Germany, West Germany; Sailing: Denmark, New Zealand, Spain; Cycling: Netherlands, Switzerland, Denmark; Swimming: United States, Australia, East Germany; Rowing: New Zealand, Romania, East Germany; Canoeing: Hungary, Germany, Czechia; Diving: China, Mexico, United States; Archery: South Korea, Finland, Ukraine; Athletics: Kenya, Jamaica, Ethiopia; Judo: Japan, South Korea, Cuba; Volleyball: Brazil, Japan, Cuba; Fencing: Italy, France, Hungary; Shooting: China, Italy, Austria; Boxing: Cuba, Kazakhstan, Uzbekistan; Gymnastics: Japan, Romania, Soviet Union; Wrestling: Turkey, Iran, Bulgaria; Weightlifting: North Korea, Bulgaria, China. Team names come from the `name` column of `noc.csv`.
7. For the check in the footnote, repeat steps 3 to 5 without these codes: URS, EUN, RUS, GDR, POL, HUN, ROU, BUL, TCH, CZE, SVK, YUG, SRB, SCG, CRO, SLO, UKR, BLR, KAZ, GEO, ARM, AZE, UZB, KGZ, LTU, LAT, EST, MDA, CUB, CHN, PRK, MGL, VIE.

## Layout

One layered chart 1,240 px wide and 678 px tall, pixel coordinates with y running down, no Altair axes. Sports sit 32 px apart starting at y = 40, with 34 px of extra space between the two families (Riding at 40, Track and field at 296, Judo at 362, Weightlifting at 586). Leaves end at x = 520, which is correlation 1. A join at correlation r sits at x = 520 - 420 x (1 - r), so 0.5 is at x = 310 and 0 at x = 100. The last join, at -0.15, is at about x = 38.

Draw each join as a square bracket: a horizontal rule from each child to the join's x, and a vertical rule between them. A joined branch sits midway between its two children. Rules are 2.5 px with square caps: `blue` inside the riding family, `ink` inside the lifting family, `slate` for the last join.

Behind them: vertical 1 px `mist` lines at correlations 1, 0.5 and 0, from y = 20 to y = 610. Two `mist` bands 30 px tall, from x = 526 to 1,240, sit behind the Riding and Weightlifting rows.

## Text

- Sport names, left-aligned at x = 536, size 15, `ink`. Equestrianism reads "Riding (equestrian)" in bold `blue`; Athletics reads "Track and field"; Weightlifting is bold.
- The three team names, comma-separated, left-aligned at x = 706, size 13, `slate`; bold `ink` in the two banded rows. Above them at y = 8, bold size 13 `ink`: "Leading specialists"; on the same line at x = 838, size 12 `slate`: "three teams furthest above expected medals, adjusted for size".
- Under the gridlines, size 12 `slate`: "1", "0.5" and "0" at y = 624; at y = 644 "Same teams excel" (right-aligned to x = 520) and "No link" (centred on 0). The axis title has its own line at y = 668, centred on 0.5, bold size 13 `ink`: "Average correlation between sports, across teams".
- Note at x = 1,000, y = 82, bold size 15 `blue`: "Good at riding, not at lifting". Below it from y = 98, size 13 `slate`, line height 18: "The 16 teams that overperform at / riding won 240 of the 263 riding / medals, but only 47 of the 431 / in weightlifting".
- Note at x = 1,000, y = 470, bold size 15 `ink`: "Good at lifting, not at riding". Below it from y = 486 in the same style: "The 17 teams that overperform at / lifting won 344 of the 431 lifting / medals, but only 19 of the 263 / in riding".

Slashes mark line breaks.

Title, two lines: "Olympic sports form two families: all 16 teams that / overperform at riding underperform at weightlifting".

Subtitle, two lines: "17 Summer sports, 1960-2016, joined by who wins them. The further right two branches meet, the more the same teams excel at both. / Overperform: a sport supplies a bigger share of a team's medals than of all medals."

Footnote lines, above the standard source line from `slipstream.finish`:

- "Stops at 2016: the athlete data for 2020 and 2024 has no relay, pair, crew or doubles medals, nor team medals in sports such as riding. Sports with at least 100 medals and 9 Games."
- "The 49 teams with at least 30 medals in these sports; every count and share covers only their 9,550 medals. Brazil only just overperforms at riding (3 medals, 2.9 expected)."
- "Teams are as recorded, so West Germany, East Germany and Germany are separate, as are the Soviet Union and Russia. A team medal counts once, as do two medals of one colour in one event."
- "Expected medals follow from team and sport size. Leading specialists rank by medals above expected, divided by the square root of expected; correlations are Spearman, on the same measure."
- "Cold War sport systems are part of the story: without teams from Communist or formerly Communist states, the riding-lifting"
- "correlation weakens from −0.62 to −0.26, and West Germany, Germany and Mexico overperform at both."
