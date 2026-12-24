Build a tally chart (five-bar gates) in Altair with the Slipstream theme, saved with the title and footer helpers. It shows how often Summer Olympic hosts win events that are new to the Games.

**Data.** From `olympics`, keep Summer rows with year up to 2016, dropping 1906 and the sport Art Competitions. Reduce to one row per sport, event and year. An event is new in the first year its exact name appears, with one exception applied to every period: a name that directly took over from an event dropped at the same Games, with only the name, sex label, distance or crew format changed, counts as established from the start. New weight classes count as new, and so do different contests that took a dropped event's place (team table tennis for doubles, team synchronised swimming for solo and duet). The exceptions, by the Games where the name first appears:
- 1952: Equestrianism Mixed Dressage, Individual; Equestrianism Mixed Dressage, Team
- 1956: Athletics Men's 20 kilometres Walk; Equestrianism Mixed Jumping, Team
- 1964: Equestrianism Mixed Three-Day Event, Individual; Equestrianism Mixed Three-Day Event, Team
- 1968: Shooting Mixed Free Pistol, 50 metres; Shooting Mixed Free Rifle, Three Positions, 300 metres; Shooting Mixed Rapid-Fire Pistol, 25 metres; Shooting Mixed Small-Bore Rifle, Prone, 50 metres; Shooting Mixed Small-Bore Rifle, Three Positions, 50 metres; Shooting Mixed Trap
- 1972: Athletics Women's 100 metres Hurdles
- 1984: Shooting Men's Running Target, 50 metres
- 1988: Rowing Women's Quadruple Sculls; Sailing Men's Two Person Dinghy; Sailing Mixed Windsurfer
- 1992: Rowing Women's Coxless Fours; Sailing Men's One Person Dinghy; Shooting Men's Running Target, 10 metres
- 1996: Athletics Women's 5,000 metres; Shooting Men's Skeet
- 2000: Athletics Women's 20 kilometres Walk
- 2004: Sailing Men's Two Person Keelboat
- 2012: Canoeing Men's Canadian Singles, 200 metres; Canoeing Men's Kayak Doubles, 200 metres; Canoeing Men's Kayak Singles, 200 metres; Sailing Men's One Person Heavyweight Dinghy; Sailing Men's Skiff

The host is `host_noc` from `editions` for that Summer year (drop edition 48, the 1956 Stockholm riding events). The host won an event if its code is among the NOCs with a Gold row in that event and year. An event counts once.

**Numbers.** For each Games of 1988-2016, count new events and established events, and how many of each the host won; percentages are wins divided by events, shown whole with halves rounded up (2 of 16 reads 13%). Results, as new then established: 1988 4 of 13, 8 of 224; 1992 2 of 16, 11 of 241; 1996 6 of 21, 38 of 250; 2000 3 of 34, 13 of 266; 2004 0 of 6, 6 of 295; 2008 2 of 8, 49 of 294; 2012 4 of 9, 25 of 293; 2016 1 of 5, 6 of 301. Totals: 22 of 112 (20%) and 156 of 2,164 (7%). Three side results: (a) for new events in a sport that also had established events at that Games, sum the host's win rate in those established events (8.3 expected, against 17 won of 89); (b) for new events of 1988-2012 whose name also has a gold four years later, count wins by the same nation at home (21, 20%) and four years later (13, 12%), of 106; do the same for established events of 1988-2012 (112 wins four years later, of 1,803, 6%); (c) the same new and established rates for 1948-1976 pooled, 5 of 85 (6%) and 62 of 1,226 (5%).

**Canvas.** One layered plane, 1,240 px wide and 826 px tall, measured in pixels from the top left, with no visible axes. All marks are rules and text. White background.

**Rows.** Eight rows in time order, 74 px apart, the first centred 88 px from the top. At x = 0: the English host city and year in bold ink 15 px, 9 px above the row centre, and the country in slate 12.5 px, 11 px below it. Cities: Seoul, Barcelona, Atlanta, Sydney, Athens, Beijing, London, Rio de Janeiro.

**Tally strokes.** One stroke per new event, 112 in all, the host's wins first. Gates of five start at x = 190 and repeat every 84 px. In a gate, strokes one to four are vertical, 34 px tall, centred on the row, at 8, 22, 36 and 50 px from the gate's left edge. The fifth is a slash from 2 px left of the edge and 12 px below centre to 60 px right of the edge and 12 px above centre. Host wins are blue, 5.5 px wide, drawn on top. Other strokes are slate at 38% opacity, 3 px wide. Round caps.

**Text under each tally**, at x = 190, 31 px below the row centre, blue, 12.5 px:
- 1988: Men's and women's team archery; table tennis men's singles and women's doubles
- 1992: Two women's judo classes: half-lightweight and lightweight
- 1996: Women's football, softball, double trap, 4 x 200 m freestyle, team synchro; men's beach volleyball
- 2000: Men's madison cycling; women's water polo; women's flyweight taekwondo
- 2004: No new event won (slate instead of blue)
- 2008: Men's and women's team table tennis
- 2012: Women's keirin, omnium and team pursuit; women's flyweight boxing
- 2016: Women's skiff sailing

**Columns**, right-aligned on each row centre. New events: the count, such as "4 of 13", ending at x = 900 in ink 14 px, and the whole percentage ending at x = 970 in bold blue 16 px. Established events: the same at x = 1,100 and x = 1,170, both in slate. Two-line bold 14 px headings end at x = 970 and x = 1,170, at 9 and 28 px from the top: "New events / won by host" in blue, "Established events / won by host" in slate.

**Key**, 18 px from the top: a blue vertical stroke 24 px tall at x = 198 with "won by the host" in bold blue at x = 210, and a pale slate stroke at x = 380 with "won by another nation" in slate at x = 392, both 14 px.

**Total row.** A 1 px slate line from x = 0 to 1,170, 656 px from the top. At 684 px: "All eight hosts" in bold ink 17 px at x = 0; "22 of 112" bold ink 16 px; "20%" bold blue 26 px; "156 of 2,164" bold slate 16 px; "7%" bold slate 26 px, in the same columns.

**Three notes** below, each with a bold ink 15 px heading at 746 px and three slate 13.5 px lines 19 px apart from 769 px:
- x = 0: "Not just their favourite sports" / "89 new events joined sports already on the" / "programme. Hosts won 17. At their rate in the" / "same sports' established events: about 8."
- x = 420: "Part of the edge travels" / "Of 106 new events held again four years later," / "these nations still won 13 away (12%), against" / "6% of established ones. At home: 21 (20%)."
- x = 800: "It was not always so" / "In 1948-1976, hosts won much the same share" / "of both: 6% of new events (5 of 85)" / "and 5% of established ones."

**Title**, two lines: "From 1988 to 2016, Summer Olympic hosts won 20% of brand-new events," / "but only 7% of established ones"

**Subtitle:** "Gold medals at the Summer Games of 1988-2016. Each stroke is one event held at the Olympics for the first time; count them in fives."

**Footnote**, three lines above the standard source line:
- "New means first held at that Games. Fifteen events count as established because they took over from a dropped event with only the name, distance or crew format changed,"
- "such as men's 200 m kayak singles for 500 m. New weight classes count as new; so do different contests that took a dropped event's place, such as team table tennis for doubles."
- "Starts in 1988 because boycotts lifted hosts' wins in 1980 and 1984. Stops in 2016 because event names change in the data after that. The data shows who won, not why."
