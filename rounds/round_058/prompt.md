# Recreation prompt

Draw one world map (a choropleth with diverging fills) in Altair with the Slipstream theme, with a key above it and a small aligned table under it. All in one layered chart, 1,210 px wide and 730 px tall, on pixel coordinates with no axes (x 0 to 1210 rightward, y 0 to 730 downward). Text positions below are (x, y) in those pixels, vertically centred on y.

## Data

1. From `olympics`, keep season Summer, years 1996 to 2016 (six Games). Join `reference/noc.csv` on `noc` for continent, `iso_numeric` (as text), lat and lon.
2. Group sports: "track" = Athletics; "combat" = Boxing, Fencing, Judo, Taekwondo, Wrestling; everything else "other".
3. Medals: rows with a medal, one row kept per games + event + medal + noc. This gives 5,585, equal to the official medal table.
4. Per nation: medals, track, combat, and net = 100 x (track - combat) / medals.
5. Class per nation: fewer than 3 medals = "few"; absolute net under 10 = "even"; otherwise the side with more medals (track if net is positive, combat if negative), strong when absolute net is 40 or more, light when it is 10 to under 40.
6. Continent and world shares of medals in track and in combat. World includes independent athletes.
7. Entrants: athletes counted once per sport per Games. For Asia: share of all entrants who are in track, and the share of track and of combat entrants who won any medal in that sport.

## Map

- Basemap `world_110m.topo.json`, object `countries`, without Antarctica (id 010). Equal Earth projection, scale 225, translate (575, 366). Join classes to country ids by `iso_numeric`; countries with no nation or no medals count as "few".
- Fills: strong combat = `pine`; light combat = the diverging ramp at 0.72; even = `mist`; light track = the diverging ramp at 0.28; strong track = `blue`; few = `cloud`. Outline `slate`, 0.4 px, 55% opacity.
- Circles of size 62 with a 1 px `white` outline, in the class colour, at the lat/lon of coloured nations that have no shape in the basemap (Bahrain, Hong Kong, Singapore) and at Jamaica, Bahamas and Trinidad and Tobago.

## Key (top left)

Five touching swatches, each 138 px wide and 14 px tall, starting at x = 0, 140, 280, 420, 560, top at y = 24, in the order strong combat, light combat, even, light track, strong track. A sixth, "few", starts at x = 760. Same thin `slate` outline. Labels 12 px `slate`, centred under each at y = 50: "40 points or more", "10 to 40", "Within 10 points", "10 to 40", "40 points or more", "Fewer than 3 medals". Above, at y = 11, 14 px bold: "Combat sports win more" in `pine` from x = 0, and "Track and field wins more" in `blue`, right-aligned at x = 698.

## Annotations (`ink` unless stated)

- Right-aligned at x = 605, in the South Atlantic: "Africa" 15 px bold at y 436; "71% in track" 24 px bold `blue` at y 462; then 12 px lines at y 486, 502, 518: "Kenya and Ethiopia won" / "101 of 224 medals. Without" / "them it is still 47%".
- Left-aligned at x = 758, in the Indian Ocean: "Asia" 15 px bold at y 436; "35% in combat" 24 px bold `pine` at y 462; then 12 px lines at y 486, 502, 518, 534: "Only 4% in track, though track" / "took 15% of its entrants:" / "3% of them won a medal," / "against 22% in combat".
- Right-aligned at x = 228, in the Pacific: "Jamaica, Bahamas, Trinidad" 13 px bold at y 300; "74 of 75 medals in track" 12 px at y 317. A 1 px `ink` line runs from (234, 301) to just left of the Jamaica dot.

## Table (under the map)

Columns right-aligned at x = 330, 500, 670, 840, 1010, 1180: Africa, Americas, Europe, Oceania, Asia, World, with 13 px bold `ink` headers at y 640. Row labels from x = 0, 13 px:

- y 668, `blue`, semi-bold: "Share won in track and field". Values 71%, 24%, 12%, 8%, 4%, 15%.
- y 692, `pine`, semi-bold: "Share won in combat sports". Values 12%, 21%, 24%, 1%, 35%, 24%.
- y 716, `slate`: "All medals". Values 224, 1,136, 2,822, 316, 1,085, 5,585, 13 px.

Percentages are 15 px in the row colour, bold for Africa and Asia. Two `mist` rules, x 0 to 1184, at y 653 and y 704.

## Title block and footer (`slipstream.finish`)

Title, two lines: "Africa wins 71% of its Summer Olympic medals in track and field;" / "Asia wins 4% there and 35% in combat sports"

Subtitle, two lines: "Each nation's share of medals won in track and field, compared with its share won in combat sports (boxing, fencing, judo," / "taekwondo, wrestling). Six Summer Games, 1996-2016. Colour shows which share is larger, and by how many percentage points."

Note, four lines:

- "One medal per event, however large the team. Combat sports have more medals to win, partly because most give two bronzes per class."
- "Entrants are athletes counted once per sport per Games. Dots mark nations too small to see. Many shares rest on few medals. French Guiana is coloured with France."
- "Not on the map: 12 medals won by Serbia and Montenegro, Kosovo and independent athletes. Continents follow the Olympic associations, so Turkey and the Caucasus count as Europe."
- "Starts in 1996, the first Summer Games after the Soviet Union, Czechoslovakia and Yugoslavia had all broken up; stops in 2016 because later team records are incomplete."

The standard data credit follows.
