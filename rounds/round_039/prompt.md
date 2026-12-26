Recreate a row of four 10 by 10 waffle grids in Altair, using the Slipstream theme and helpers.

Data. Read the main olympics table. Keep years 1948 to 2016, both seasons, and drop the sport Art Competitions. Find individual events: among medal rows, count distinct athletes for each event, year, medal and nation, take the median of those counts per event, and keep events whose median is exactly 1. Set each row's result to Gold, Silver, Bronze or No medal (null medal). Keep one row per athlete, event and year, taking the best result. Within each athlete and event, in year order, pair each entry with the result of the next entry (whatever the gap). Drop entries with no next entry. This gives 37,134 pairs. Cross-tabulate previous result by next result and convert each row to shares.

Other figures. Medal chance = 1 minus the share with no medal: 46%, 35%, 28%, 8% for previous gold, silver, bronze, none. All medallists pooled: 36%. For the same-event comparison, compute within each event the share winning a medal next for previous medallists and for others, keep events with both, and average each with weights equal to the number of returning medallists: 36% and 10%. Share of next-time medals won by previous non-medallists: 59%. Bronze chance divided by no-medal chance: 3.7.

Canvas. Plot area 1,180 wide by 540 tall, y pointing down, no axes, both scales in pixel units. Four grids with left edges at x = 0, 292, 584 and 930, top at y = 112. Each grid is 10 by 10 squares, 22 px wide on a 25 px pitch, no stroke. Allocate the 100 squares in two steps. First, medal versus no medal: the medal squares equal the medal chance rounded to a whole percent (46, 35, 28, 8) and the rest are no medal (54, 65, 72, 92). Second, split the medal squares among gold, silver and bronze in proportion to their counts, by largest remainder. This gives gold, silver, bronze squares of 22, 14, 10; 13, 12, 10; 9, 10, 9; and 2, 3, 3. Fill from the bottom row upwards, left to right, in the order gold, silver, bronze, no medal.

Colours. Next result: gold = ink, silver = blue, bronze = sky, no medal = mist. No legend. A dashed slate vertical rule (1.5 wide, dash 3 and 4) at x = 881 from y = 4 to 450 sets the fourth grid apart.

Text above each grid, left aligned at its left edge: at y = 18, 17 px bold ink, "Won gold", "Won silver", "Won bronze", "Won no medal"; at y = 38, 13 px slate, "1,636 returns", "1,496 returns", "1,511 returns", "32,491 returns"; at y = 88, 40 px bold, "46%", "35%", "28%" in blue and "8%" in ink; beside it (92 px to the right, 68 for the last), 13 px slate, "won a medal next time".

Text below each grid, four rows 22 px apart starting at y = 386, each with a 14 px square in its colour and 14 px text 22 px to the right of the grid edge: "Gold 22%", "Silver 13%", "Bronze 10%", "No medal 54%"; "Gold 13%", "Silver 12%", "Bronze 10%", "No medal 65%"; "Gold 10%", "Silver 10%", "Bronze 9%", "No medal 72%"; "Gold 2%", "Silver 3%", "Bronze 3%", "No medal 92%". The no-medal rows are slate, the others ink.

Annotation at x = 0. At y = 492, 15 px bold ink: "Even bronze medallists go on to a medal 3.7 times as often as those who had missed the podium". At y = 514 and 534, 14 px slate: "Compared inside the same events, the gap holds: 36% of returning medallists won another, against 10% of the rest." and "Yet the rest are so many that they still won 59% of all the medals that returning athletes took."

Title, two lines: "Olympic medallists who come back win another medal 36% of the time;" and "for everyone else who returns, it is 8%".

Subtitle, two lines: "What athletes won the next time they entered the same individual event, by what they won the time before. Olympic Games, 1948-2016." and "Each grid shows 100 returning athletes; one square is one in every hundred."

Note, three lines above the standard footer: "37,134 returns by 19,740 athletes in 342 individual events, Summer and Winter. Pairs, relays, team events and Art Competitions are excluded." then "An athlete counts once for each event and each return. Events must keep the same name in the data. The next entry is usually, not always, four years later." then "Only athletes who came back are counted, and medallists come back more often. Percentages are rounded, so a medal colour can be one square off its label."

Use the finish helper for the title block and footer and the save helper for the files.
