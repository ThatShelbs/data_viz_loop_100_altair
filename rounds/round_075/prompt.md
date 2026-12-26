Build a Voronoi map in Altair that divides the world by nearest Summer Olympic host city, with an enlarged Europe map and a text panel below it. Use the Slipstream theme and colour tokens.

**Data**

1. Host cities: from `editions`, keep Summer rows whose `games` value appears in `olympics`. Sort by year and keep the first row per `city_english`. This gives 23 cities, Stockholm (1912) included. Use the `lat` and `lon` columns.
2. Nations: distinct non-null `noc` in `olympics` for games "2024 Summer", without AIN and EOR (204). Join `data/reference/noc.csv` for name, continent, lat and lon. Read that file without turning text such as "NA" into nulls.
3. Great-circle distance on a sphere of radius 6,371 km from each nation to each host. Nearest host = smallest distance. Count nations per host. Expected: Athens 57, Barcelona 20, Atlanta 19, Beijing 16, Rio de Janeiro 12, Sydney 12, Moscow 11, Mexico City 10, Rome 8, Munich 6, Seoul 6, Tokyo 5, Berlin 4, Helsinki 4, London 3, Stockholm 2, Antwerp 2, St. Louis 2, Melbourne 2, Paris 1, Amsterdam 1, Montreal 1, Los Angeles 0.
4. Per continent: number of nations, median distance to the nearest host, most common nearest host with its count, and number of Summer Games held there (continent of `host_noc`, over all held Summer rows except the separate 1956 Stockholm equestrian row, `edition_id` 48; 1906 counts).
5. Kenya test: count nations whose distance to Kenya's own label point is smaller than their distance to the nearest host (38, of which 33 African, Kenya included).
6. Cells: spherical Voronoi tessellation of the 23 host points on the unit sphere, with vertices sorted around each region and converted to longitude and latitude. Each cell is one closed GeoJSON polygon feature, wound clockwise seen from outside the globe, so that d3 fills the inside.

**World map** (1,240 wide, 608 tall, top). Equal Earth projection rotated by -11 degrees longitude, scale 1,240 / 5.43, translated to (620, 304). Layers from bottom to top, all clipped to the frame:

- Countries from `world_110m.topo.json` (object `countries`): `mist` fill, `white` stroke 0.6.
- The Athens cell: `blue` fill at 20% opacity, `blue` stroke 2.
- The other 22 cells: no fill, `slate` stroke 1 at 70% opacity.
- The Athens outline again, `blue`, 2.2 wide, on top.
- One dot per nation, size 16: `blue` if Athens is nearest, otherwise `slate`.
- One diamond per host city, size 110, `ink` with a `white` stroke of 1.2.
- Bold 12 px `ink` labels, city name then count (for example "Beijing 16"), beside the non-European hosts only: St. Louis above; Los Angeles left; Mexico City below, right-aligned with its right end 18 px right of the diamond and its middle 26 px below it, so that it sits wholly inside its own cell; Montreal right and slightly up; Atlanta below right; Rio de Janeiro right; Tokyo right; Seoul below on two lines, "Seoul" over "6" (14 px apart), centred 8.5 px right of the diamond with the first line 20 px below it, so that it fits between the two borders of its narrow cell; Beijing up left; Sydney right; Melbourne below left.
- Callout in the southern Indian Ocean, left edge at longitude 60, latitude -30, just outside the south-east edge of the Athens cell: "Athens 57" in bold 24 px `blue`; 24 px below it, 13 px `ink`, "Nearest host for 57 nations,"; 42 px below, "33 of them in Africa".

**Europe map** (610 wide, 440 tall, below left, 22 px under the world map). Same layers, dots size 26, diamonds size 150, `mist` frame. Mercator, centre longitude 17, latitude 50.5, scale 640, translated to the middle. Title above it, 15 px bold, left: "Europe enlarged: 12 host cities share the continent". Bold 12 px labels with counts for Athens (`blue`, below right), Paris (below), London (left, slightly up), Stockholm (up left), Antwerp (outside its small cell, to the left and slightly down: right-aligned, ending 66 px left of the diamond and 14 px below it, over southern England), Amsterdam (above, centred 5 px right of the diamond and 23 px above it, clear of the borders on both sides), Berlin (right), Helsinki (up right), Rome (left), Munich (above), Moscow (below), Barcelona (below). A straight `ink` leader, 1 px wide, drawn above the maps and dots, joins the Antwerp label to its diamond: it runs from 62 px left and 13 px below the diamond to 7 px left and 1.5 px below it. No label covers a cell border and no patch hides one.

**Text panel** (570 wide, 440 tall, 56 px to the right of the Europe map). Coordinates are pixels from its top left; no axes.

- At y 10, bold 15 px: "How far is the nearest host city?"
- Column heads, 12 px `slate`, in two lines at y 44 and 60: "Summer Games / held there", right-aligned at x 215; "Median distance / to nearest host", right-aligned at x 365. One line at y 60, left-aligned at x 400: "Most common nearest host".
- Five rows, 14 px, from y 90 in steps of 32, with the continent name at x 0. Africa is bold `blue`, the rest `ink`. Africa, 0, 3,875 km, "Athens, 33 of 54". Oceania, 2, 3,578 km, "Sydney, 12 of 17". Asia, 4, 2,810 km, "Beijing, 16 of 44". Americas, 7, 2,383 km, "Atlanta, 19 of 41". Europe, 18, 465 km, "Athens, 11 of 48".
- At y 284, bold 15 px: "What one African Games would change"
- "38" in bold 34 px `pine`, its top at y 312. Beside it at x 58, 14 px `ink`, two lines at y 322 and 342: "nations are closer to Kenya than to any past host city," and "33 of them in Africa. Kenya itself is 4,444 km from Athens."

**Title** (two lines): "Africa has never hosted the Summer Olympics;" and "for 33 of its 54 nations, the nearest host is Athens"

**Subtitle** (two lines): "The world divided by nearest Summer host city, 1896-2024. Everywhere inside a border is closer to that city than to the other 22." and "Diamonds: host cities, with the number of nations nearest to each. Dots: the 204 nations that competed at Paris 2024."

**Note** (three lines, above the standard source line): "Shortest distance over the globe, from one central point per nation (placed to within about a degree). The count for Kenya includes Kenya itself." / "Stockholm counts as a host city for 1912. Nations are national Olympic committees; continents follow the Olympic associations. Refugee and neutral teams are left out." / "Games held: 31 Summer Games, counting the 1906 Intercalated Games and not the cancelled ones."
