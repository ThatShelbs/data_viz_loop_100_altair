# Recreation prompt

Draw five loyalty-card style "stamp cards", one per nation, each with one round dated stamp per Olympic Games attended: a large card for Monaco above four small cards. Use Altair with the theme and helpers in `src/slipstream.py`. Colour names below are Slipstream tokens.

## Data

1. From `olympics`, drop 1906 and exact duplicate rows. Where `noc` is missing, fill it from the same athlete's other rows at the same Games if those give exactly one code.
2. Sport rows are all rows except Art Competitions. Turn them into entries. A Games and event is a team event if any one NOC has more than one Gold row in it. In a team event, one entry is one distinct pair of `noc` and `team`; in any other event, one entry is one athlete `id`. An entry has a medal if any of its rows does. For each Games and event, the equal chance is the number of entries with a medal divided by the number of entries (entries with no nation included). So a team counts once and can win one medal.
3. Medal-winning nations are every NOC with a medal in a sport row, plus every NOC in `medal_table` after 1948. Remove them. For each remaining NOC count distinct athletes and entries in sport, sum the equal chances over those entries, and count distinct Games over all rows, art included.
4. Take the five NOCs with the most Games: Monaco 35 Games, 88 athletes, 181 entries, equal-chance sum 12.51; Andorra 27, 75, 207, 11.05; Bolivia 24, 99, 170, 9.64; Malta 22, 93, 110, 8.37; Myanmar 19, 88, 101, 10.53. Round the sums to whole medals for display. The sixth has 18 Games.
5. Monaco's one medal: bronze, "Art Competitions Mixed Architecture", 1924 Summer, winner aged 29. In 1932 Monaco had only artists. Brazil also has 35 Games.

## Canvas

One layered chart, 1,240 by 796 px, x and y in pixels with y running down from the top, no axes. All text is vertically centred on its y; left-aligned unless stated.

**Cards.** Rounded rectangles (corner radius 18), `cloud` fill, `slate` outline 1.2 px. Monaco: x 1 to 1239, y 1 to 446. Small cards: four, each 295 px wide with 20 px gaps, from x 0, y 508 to 794, in the order Andorra, Bolivia, Malta, Myanmar.

**Stamps, Monaco.** One per Games in date order (Winter before Summer in the same year), 12 per row, first centre at (70, 132), 100 px apart across and 102 px down, so rows of 12, 12 and 11. Each is a `white` disc with an outer ring of radius 42 and width 3.5 and an inner ring of radius 36 and width 1. Ring colour is the season: Summer `blue`, Winter `sky`. Inside, centred: the year, bold 19 px `ink`, 8 px above centre, and "Summer" or "Winter", 12 px `slate`, 13 px below centre. The 1932 stamp reads "1932*".
The 1924 stamp is different: a solid `pine` disc of radius 47 with "1924" (bold 21 px, 9 px above centre) and "Bronze" (bold 14 px, 13 px below centre) in `white`.

**Stamps, small cards.** Seven per row, first centre 32 px from the card's left edge and 74 px below its top, 38.4 px apart across and 39 px down. `white` disc, one ring of radius 16.5 and width 2.2 in the season colour, two-digit year with a curly apostrophe such as ’76, 12 px weight 600 `ink`, centred.

## Text on the canvas

- "Monaco", bold 28 px `ink`, at (24, 38).
- A `pine` vertical line, 2 px, at x 170 from y 20 down to the 1924 stamp, drawn behind the stamp. To its right at x 182: "Its only medal: bronze for architecture", bold 18 px `pine`, y 29; "Won by a 29-year-old in the art competitions of the 1924 Summer Games", 14 px `slate`, y 53.
- Right-aligned at x 1216: "35 Olympics", bold 18 px, y 29; "as many as Brazil", 14 px `slate`, y 53.
- At (24, 414), 15 px `ink`: "In sport: 88 athletes, 181 entries, no medal. If every entry in an event had the same chance, they would have brought about 13."
- At (0, 482), bold 18 px `ink`: "The next most Games attended without a medal of any kind".
- On each small card: the nation's name, bold 18 px, 16 px from the left edge and 28 px below the top; on the same line, right-aligned 16 px from the right edge, bold 14 px, "27 Olympics" (24, 22, 19). At 240 and 262 px below the top, 13 px `slate`: "75 athletes, 207 entries" and "At equal chances: about 11 medals"; then "99 athletes, 170 entries" and 10; "93 athletes, 110 entries" and 8; "88 athletes, 101 entries" and 11.

## Title block and footer (`slipstream.finish`)

- Title: "Monaco has been to 35 Olympics, and its only medal was for architecture"
- Subtitle line 1: "The five nations that have attended the most Olympics without winning a medal in sport, 1920-2026. One stamp is one Games attended."
- Subtitle line 2: "Dark blue ring: Summer Games. Light blue ring: Winter Games. Green: the one medal."
- Note line 1: "* In 1932 Monaco sent only artists. Medals were awarded for art from 1912 to 1948. The 1906 Games are not counted."
- Note line 2: "Equal chances: each entry gets its event's medals divided by its entries. A team counts as one entry and can win one medal. A yardstick, not a forecast."
- The standard source line follows.
