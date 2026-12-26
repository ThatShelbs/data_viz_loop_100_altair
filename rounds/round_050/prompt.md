Build a two-part Altair chart on a white page with the Slipstream theme: a line panel 1220 px wide and 470 px tall, and under it, 10 px lower, a strip of dots 1220 px wide and 130 px tall. Both use the same horizontal scale.

**Data.** From `data/olympics.parquet` keep rows whose sport contains "Equest", year 1952 or later, and whose event name does not contain "Team". Read the discipline from the event name: Dressage, Jumping, or Eventing ("Three-Day" also means Eventing). Drop rows before the first Games at which a woman entered that discipline: dressage 1952, jumping 1956, eventing 1964. Keep one row per id, games and event. Every discipline has exactly three medals at each Games.

**Derived numbers.** Per discipline and Games: riders, women riders, medals won by women. Medals predicted = 3 x women riders / riders. Running balance = cumulative sum over Games of (medals won by women minus medals predicted). Final balances are about +5.0 for dressage, +1.4 for eventing and -1.0 for jumping; dressage bottoms at -3.4 in 1984.

**Shared horizontal scale.** Year, linear, domain 1942 to 2044, no axis. A `cloud` rectangle covers 1998 to 2026 over the full height of both parts, behind everything.

**Line panel.** Vertical scale -4.4 to 6, not rounded. Axis labels at -4, -2, 0, 2, 4, 6, written with a sign (+2, a true minus sign, plain 0), no axis title. Horizontal gridlines in `mist` at all of those except 0, and a 1.5 px `slate` line at 0; all run only from 1942 to 2026 and lie over the shaded rectangle. One straight-segment line per discipline, each starting at its first Games (no added zero point before it), with a dot at every Games. Drawn in this order: jumping `slate`, 2.5 px, dot size 35; eventing `sky`, 2.5 px, dot size 35; dressage `pine`, 5 px, dot size 90.

**Text in the line panel** (left-aligned; positions are year, value):
- Right-hand labels at 2027. Name in bold 17 px, with two lines of 13 px `slate` just beneath (0.45 units lower). Dressage, `pine`, at its final value plus 0.3: "Women won 36 of 57" / "Their numbers predict 31.0". Eventing, `ink`, at its final value plus 0.5: "Women won 13 of 48" / "Their numbers predict 11.6". Jumping, `slate`, at its final value: "Women won 5 of 54" / "Their numbers predict 6.0".
- 13 px `slate` at (1943, 5.6): "Above zero: more medals so far than their numbers predict". Same style at (1943, -3.72): "Below zero: fewer medals so far than their numbers predict".
- Bold 16 px `pine` at (1981, 5.25): "2000-2024: a clean sweep", with 14 px `slate` from 4.8 down: "Women won all 21 medals." / "Their numbers predict 13.2."
- Bold 16 px `pine` at (1953, -2.35): "1952-1984: the reverse", with 14 px `slate` from -2.8 down: "Women won 8 of 27 medals." / "Their numbers predict 11.4."

**Dot strip.** Vertical scale -0.1 to 3.6, no axis. Rows: Dressage at 3, Eventing at 2, Jumping at 1, each named in bold 14 px `ink`, right-aligned at 1949. One filled dot (size 125) per medal: gold at year minus 1.1, silver at the year, bronze at year plus 1.1. Colour `pine` when a woman won it, `blue` when a man did; no legend. Year labels for every Games from 1952 to 2024, centred, 12 px `slate`, at height 0.15. To the right at 2027: "21 in a row" in bold 16 px `pine` at height 3; "● Won by a woman" in bold 13 px `pine` at height 2.0; "● Won by a man" in bold 13 px `blue` at height 1.4.

**Title, two lines:** "Women have won the last 21 individual dressage medals," / "though 37% of the riders were men". The 37% is men's share of the 374 individual dressage riders of 2000-2024.

**Subtitle, three lines:** "Individual riding events at the Summer Games, 1952-2024, where men and women compete against each other." / "The 37% is 139 of the 374 dressage riders in 2000-2024, counting each rider once per Games." / "Lines: running total of medals won by women, minus the number their share of the riders predicts. Dots: every medal, in the order gold, silver, bronze."

**Footnote, three lines above the standard source line:** "Each discipline starts at the first Games with a woman entered (dressage 1952, jumping 1956, eventing 1964). Team events are left out." / "Event names change after 2016; the three disciplines were matched by name across the change." / "The 21 medals went to 11 different women, most of them from Germany, Britain and the Netherlands. The gap is a pattern, not proof of a cause."

Use `slipstream.finish` for the title block and footer and `slipstream.save` to export.
