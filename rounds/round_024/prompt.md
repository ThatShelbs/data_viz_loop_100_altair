Build one Altair chart with the shared Slipstream theme from `data/olympics.parquet`, `data/medal_table.parquet` and `data/reference/noc.csv`.

**Data.** Medals by event: `total` in the medal table for games "2016 Summer". Medals handed out: drop exact duplicate rows of the main table, keep games "2016 Summer" with a non-null medal, and count rows per noc. Keep the nations with at least 8 medals by event: 35. Use display names from the reference file. Within these 35, rank each count from high to low, with ties sharing the best rank. Row order, top to bottom: medals by event descending, then medals handed out descending, then name. Expected: United States 121 and 264, rank 1 and 1; Germany 42 and 159, 5 to 2; Kenya 13 and 13, 20 to 28; Cuba 11 and 11, 22 to 31; Croatia 10 and 24, 27 to 20; Serbia 8 and 54, 31 to 11.
Squad sports are Basketball, Football, Handball, Hockey, Rugby Sevens, Volleyball and Water Polo, without beach volleyball events. Their distinct event, medal and noc combinations are 42 of 972 medals by event (4%); their rows are 590 of 2,023 medals handed out (29%). Serbia's part is 4 squads and 49 medals.

**Form.** A dumbbell plot with directional heads: one horizontal row per nation, a hollow circle at its rank by event and an arrowhead at its rank by medals handed out. One panel, 1,230 px wide and 24 px per row unit; the vertical domain runs from -2.2 at the top to 35.8 at the bottom, so 912 px tall. Rows sit at 1 to 35. No Altair axes; use pixel positions for x. Rank 1 is at x = 1200 and rank 35 at x = 310, linear between, so moving right means climbing.

**Marks, back to front.**
1. Vertical mist rules at ranks 1, 5, 10, 15, 20, 25, 30 and 35, from row 0.3 to 35.6, with slate 13 px centred labels at row -0.3: "1st", "5th", "10th" and so on.
2. White rectangles behind the three notes and the Serbia row, so no gridline crosses text. Then a full-width blue band at 10% opacity behind the Serbia row, one row tall.
3. Movement lines: blue for nations that rise, slate for nations that fall, 3 px at 60% opacity. Serbia is blue, 9 px, fully opaque. Nations whose rank is unchanged have no line.
4. Filled triangles pointing in the direction of travel at the second rank, same colour, size 90 (Serbia 420), pulled back 3 px (Serbia 7 px) so that the point lands on the rank.
5. Circles filled white with a 2 px outline in the row's colour (slate where unchanged), size 55 (Serbia 130), at the first rank.

**Columns at the left.** Nation name left-aligned at x = 8, medals by event right-aligned at x = 185, medals handed out right-aligned at x = 265; 13 px ink, with Serbia in bold blue 15 px. Bold ink 13 px headings: "Nation" at row -0.3; "Medals," at row -1.2 over "by event" at row -0.3; "Medals," over "handed out" in the same rows. Above the rank labels, right-aligned at x = 1200, row -1.4, bold ink: "Higher in the medal table →".

**Notes.** Each is a bold 17 px heading with slate 14 px text (20 px line height) starting 1.05 rows below, left-aligned.
- Ink heading "Why the order changes" at rank position 24.6, row 3; three lines: "Seven squad sports supplied 4% of medals" / "counted by event, but 29% of the medals" / "athletes took home".
- Ink heading "One medal, one winner" at rank position 10.2, on Cuba's row (26); three lines: "Each of Cuba's 11 medals and Kenya's 13" / "came in an event for individuals, not" / "teams, so both slide down".
- Blue heading "Serbia: 8 medals become 54" at rank position 10.2, on Serbia's row (31); three lines: "49 of the 54 went to 4 squads: two" / "in basketball, one in volleyball," / "one in water polo".

**Title.** "Count every medal handed to an athlete, and Serbia jumps from 31st to 11th in the Rio table"

**Subtitle, two lines.** "The 35 nations with at least 8 medals at the 2016 Summer Games. Nations are ranked by total medals, not golds first as in most Olympic tables." and "Circle: rank when each event won counts as one medal. Arrowhead: rank when every athlete's medal counts. Blue moves up, grey moves down; a circle alone did not move."

**Note, three lines above the standard source footer.** "Nations tied on medals share a rank; they are listed by medals handed out. Ranks are among these 35 nations; Serbia's two ranks are the same among all 86 medal-winning nations." then "Squad sports: basketball, football, handball, field hockey, rugby sevens, indoor volleyball and water polo. An athlete with several medals counts once for each." then "The athlete records hold one Kazakhstan medal that the medal table does not."

Use the `finish` and `save` helpers for the title block, footer and export. No legend.
