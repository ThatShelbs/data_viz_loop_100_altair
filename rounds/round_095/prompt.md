# Recreation prompt

Build two Voronoi treemaps side by side (circles cut into straight-edged cells whose area equals medals) with a small text table on the right. Use Altair with the `src/slipstream.py` theme and helpers. Token names below are Slipstream colours.

## Data

1. From `medal_table`, take NOC `FIN` and every NOC whose `continent` in `reference/noc.csv` is Africa. Use `total` per edition and NOC. Recode `UAR` to `EGY`.
2. Remove art medals. In `olympics`, keep rows with a medal, drop exact duplicates, and count distinct combinations of games, noc, sport, event and medal where sport is Art Competitions. Subtract these per games and NOC (Finland 5, South Africa 2, all but one from 1948). Results: Finland 490, Africa 479, of which 29 nations have at least one medal.
3. Finland by sport: the same distinct combinations for `FIN`, without Art Competitions, counted by season and sport. The gold in the 1948 men's pommelled horse was shared by three Finns and counts as three. Compare with Finland's medal table by season: Summer matches (309); Winter is 3 short of 181, so add one Winter cell "Sport not recorded" with 3.
   Summer: track and field 116, wrestling 85, gymnastics 25, shooting 21, boxing 16, sailing 11, canoeing 10, rowing 7, modern pentathlon 5, swimming 5, archery 4, weightlifting 3, figure skating 1. Winter: cross-country skiing 85, speed skating 24, ski jumping 22, Nordic combined 16, ice hockey 12, biathlon 7, freestyle skiing 4, snowboarding 4, not recorded 3, and 1 each for alpine skiing, curling, figure skating and military ski patrol.
4. Africa by nation: Kenya 124, South Africa 95, Ethiopia 62, Egypt 41, Nigeria 27, Morocco 26, Algeria 20, Tunisia 18, Uganda 13, Zimbabwe 8, Cameroon 6, Ghana 5, Ivory Coast 5, Namibia 5, Botswana 4, Zambia 3, two each for Tanzania, Mozambique, Burundi and Niger, one each for Burkina Faso, Gabon, Eritrea, Cape Verde, Djibouti, Mauritius, Togo, Senegal and Sudan.
5. Medals per period (first year to last year inclusive): 1906-1952 Finland 256, Africa 59; 1956-1996 160 and 145; 1998-2026 74 and 275.
6. Pace: mean of Africa's totals in 2008, 2012, 2016, 2020 and 2024 = 41. For Finland, each of those Summer Games plus the Winter Games two years later, mean = 8.

## Layout of the cells

One medal is 510 square pixels in both circles, so a circle's area is 510 times its total (radii about 282 and 279 px). Treat the circle as a 144-sided polygon. Cells are a power diagram (weighted Voronoi diagram): a point belongs to the site with the smallest squared distance minus weight.

- Start weights at target area divided by pi. Repeat up to 260 times: build the cells by clipping the circle; for the first 90 rounds move each site halfway to its cell's centroid; then add 0.35 times (target area minus actual area) to each weight. After round 90 stop when every cell is within 0.4% of its target.
- Starting sites in units of the radius. Africa: x = (longitude - 17) / 48, y = (latitude - 3) / 48 with north up, from the label points in `noc.csv`. Finland, sorted by medals descending, then season, then sport: x = -0.36 for Summer or 0.5 for Winter, plus a uniform random offset within 0.28; y uniform between -0.75 and 0.75; numpy default generator with seed 95, all x offsets drawn first, then all y.

## Drawing

Plot area 1,420 by 690 px in one layered chart, x and y in pixels with y running down and no axes. Finland's circle is centred at (285, 345), Africa's at (865, 345).

- Cells are filled polygons with a 2.5 px `white` outline. Summer = `blue`, Winter = `sky`. All African cells are `blue`.
- Label each cell of 5 medals or more with its name and, on the line below, its medals: weight 600, centred, `white` on blue and `ink` on sky. Size 19 px from 60 medals, 14 px from 20, 12 px from 10, otherwise 11 px; line step 1.2 times the size. Break names at spaces, except "Track and field" and "South Africa", which stay on one line, and "Cross-country / skiing". Put the label as near the cell's centroid as possible while keeping its box about 6 px from the edges. If the box cannot clear the edges by 1.5 px (box width = 0.53 times size times the longest line), leave the cell unlabelled; it is then named in the note.
- Above each circle, centred: 48 px above the top of the circles, bold 22 px `ink`: "Finland: 490 medals" and "All of Africa: 479 medals". 22 px above, 14 px `slate`: "One nation, split by sport" and "29 medal-winning nations; the other 25 have none".
- 26 px below the circles, bold 14 px: under Finland "Summer Games 309" in `blue`, right-aligned to x 269, a `sky` square at x 305, and "Winter Games 181" in `ink` from x 319; under Africa, centred, "Summer Games 479, Winter Games 0" in `blue`.

Right column, left edge x = 1,175:

- y 150, bold 16 px `ink`: "Africa is catching up fast". y 176, 13 px `slate`: "Medals won in each period".
- Table headings "Finland" and "Africa", bold 13 px, right-aligned at x 1,330 and 1,410, y 212. Rows 42 px apart from y 252 with the three periods in 14 px `slate` and numbers in 18 px `ink`. The last row is bold `ink`, with 275 in `blue`. `mist` rules from x 1,175 to 1,410 at y 228 and 21 px under each row.
- y 412, bold 16 px: "On course to overtake". From y 438, 13 px `slate`, 20 px apart: "Africa trails by 11 medals. It has won" / "about 41 at each of the last five" / "Summer Games; Finland wins about 8" / "in four years, Winter included." / "At that pace Africa goes ahead" / "at the next Summer Games."

## Title, subtitle, note (through `slipstream.finish`)

Title: "Finland has won more Olympic medals than all of Africa, 490 to 479"

Subtitle, two lines:
"One nation against 54: medals from every Summer and Winter Games up to 2026. A team medal counts once."
"Every medal takes up the same area in both circles. Dark blue: Summer Games. Light blue: Winter Games."

Note, four lines, then the standard footer:
"Unlabelled cells, with their medals. Africa: Cameroon 6, Ivory Coast 5, Namibia 5, Botswana 4, Zambia 3, Tanzania 2, Mozambique 2, Burundi 2, Niger 2, Burkina Faso 1, Gabon 1, Eritrea 1, Cape Verde 1, Djibouti 1, Mauritius 1, Togo 1, Senegal 1, Sudan 1."
"Finland: rowing 7, biathlon 7, modern pentathlon 5, swimming 5, archery 4, freestyle skiing 4, snowboarding 4, weightlifting 3, figure skating 2, alpine skiing 1, curling 1, military ski patrol 1, and 3 Winter medals from 2022 and 2026 whose sport the data does not record."
"Art competition medals are left out (Finland 5, South Africa 2). Finland's 4 medals from the 1906 Games, which the IOC does not recognise, are in; without them it still leads, 486 to 479."
"Egypt includes the United Arab Republic (1960 and 1964). South Africa was excluded from 1964 to 1988. No Winter Games medal has gone to Africa."
