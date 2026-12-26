# Recreation prompt

Build a connection map in Altair with the Slipstream theme: curved lines on a world map join each nation to the nation whose Summer Olympic medal mix is most like its own. A text list of the crossing pairs and two short notes sit under the map.

## Data

From the olympics table keep Summer rows with a medal, years 1992 to 2016. Recode NOC EUN to RUS; merge nothing else. Keep one row per games, event, NOC and medal, so a team medal counts once. Count rows by NOC and sport. Keep NOCs with at least 30 medals: 40 nations.

Turn each nation's counts into shares of its own medals by sport. The overlap of two nations is the sum over sports of the smaller of their two shares. A nation's closest match is the other nation with the highest overlap; if several tie, choose one on the same continent (this only affects Ethiopia, Kenya and Jamaica, all 100% track and field; Jamaica's match is Ethiopia). Continent is the column in the reference file noc.csv. A match crosses when the two continents differ: 17 nations. Drop repeats, so a mutual pair is one link; 14 links cross. For each pair, find the two sports with the largest smaller share, in descending order.

For the footnote, shuffle the continent labels among the 40 nations 4,000 times (seed 59) and average the number of crossing matches: 25.3.

## Canvas and map

One layered chart, 1300 wide by 720 high, in pixel coordinates with y pointing down and no axes. The basemap is world_110m.topo.json without Antarctica (id 010), filled mist with white borders 0.8 wide, clipped, in an equirectangular projection: scale 1300 divided by 350 degrees in radians, longitude 0 and latitude 0 at x 631.4, y 310. Nations sit at their noc.csv latitude and longitude in the same projection.

## Lines

Each link except three is a quadratic curve of 60 points. Order the two ends left to right; at fraction u the point is the straight-line position plus a perpendicular lift of 4u(1-u) times bend times the straight length. Positive bend bulges north. Bend is 0.2 by default, with these exceptions: Australia-United States -0.193, China-South Korea -0.2, Denmark-New Zealand 0.27, Cuba-Uzbekistan 0.24, North Korea-Bulgaria 0.13, Kazakhstan-Turkey 0.12, Jamaica-Ethiopia 0.06, Spain-Great Britain 0.05. Round caps.

Three long links are cubic Bezier curves of 60 points instead, so that they keep clear of other lines and dots. From the western dot to the eastern dot, their two control points in canvas pixels are:

- Japan-United States: (480, -50) and (1130, -60). It arches over Greenland and Siberia and drops to Japan from the north, never touching the Denmark-New Zealand line.
- Great Britain-New Zealand: (490, 270) and (960, 190). It rounds Spain, then crosses North Africa and the Indian Ocean.
- Australia-Great Britain: (380, 300) and (850, 410). It swings wide into the Atlantic and crosses Africa south of Kenya.

Draw in this order: same-continent links in slate, 1.3 wide, opacity 0.7; crossing links in blue, 1.8 wide, opacity 0.5; Denmark-New Zealand in solid blue, 3 wide; Cuba-Uzbekistan in solid blue, 5.5 wide.

## Dots and map labels

Every nation has a filled circle with a white outline 1 wide: area 60 in blue if its own match crosses, area 28 in slate otherwise. Labels are ink, 12 px, weight 600, each over a white copy with a 3.5 px white outline at opacity 0.85. Cuba and Uzbekistan are instead bold, 15 px, blue. Offsets from the dot in pixels (right, down):

- Text ending left of the dot: Cuba (-9, 0), Great Britain (-9, -4), United States (-9, 6), Canada (-9, 0), North Korea (-9, 0), Denmark (-61, -16).
- Left-aligned text starting at the offset: Uzbekistan (9, 5), Ethiopia (9, 5), Japan (9, 6), Russia (9, 0), Kazakhstan (10, -6), Jamaica (9, 8), Australia (0, 16), Turkey (-4, 15), France (-13, 14).
- Centered: New Zealand (0, 15), Brazil (0, 15), South Africa (0, 15), China (0, 15), Iran (6, 14), Germany (-2, 52), Bulgaria (-2, 32).

Three labels have a straight ink leader, 0.8 wide, between these offsets from the dot: Denmark (-6, -2) to (-58, -15), Germany (0, 6) to (-1, 44), Bulgaria (0, 6) to (-1, 24).

The other nations have no label.

## List under the map

Heading at x 0, y 518, bold 16 px ink: "The matches that cross continents". At y 538, 13 px slate: "14 links cover 17 nations, because 3 pairs are mutual: Turkey-Iran, New Zealand-Denmark and Cuba-Uzbekistan." Below it, the 14 crossing pairs by overlap, highest first, in two columns of seven starting at x 0 and x 455; first row at y 562, rows 25 apart. In each row: the overlap as a whole percent, bold 13 px blue, right-aligned 34 px in; the pair, 13 px ink, 46 px in (bold for New Zealand-Denmark and Cuba-Uzbekistan); the shared sports, 12 px slate, 236 px in. Use ↔ between nations that are each other's match and → for a one-way match, pointing to the match.

- 100% Jamaica → Ethiopia: Track and field
- 82% Turkey ↔ Iran: Wrestling, weightlifting
- 73% New Zealand ↔ Denmark: Rowing, sailing
- 67% Great Britain → New Zealand: Track and field, cycling
- 66% Canada → Germany: Track and field, swimming
- 65% Kazakhstan → Turkey: Wrestling, weightlifting
- 64% Cuba ↔ Uzbekistan: Boxing, judo
- 63% Australia → Great Britain: Cycling, rowing
- 60% United States → Australia: Swimming, track and field
- 59% China → Russia: Gymnastics, shooting
- 59% South Africa → United States: Swimming, track and field
- 58% North Korea → Bulgaria: Weightlifting, wrestling
- 52% Brazil → France: Judo, swimming
- 48% Japan → United States: Swimming, gymnastics

## Notes on the right

Both start at x 930. Headings are bold 16 px; body text is 13 px slate, line height 18, top-aligned.

- Heading at y 518 in blue: "Cuba fights like Uzbekistan". Body from y 534, three lines: "Boxing, judo and wrestling: 63% of Cuba's 161" / "medals, 91% of Uzbekistan's 33. Cuba's overlap" / "with its neighbor Jamaica is 17%."
- Heading at y 622 in ink: "Denmark sails like New Zealand". Body from y 638, two lines: "Rowing and sailing: 39% of Denmark's medals," / "42% of New Zealand's."

## Title, subtitle and footer (through the finish helper)

Title, two lines: "By the sports it wins in, Cuba's closest Olympic match is Uzbekistan." / "17 of 40 nations have their closest match on another continent"

Subtitle, two lines: "Each line links a nation to the one whose mix of medals by sport is most like its own. 40 nations with at least 30 medals, Summer Games 1992-2016." / "Blue: the match is on another continent. Grey: same continent. Percentages: the share of their medal mix the two have in common, sport by sport."

Note, three lines above the standard source line: "↔ each is the other's closest match; → one way only. Beside each pair: the sports they share most. A team medal counts once. Ties go to the same continent." / "Geography still counts: if continents did not matter, about 25 of 40 matches would cross. Continents follow the Olympic associations, so Turkey is in Europe." / "Cuba's next closest is Kazakhstan, at 60%. Russia includes the 1992 Unified Team. Medals later stripped may be included. Stops at 2016: later team records are incomplete."
