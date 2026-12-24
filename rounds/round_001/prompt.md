# Recreation prompt

Build one Altair chart with the Slipstream theme from `data/olympics.parquet`. It is a diverging stack of numbered tiles: one column per Olympic Games, one tile per medal, the winner's age printed on each tile, adults stacked upward and teenagers stacked downward from a central band that carries the years.

## Data
1. Drop exact duplicate rows. Keep season Summer and sport Swimming, and drop any event whose name contains "Relay", "Open Water" or "Marathon". What remains is individual pool events.
2. Medal rows: sex F with a medal. This gives 703 medals from 1912 to 2024, all with a known age. One row is one tile, so a swimmer with several medals has several tiles.
3. A teenager is a medallist with age below 20; an adult is 20 or over.
4. Per Games, count teenage medals and adult medals. Teenagers' share of medals = teenage medals / all medals x 100.
5. Teenagers' share of swimmers: take all sex F rows from step 1, one per swimmer per Games, drop unknown ages (52 swimmers across all Games), then take the percentage with age below 20.
6. Returning medallists: medals whose winner's `id` appears in any earlier Summer Games in the whole deduplicated table, any sport. 11 of 36 in 1972 and 38 of 42 in 2024.
7. Check values (adult, teenage): 1912 3, 0; 1948 9, 3; 1968 6, 30; 1972 5, 31; 1980 4, 29; 1992 17, 22; 1996 31, 8; 2020 29, 13; 2024 37, 5.

## Layout
Work in invisible layout coordinates with both axes hidden and no gridlines.
- Horizontal: one slot of 38 px for each four-year step from 1912 to 2024, 29 slots numbered 0 to 28. Leave 1916, 1940 and 1944 empty. The horizontal domain runs from -4.7 to 28.5 slots, so there is a left margin of about four slots for row labels. Plot width is about 1,262 px.
- Vertical: one unit is one tile, 14 px. The central band runs from -1 to +1. Adult tiles stack upward from +1 and teenage tiles downward from -1. The domain runs from about -39.6 to 39.6, so the plot is about 1,109 px tall.
- Order: age rises continuously from the bottom of a column to the top. The youngest adult sits just above the band and the oldest adult on top; the oldest teenager sits just below the band and the youngest at the bottom.
- Each tile is a rectangle 0.9 slots wide and 0.9 units tall, centred in its cell, so a thin white gap separates neighbours.

## Marks and colours
- Tiles: `pine` for teenagers, `mint` for adults. No legend. The two Games compared in the title, 1972 and 2024, are the key columns and are drawn at full opacity, adults and teenagers alike; the tiles of every other Games have opacity 0.5.
- Age on each tile: 11 px, centred, `white` on the full-strength pine tiles of 1972 and 2024 and `ink` on every other tile. The text itself is never faded. Keep the text colour separate from the tile colour scale.
- Adult count above each column (0.75 units over the top), 14 px bold `ink`. Teenage count under each column (0.8 units below), 14 px bold `pine`. 1912 shows 0 below.
- Years in the middle of the central band, 13 px bold `ink`; 2020 is written "2020*". The cancelled years 1916, 1940 and 1944 are 12 px regular `slate`, with "no" and "Games" on two 11 px `slate` lines just below, at -1.1 and -2.0.
- Two rows of whole-number percentages, aligned to the columns, at -37.0 and -38.7, with a full-width `mist` rule 1.1 units above the first row. First row 13 px bold `pine`: teenagers' share of medals. Second row 13 px `slate`: teenagers' share of swimmers.

## Left margin labels, left-aligned at -4.7
- "Won by adults", 16 px bold `ink`, at 2.9, with "aged 20 or over", 13 px `slate`, at 1.5.
- "Won by teenagers", 16 px bold `pine`, at -1.5, with "aged 19 or under", 13 px `slate`, at -2.9.
- "Teenagers' % of medals", 13 px bold `pine`, and "Teenagers' % of swimmers", 13 px `slate`, on their rows.

## Annotations
Each has a 16 px bold headline and 13 px `slate` lines below it (first line 1.45 units under the headline, then 1.3 units apart; a second headline line sits 1.4 units under the first), left-aligned at the position given as slot, unit.
- At 13.7, 37, headline in `ink`: "2024: adults win 37 of 42". Lines: "At least 38 of the 42 medals went to women" / "who had been to an earlier Summer Games." / "In 1972 it was 11 of 36."
- At 18, -31.65, headline in `pine`: "1972: teenagers win 31 of 36". Lines: "They were 83% of the swimmers, so" / "they won about their share."
- At 20.7, -16.5, headline in `pine`: on two lines: "1992 to 1996: teenage medals" / "fall from 22 to 8". Lines: "Teenagers were 60% of the 1996 swimmers:" / "they kept qualifying but won far less often."
- Two thin horizontal `slate` leader lines tie notes to their columns: at unit 37 from slot 19.1 to 27.5, joining the 2024 headline to the left edge of the 2024 stack, and at unit -31.65 from slot 15.5 to 17.8, joining the bottom tile of 1972 to its headline.

## Title, subtitle and notes, through `slipstream.finish`
- Title: "In 1972 teenagers won 31 of 36 individual medals in women's swimming. In 2024 they won 5 of 42"
- Subtitle: "Every medal in women's individual pool events at the Olympics, 1912 to 2024. Each tile is one medal; the number is the winner's age."
- Note line 1: "Relays and open water excluded. A swimmer who won several medals has a tile for each. Percentages of swimmers count each entrant once per Games and leave out 52 of unknown age."
- Note line 2: "* Tokyo 2020 was swum in 2021, but the data gives ages for 2020: adding a year would cut its teenage medals from 13 to 7. Returning medallists in 2024 are a minimum, because some athlete IDs changed after 2016."
- The standard source line follows automatically. Save with `slipstream.save`; the canvas is about 1,320 by 1,280 px, exported at 2x.
