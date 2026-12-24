# Recreation prompt

Build a grid of tiny podium pictograms in Altair, using the Slipstream theme and helpers. Rows are events, columns are Summer Games.

## Data

Read the main table (Parquet) and drop exact duplicate rows. Keep Summer, year 1948 or later, excluding Art Competitions. For the grid keep Swimming and Diving, individual events only (no relays, no synchronised diving). Match names across the 2018 change by removing the "Men's"/"Women's" wording, treating "Marathon Swimming 10 kilometres" and "Swimming 10 kilometres Open Water" as one event.

- Podium: the medal rows of one event, sex and year. **Swept**: at least three medallists, all from one NOC. **Two**: not swept, and the NOC with most medallists has two. **None**: every medallist from a different NOC.
- Entry limit per Games: the largest number of distinct athletes any NOC has in one event and sex. It is 3 for 1948-1956 and 1964-1980, and 2 for 1960 and 1984-2024.
- Count podiums and sweeps for the three-entry Games (166 and 34), split into 1948-1956 (41 and 9) and 1964-1980 (125 and 25), for 1960 and for 1984 onward, and sweeps by nation. Repeat the three-entry count without 1980.
- Track and field sweeps since 1984: Athletics events with at least three medallists, all from one NOC, leaving out team events (18).

## Layout

One layered chart in pixel coordinates, x to the right and y down, no axes, 1,210 wide by about 1,246 tall. The first 150 px hold row labels. Then 20 columns of 53 px, one per Games from 1948 to 2024 in time order. Each row is 29 px high. The men's block starts at y = 186 and the women's block starts 40 px below the end of the men's.

Rows, top to bottom in each block: 50 m freestyle, 100 m freestyle, 200 m freestyle, 400 m freestyle, 800 m freestyle, 1,500 m freestyle, 100 m backstroke, 200 m backstroke, 100 m breaststroke, 200 m breaststroke, 100 m butterfly, 200 m butterfly, 200 m medley, 400 m medley, 10 km open water, Springboard diving, Platform diving. Labels are right-aligned at x = 140, size 12, slate.

## Podium glyph

Three rectangles standing on a shared base 3 px above the bottom of the row, each 13 px wide on a 14 px pitch, centred in the column. Left is silver at 70% of 22 px, centre is gold at 22 px, right is bronze at 45% of 22 px. Draw a step only if that medal was awarded. Leave the cell blank if the event was not held.

- Swept: all steps in blue (men) or pine (women), full opacity.
- Two: the steps held by that nation in blue or pine at 40% opacity; the remaining step as below.
- Otherwise: slate at 22% opacity.

## Bands, headings and key

Behind everything, mist rectangles at 55% opacity cover the 1960 column and the columns 1984-2024, from y = 44 to just below the last row.

- Key at the very top (y = 14), glyphs in ink at x = 0, 330 and 640, with size 13 slate text 52 px to the right of each: "One nation took all three medals"; "One nation took two of the three" (silver and gold filled at 40%); "No nation took more than one".
- Three two-line headings, bold 17, lines at y = 62 and y = 83, each starting 12 px into the first column of its block: "Three entries" / "9 of 41 swept" at 1948, "Three entries" / "25 of 125 swept" at 1964, and "Two entries" / "0 of 342 swept" at 1984.
- At y = 110, the year over each column, bold 13. At y = 128, slate 13: "Entries allowed per nation" at the left and 3 or 2 over each column. At y = 146, bold 13: "Podiums swept" at the left and the counts 3, 2, 4, 0, 4, 5, 2, 6, 8, then zeros.
- "Men" in blue and "Women" in pine, bold 17, at x = 0, 6 px above the top of each block.
- Under the 1960 column, 20 px below the last row, left-aligned to the column, bold 14: "1960: cut to two for one Games, 0 of 15 swept".

## Text

Title, two lines: "Olympic pool sweeps ended by rule: 34 when nations could enter three," / "none when limited to two"

Subtitle, three lines: "Every individual swimming and diving podium at the Summer Games, 1948-2024. Each small podium is one event; a blank means it was not held." / "On every podium the centre step is gold, the left step silver and the right step bronze." / "White columns: a nation could enter three athletes per event, and 34 of 166 podiums were swept (9 + 25). Grey columns: only two could enter, so a sweep is impossible."

Notes, three lines: "Sweeps: United States 22, East Germany 7, Soviet Union 3, Australia 2. Of these, 8 came at the boycotted 1980 Games; without them the count is 26 of 140." / "Track and field, where nations can still enter three, has had 18 sweeps since 1984." / "Entry limits are read from the data: the most athletes any nation had in one event. Relays and synchronised diving are left out. In a tie, a step can be shared or missing."

The standard source footer follows from the finish helper.
