Build a chord diagram in Altair, using the Slipstream theme and the helpers `finish` and `save` in `src/slipstream.py`.

**Data.** Use `data/olympics.parquet`. Keep years up to 2016, drop the sport Art Competitions, rows with no `noc`, and code UNK. Give each row a time: the year, plus 0.5 for Summer. Reduce to one row per athlete, time and `noc`, and sort by athlete and time. A change is a row whose `noc` differs from the same athlete's previous row. There are 1,672 changes by 1,566 athletes.

**Classify each change** as "country changed" if its pair of codes (old to new) and the year of the new Games match this list; otherwise it is "athlete switched".

- Soviet: URS or EUN to EUN, RUS, UKR, BLR, KAZ, LTU, EST, LAT, UZB, AZE, MDA, GEO, ARM, KGZ, TJK or TKM, 1952-2016. RUS to EST, LAT, LTU, FIN or POL, 1920-1936.
- German: from any of GER, FRG, GDR, SAA to any of GER, FRG, GDR, 1952-2016.
- Czechoslovak: BOH, HUN or AUT to TCH, 1920-1936; TCH to CZE or SVK, 1994-2016.
- Yugoslav: YUG, IOA or SCG to IOA, SCG, SRB, CRO, SLO, BIH, MKD, MNE or KOS, 1992-2016. ALB to KOS, 2016.
- Egypt and Syria: EGY or SYR to UAR, 1960; UAR to EGY or SYR, 1964-1972.
- Independence and partition: IND to PAK 1948-1956; JPN to KOR 1948; GBR to IRL 1924-1928; FRA to ALG 1964 only; SUD to SSD 2016; RHO to ZIM 1964-1980; ZIM to RHO 1960; VNM to VIE 1980-1996.
- Australasia: AUS or NZL to ANZ 1908-1912; ANZ to AUS or NZL 1920-1924.
- Malaysia: MAL to MAS 1964-1972; NBO to MAS 1964; SGP to MAS 1964; MAS to SGP 1968.
- West Indies: JAM, TTO or BAR to WIF 1960; WIF to JAM, TTO or BAR 1964-1972.
- Netherlands Antilles: AHO to ARU, 1988-2016; AHO to NED or IOA, 2012-2016 only, because the Netherlands Antilles existed until 2010.
- Independent athletes: IOA to ARU, NED or SSD 2016; IOA to TLS 2004; KUW to IOA 2016; IND to IOA 2014; IOA to IND 2014-2018.

This gives 1,279 country changes (76%) and 393 switches (24%). Also compute: country changes whose old code is URS or EUN (529), or GER, FRG or GDR (400); and the share of switches whose old code is URS, EUN or one of the 15 republics with the previous Games in 1952 or later (143, 36%).

**Nodes, clockwise from the top**, with labels:

- Soviet family: Soviet Union (URS); Unified Team, 1992 (EUN); Russia; Ukraine; Belarus; Kazakhstan; 11 other ex-Soviet states.
- World: Africa; Asia and Oceania; Americas; Rest of Europe. These use `continent` in `data/reference/noc.csv`.
- Yugoslav family: "Croatia, Slovenia, others" (CRO, SLO, BIH, MKD, MNE, KOS); Serbia; Serbia and Montenegro (SCG); Independents, 1992 (IOA before 2000); Yugoslavia.
- Czechoslovak family: Slovakia; Czechia; Czechoslovakia (TCH and BOH).
- German family: East Germany; "Germany (to 1964, from 1992)"; West Germany.

IOA from 2000 on goes with Asia and Oceania. Place the old code by the year of the athlete's previous Games and the new code by the year of the new Games.

**Layout.** Canvas 1,120 by 770, both axes hidden, y downwards, scale domains equal to the canvas. Circle centre (600, 385), radius 308. Each node's rim arc has an angle proportional to changes leaving plus changes arriving. Gaps are 1.1 degrees inside a family and 6 degrees between families; the first node starts 3 degrees after twelve o'clock. The rim is a solid `ink` band from radius 308 to 321.

Group changes by old node, new node and class; each group is one ribbon, and both ends are as wide as its count. Inside a node, sort ribbon ends by clockwise distance to the other node, farthest first; for equal distance, outgoing before incoming. A ribbon starts at radius 310 at the old team, tucked 2 px under the rim band so that it visibly meets the rim with no gap, and ends at radius 295 at the new one, leaving a clear 13 px gap. Draw the rim on top of the ribbons. Its sides are cubic Bezier curves whose control points lie on the same angles as the endpoints, at radius times 1 - min(0.95, 0.22 + 0.8 g / 135), where g is the angle in degrees between the two ends. Ribbons inside one node loop back to it.

**Marks and colour.** Draw closed outlines with filled line marks. Country changes: `blue` at 42% opacity with a 0.8 px `white` edge. Athlete switches, drawn on top: `pine` at 85% opacity with no edge. No legend.

**Node labels** sit at radius 332, left-aligned on the right half and right-aligned on the left half; near the top they are raised by up to 10 px. Nodes with more than 100 changes are bold 14 px `ink`; the rest are 12 px `slate`.

**Two text blocks** at the left edge of the canvas, each with a bold 19 px heading and 13 px `slate` lines.

- Top left, heading at y 20 in `blue`: "The country changed". Lines: "1,279 of 1,672 changes (76%). States split, merged, were" / "renamed or were suspended. The end of the Soviet Union" / "caused 529; Germany's division and reunion caused 400."
- Bottom left, heading at y 665 in `pine`: "The athlete switched". Lines: "393 changes (24%), 36% of" / "them by athletes leaving a" / "Soviet or ex-Soviet team."

**Title:** "About 3 in 4 Olympic flag changes happened because the country changed, not the athlete"

**Subtitle, two lines:** "All 1,672 times an Olympian competed for a different team than at their previous Games, Summer and Winter, 1896-2016." / "Ribbon width shows the number of changes. Each ribbon touches the rim at the old team and stops short of it at the new one."

**Note, four lines, above the standard footer:** "Any move from the Soviet Union or the 1992 Unified Team to a former Soviet republic counts as the country changing, and likewise for Yugoslavia." / "A change is counted at each new team, so one athlete can appear more than once: 1,566 athletes in all. Bohemia is drawn with Czechoslovakia." / "Independent athletes of 2000-2016 are drawn with Asia and Oceania." / "Stops at 2016 because many athletes have a new identity number after that. Art competitions are excluded."
