Build a node-link network diagram showing how many Olympic medallists each pair of swimming strokes shares. Use `src/slipstream.py` for the theme, colours, title block, footer and saving.

**Data.** From the main Olympics table keep sport "Swimming" and drop events whose name contains "Relay", "Open Water" or "Marathon". Read the stroke from the event name: Freestyle, Backstroke, Breaststroke or Butterfly. Drop individual medley. Keep 1968 to 2024. Before counting, merge nine medallists who have two ids, replacing the later id with the earlier: Cate Campbell 140289 to 17687, Katie Ledecky 140375 to 67746, Kylie Masse 140491 to 76218, Penny Oleksiak 140353 to 88651, Adam Peaty 140146 to 92529, Yevgeny Rylov 140107 to 103877, Emily Seebohm 140494 to 108198, Sarah Sjöström 140286 to 111543, Tatjana Schoenmaker 146938 to 140524.

**Counts.** For each swimmer collect the set of strokes in which they won any medal at any Games. A node's value is the number of swimmers whose set contains that stroke: Freestyle 251, Butterfly 132, Backstroke 119, Breaststroke 117. A link's value is the number whose set contains both strokes: Freestyle-Butterfly 29, Freestyle-Backstroke 6, Butterfly-Backstroke 3, Breaststroke-Butterfly 1, Breaststroke-Freestyle 0, Breaststroke-Backstroke 0. Also compute, over all entrants and one record per swimmer per Games, the share of each stroke's swimmers who entered at least one other stroke at the same Games: Breaststroke 4%, Butterfly 28%, Backstroke 17%.

**Canvas.** 1,140 by 640 px plot area with no axes and no grid. Pixel coordinates, x from the left and y from the top (0 at the top). All positions below are in these coordinates.

**Nodes.** Filled circles with area proportional to the value, the Freestyle circle having a radius of 88 px. Centres: Freestyle (175, 330), Butterfly (500, 110), Backstroke (500, 550), Breaststroke (930, 330). Fill `ink`, except Breaststroke in `blue`. White outline, 4 px. Inside each, centred, in white: the stroke name in bold 14 px, 9 px above the centre, and the count in 17 px, 13 px below the centre.

**Links.** Straight lines between node centres, drawn under the nodes, 2.5 px thick per shared medallist (72.5, 15, 7.5 and 2.5 px). Fill `sky`, except Breaststroke-Butterfly in `blue`. Under each link put a white line 8 px thicker, so crossings are clean. Draw thinner links first. The two zero links are dotted `slate` lines, 1.5 px thick, dash 3 and gap 6, beneath everything else.

**Labels.** Left-aligned unless stated. Headline labels are bold 20 px `ink`, vertically centred on y. Body text is 14 px `slate`, line height 19 px, with its top at y.
- (105, 100) "29 swimmers"; body at (105, 116), three lines: "won medals in both," / "Mark Spitz and Michael" / "Phelps among them".
- (150, 486) "6 swimmers"; body at (150, 502), two lines: "Natalie Coughlin and" / "John Naber among them".
- (518, 238) "3 swimmers".
- (650, 118) "1 swimmer: Léon Marchand" in `blue`; body at (650, 134): "Gold in the 200 m of each stroke, Paris 2024".
- "No one" in bold 16 px `ink`, centred at (690, 312), and again left-aligned at (745, 468).
- (850, 478) "Few even try" in bold 16 px `ink`; body at (850, 494), four lines: "4% of breaststroke swimmers" / "entered another stroke at the" / "same Games. In butterfly, 28% did;" / "in backstroke, 17%."

**Title**, two lines: "Of 117 Olympic breaststroke medallists since 1968," / "only Léon Marchand has won a medal in another stroke"

**Subtitle**, two lines: "Swimmers with an individual medal in each stroke, Summer Games 1968-2024. Circle area shows the number of medallists." / "Link thickness shows how many of them won medals in both strokes, at any Games. Dotted: none."

**Note**, three lines above the standard source footer: "Relays, open water and individual medley (all four strokes in one race) are not counted. One swimmer, Kristin Otto, won medals in three strokes and is in three links." / "1968 was the first Games with 100 m and 200 m races for men and women in all four strokes. Before that, 3 swimmers won medals in breaststroke and another stroke." / "Nine medallists listed under two athlete numbers in the data were merged."
