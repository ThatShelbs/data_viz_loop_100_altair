# Recreation prompt

Build a circle-packing chart: eight nations, each a grey circle that encloses a ringed white circle (its leading athlete), with one equal-size disc per Olympic medal.

## Data

1. Read `olympics`, drop exact duplicate rows, and set Art Competitions aside. Read `medal_table` and `reference/noc.csv` (for nation names).
2. Nation total: sum `total` in `medal_table` by `noc` over all editions, minus the nation's Art Competitions medals (distinct games, event, medal, id). Also count the nation's distinct games + event + medal + team combinations with a medal in the athlete rows. Use the larger of the two. This matters for Luxembourg: 4 in the table, 5 in the athlete rows.
3. Keep nations with a total of at least 4. Exclude the codes MIX, IOA, AIN, ROC, EOR and ROT. 114 nations remain.
4. Recover team medals missing from the 2018-2026 athlete rows. For each Games and nation where `medal_table` shows exactly one medal more than the athlete rows, take rows with a null `noc`, give each athlete the `noc` from their own other rows, and keep events with fewer than three medal types listed. If one event is left, credit its medal to those athletes. This adds Botswana's men's 4 x 400 metres relay medals of 2020 and 2024.
5. An athlete's medals for a nation = distinct games + event + medal. Rejoin athletes split over two ids (one below 135572, one at or above it) when nation, sport and sex match, birth year (year minus age) is within one year, and every word of the newer name appears in the older name, nickname included. This gives Jerry Tuwai of Fiji three medals.
6. Share = athlete's medals / nation total. Keep nations whose top athlete has a share of 0.5 or more. Sort by share descending, then total descending, then code. The result, in order: Zimbabwe 7 of 8, Namibia 4 of 5, Costa Rica 3 of 4, Fiji 3 of 4, Grenada 3 of 5, Singapore 3 of 6, Botswana 2 of 4 (two athletes tied), Panama 2 of 4.

## Layout

Plot area 1,140 x 635 px, hidden axes in pixel units, y running down. Grid of 4 columns (285 px each) by 2 rows (335 px apart), filled left to right. Each cluster's centre is at the middle of its column, 108 px below the top of its row.

One medal disc has a radius of 21 px; call that 1 unit. Neighbouring discs are 2.18 units apart, centre to centre.

- Leader's discs, centred on the athlete circle: 7 = one in the middle and six around it at 30, 90, 150... degrees; 4 = a square; 3 = a triangle pointing up; 2 = side by side.
- Athlete circle radius = the largest distance from its centre to a disc centre, plus 1.28 units.
- Other medals: discs at a distance of athlete radius + 1.16 units from the athlete circle's centre, side by side along an arc centred on the lower right (45 degrees below horizontal).
- Nation circle: the smallest circle enclosing the athlete circle and the other discs, plus 0.3 units of margin. Centre it in the cell.

## Marks and colours

Circles only. Nation circle: `mist`, no outline. Athlete circle: `white` with a 1.5 px `blue` outline. Leader's discs: `blue`. Other discs: `slate`. All fully opaque. No legend.

## Text under each cluster

Centred on the column, at these distances below the top of the row:

- 236 px, 18 px bold `ink`: "Zimbabwe: 7 of 8", "Namibia: 4 of 5", "Costa Rica: 3 of 4", "Fiji: 3 of 4", "Grenada: 3 of 5", "Singapore: 3 of 6", "Botswana: 2 of 4 each", "Panama: 2 of 4".
- 259 px, 14 px bold `blue`: "Kirsty Coventry", "Frankie Fredericks", "Claudia Poll", "Jerry Tuwai", "Kirani James", "Feng Tianwei", "Bayapo Ndori and Letsile Tebogo", "Lloyd LaBeach".
- 279 px, 13 px `slate`: "Swimming, 2004-2008", "Track and field, 1992-1996", "Swimming, 1996-2000", "Rugby sevens, 2016-2024", "Track and field, 2012-2020", "Table tennis, 2008-2012", "Track and field, 2020-2024", "Track and field, 1948".
- 299 px, 13 px `ink`, three nations only: Zimbabwe "No medal since 2008", Costa Rica "No medal since 2000", Botswana "Ring shows one athlete; together, 3 of 4". Botswana's two athletes share the 2024 relay medal, so their distinct medals number 3; draw one ring with two blue discs, as for a single athlete.

## Title block and footer

Use `slipstream.finish`.

Title, two lines: "One swimmer won 7 of Zimbabwe's 8 Olympic medals;" / "seven other nations with 4+ owe one athlete half or more"

Subtitle, three lines:

- "Every Summer and Winter medal, 1896-2026, for the 8 of 114 nations with at least 4 medals where one athlete won or shared in half or more."
- "Each disc is one medal, each grey circle one nation. Blue discs, ringed: that athlete's medals. Dark discs: the nation's other medals."
- "At the other extreme, Michael Phelps's 28 medals, the most of anyone, are 0.9% of the 3,160 won by the United States."

Note, four lines above the standard source line:

- "A team medal counts once for the nation and once for each member. All of Fiji's medals are in rugby sevens; Tuwai was in the men's team for three of the four."
- "In Botswana, Ndori and Tebogo each have 2 of 4, one of them the same relay medal. The data does not say who won the country's two relay medals; they"
- "were matched to its only relay team at each Games. Art Competitions and neutral teams are left out. Totals follow the official medal table or the athlete records,"
- "whichever is larger. That leaves out Luxembourg: Marc Girardelli has 2 of 4 in the official table, but 2 of 5 if the 1900 marathon is counted."
