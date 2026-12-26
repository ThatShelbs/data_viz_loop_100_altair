Build one Altair chart, a track map: two era-by-era paths drawn over a pale map of Europe and northern Africa. Use the Slipstream theme and helpers (`enable`, `finish`, `save`).

**Data.** Summer Games from 1924 to 2024, in six periods: 1924-36, 1948-56, 1960-72, 1976-88, 1992-04, 2008-24. Nation positions are `lat` and `lon` in `data/reference/noc.csv`, except that RUS, ROC and AIN take the position of URS (Moscow). Codes with no position (MIX, IOA, EOR, ROT) are dropped.

- Teams: from `olympics`, without the sport Art Competitions, count distinct athlete ids per year and NOC (null NOC rows fall out). Each NOC and year is one team entry. Nation weight in a period = number of Games entered. Athlete weight = sum of the yearly athlete counts.
- Medals: `total` in `medal_table` per year and NOC, minus that NOC's Art Competitions medals that year (medal rows of that sport, de-duplicated on year, event, noc, medal). Medal weight = sum over the period.
- Midpoint = weighted median of latitude and, separately, weighted median of longitude: sort by the coordinate, take the first value whose cumulative weight reaches half the total.
- Kilometres south = (first period latitude minus last period latitude) x pi x 6371 / 180. Nations 2,835, medals 823, athletes 823, medals without USA 990.
- Share south = weight of nations with latitude below 30, as a percentage of all located weight.

Expected midpoints (latitude, longitude). Nations: 42.8, 10.5; 32.4, 12.6; 22.3, 11.6; 18.7, 12.4; 17.6, 17.9; 17.3, 20.2. Medals: 47.2, 9.0; 47.2, 12.6; 47.2, 17.5; 47.2, 12.9; 42.8, 19.1; 39.8, 15.2.

**Canvas.** 1,100 wide by 850 tall. No axes, legend or grid. Text sizes and pixel positions below are logical, with the origin at the top left.

**Basemap.** `world_110m.topo.json`, feature `countries`, geoshape filled `mist` with 1 px `white` borders, clipped to the canvas. Azimuthal equidistant projection centred on longitude 5, latitude 32, scale 960, centred at (550, 425). The sea is the white page. Project all points with the same formula into pixels. Country names in capitals, `slate`, 11 px, 75% opacity, left-aligned, starting at (latitude, longitude): FRANCE 48.3, 1.2; SPAIN 39.8, -4; POLAND 52.3, 17; ALGERIA 24.8, 2.5; LIBYA 27.3, 18.3; EGYPT 26.8, 29.5; MALI 18.3, -2; NIGER 15.6, 8.2; CHAD 13.6, 18.4; SUDAN 16, 30.5; ITALY 44.9, 9.0; GERMANY 51.3, 8.

**Paths.** Nations in `blue`, medals in `ink`. Each is a 5 px line through the six midpoints in time order, with a dot (size 130, 2 px white outline) at the first five and a large dot (size 620, 3 px white outline) at the last. Bold period labels in the path's colour, 13 px, and 16 px for the last. Nations: the first four labels to the left of their dots, 1992-04 above its dot, 2008-24 to the right. Medals: 1924-36 to the left; two stacked labels centred above the two dots that nearly coincide, "1948-56" 34 px above the second dot (and 2 px right of it) and "and 1976-88" 18 px above the fourth; 1960-72, 1992-04 and 2008-24 to the right.

**Annotations.** Bold 18 px heading, then 14 px `ink` lines 20 px apart, starting 25 px below the heading. All text is left-aligned and sits directly on the map with no card behind it, so no land is hidden.

- At (175, 122), over the Atlantic west of France, heading in `ink`: "Midpoint of the medals". Lines: "About 800 km south, from Switzerland" / "to the sea off southern Italy, after a" / "swing east and back around 1960-72".
- At (396, 470), inside Algeria, heading in `blue`: "Midpoint of the nations". Lines: "About 2,800 km south, from" / "the sea off Tuscany to Chad".
- At (0, 300), over the Atlantic, heading in `ink`: "The medals match the athletes". Lines: "The athletes' midpoint also moved about" / "800 km south. In 2008-24 it is almost" / "the same spot as the medals' midpoint." / a blank line / "In 2008-24, nations south of 30°N were" / "65% of the teams, but had" / "31% of the athletes" / "and 20% of the medals."

Scale bar at the bottom right: a 2 px `slate` line ending 20 px from the right edge and 18 px above the bottom, length 1000 / 6371 x 960 px, with "1,000 km" in 12 px `slate` centred above it.

**Title**, two lines: "The midpoint of Olympic nations has moved 2,800 km south, into Chad." / "The midpoint of the medals has moved only 800 km south"

**Subtitle**, two lines: "Summer Games, 1924-2024, in six periods. At each midpoint, half of the teams (blue) or medals (black) come from" / "nations further north and half from further south; likewise east and west. Large dots: 2008-2024."

**Note**, four lines, above the standard source line:

- "Each nation sits at one label point, so a midpoint is approximate and one large nation can hold it in place. Russia and the Soviet Union are placed at Moscow."
- "Without the United States the medal midpoint moves 990 km south, from Germany to Bulgaria. A nation counts once per Games it entered; a medal counts once per event."
- "Refugee, independent and mixed teams have no location and are left out, as are Art Competitions. Athletes listed without a nation (2020-2024) are not counted."
- "The Games before 1924, with 12 to 31 nations each, are left out. Modern borders."
