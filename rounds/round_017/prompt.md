# Recreation prompt

Build one Altair chart with the Slipstream theme: a two-sided arc diagram with one line per athlete. Plot area 1,330 px wide by 741 px tall, one pixel per layout unit, no visible axes or gridlines, white background.

## Data

Use the `olympics` table, years 1948 to 2016 inclusive, without the sport Art Competitions. Keep the athletes (`id`) who appear in both seasons: 100 of 114,562. For each athlete take the first year in each sport, then make one row for every combination of a Summer sport and a Winter sport of that athlete: 104 rows, because four athletes did one Summer sport and two Winter sports.

An athlete is "Summer first" if their first Summer year is strictly earlier than their first Winter year, otherwise "Winter first". A tie counts as Winter first because in every shared year up to 1992 the Winter Games opened earlier. This gives 53 Summer first and 47 Winter first; 16 of the 47 are ties.

Group the sports into blocks. Summer: Athletics, Cycling, Hockey, and "Other summer" for the rest. Winter: Bobsleigh, Speed Skating, Cross Country Skiing, Ice Hockey, and "Other winter" for the rest.

For the text, count the athletes with both Athletics and Bobsleigh (43), those of them with athletics first (34) and with bobsleigh first (9), and those who entered any 100, 200 or 400 metres, any sprint hurdles or 400 metres hurdles, or a 4 x 100 or 4 x 400 metres relay (31). Count those with Cycling and Speed Skating (16) and those with skating first (15). Three of the 100 have a medal in both seasons.

## Layout

The vertical coordinate runs from -350 to 391, with 0 at the middle of the spine. The spine is a row of nine rounded rectangles (corner radius 4) from y = -27 to y = 27. From left to right, as left edge and width: Athletics 0, 224; Cycling 236, 152; Hockey 400, 96; Other summer 508, 96; then a wider gap; Other winter 648, 96; Ice Hockey 756, 96; Cross Country Skiing 864, 96; Speed Skating 972, 98; Bobsleigh 1082, 248. The width rule is 6 px times the larger of the block's line counts above and below, plus 8, and at least 96. Summer blocks are `blue`, Winter blocks are `sky`.

Block labels are centred, bold, 13 px with 17 px line height, `white` on the Summer blocks and `ink` on the Winter blocks: "Track and field", "Cycling", "Field hockey", "12 other / sports", "7 other / sports", "Ice hockey", "Cross-country / skiing", "Speed / skating", "Bobsleigh" (a slash marks a line break). "Track and field" and "Bobsleigh" are 17 px.

## Lines

Each row is half an ellipse from its slot on the Summer block to its slot on the Winter block. Summer-first athletes arch above the spine and Winter-first athletes hang below it. Slots are 6 px apart and centred in the block, separately for the upper and lower side. Order the slots so that arcs nest: within a Summer block, lines to the farthest Winter block sit leftmost; within a Winter block, lines from the farthest Summer block sit rightmost; within one pair of blocks the leftmost Summer slot joins the rightmost Winter slot. Within a pair, sort by first Summer year, then id.

With half = half the distance between the two slots, the curve is x = centre + half cos(t), y = plus or minus (29 + 0.54 half sin(t)), for 40 even steps of t from pi to 0, drawn with natural interpolation.

Draw order and style: first the 15 Winter-first cycling and speed skating lines in `sky`, 2 px, so that white gaps stay visible between them; then all 43 track and field and bobsleigh lines, above and below, in `blue`, 2.4 px; then all other lines in `slate`, 1.6 px, opacity 0.6, on top so that each can be followed across the light blue band. The blocks and labels go above all lines.

## Text

Four corner texts and one text under the light blue band. Each has a bold 17 px heading and 14 px `slate` body text with 19 px line height, 24 px below the top of the heading in the corners and 22 px below it under the band. All text is anchored at its top. Headings are `ink` except the two on the right, which are `blue`. A slash marks a line break.

- Top left, left-aligned at x = 0, from the top edge: "Summer Games first →", then "53 athletes: arcs above the sports".
- Bottom left, left-aligned at x = 0, heading 44 px above the bottom edge: "Winter Games first ←", then "47 athletes: arcs below the sports".
- Top right, right-aligned at the right edge, from the top edge: "From the track to the sled", then "34 of the 43 did / track and field first. / 31 of the 43 had run sprints, / hurdles or sprint relays".
- Bottom right, right-aligned at the right edge, heading 63 px above the bottom edge: "From the sled to the track", then "9 of the 43 did / bobsleigh first".
- Under the light blue band, centred at x = 653 in the white gap between that band and the lower blue band, heading 7 px below the band's lowest point (y = -257): "From the ice to the bike", then on one line "Light blue: 15 of 16 skater-cyclists skated first".

Title, two lines: "Of the 100 Olympians who did both Summer and Winter Games in 1948-2016," and "43 paired track and field with bobsleigh".

Subtitle, two lines: "Athletes who competed at both a Summer and a Winter Olympics, 1948-2016: about one in 1,150 Olympians. Each line is one athlete," and "joining their Summer sport (left) to their Winter sport (right)."

Footnote lines, above the standard source line that `slipstream.finish` adds:

- "Three won medals at both: Clara Hughes, Christa Rothenburger-Luding and Lauryn Chenet Williams."
- "4 athletes did three sports and have two lines. 16 did both Games for the first time in the same year; they count as Winter first, because the Winter Games came earlier in the year."
- "Other summer sports: canoeing, football, judo, modern pentathlon, rowing, sailing, shooting, softball, swimming, water polo, weightlifting and wrestling."
- "Other winter sports: alpine skiing, biathlon, freestyle skiing, luge, nordic combined, short track speed skating and ski jumping."
- "Stops at 2016 because many athletes have a new ID in the data from 2018. Art Competitions are excluded."
