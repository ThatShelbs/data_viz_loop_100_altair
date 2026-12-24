# Recreation prompt

Build a trellis of ten pies, two rows by five columns, with pie area proportional to the number of competitors. Use Altair, the Slipstream theme and `slipstream.finish` / `slipstream.save`.

## Data

Read `data/olympics.parquet`. Keep season Summer and years 1912 to 1948. Join continent from `data/reference/noc.csv` on `noc` (read as text). For each Games compute, on distinct `id`:

- artists = people with at least one row where sport is "Art Competitions"
- competitors = all distinct people
- athletes = competitors minus artists (people who entered both count as artists)
- share = artists / competitors

Do this twice: for everyone, and for rows whose continent is Europe. Draw 1924, 1928, 1932, 1936 and 1948; 1912 and 1920 are used only in the note. Also count distinct United States (USA) artists in 1928 and 1932 (45 and 193).

Expected, everyone, artists / athletes: 189 / 3,067; 370 / 2,877; 588 / 1,334; 527 / 3,957; 330 / 4,072. Europe: 182 / 2,420; 323 / 2,255; 338 / 597; 401 / 2,873; 293 / 2,553.

## Layout

One layered chart, 1,300 px wide and 818 px tall, in pixel coordinates with y running down and both axes hidden. Five columns of 260 px, pies centred in each column (x = 130, 390, 650, 910, 1,170). Top row "all" pies are centred at y = 192, bottom row "Europe" pies at y = 628. Radius = 120 px times the square root of (competitors / 4,484), where 4,484 is the Berlin 1936 total; the same scale serves both rows.

Behind everything, a `cloud` rectangle fills the 1932 column from x = 520 to 780 and y = 32 to 818.

## Pies

Arc marks with a white stroke of 1.5 px. The artists' slice starts at 12 o'clock and runs clockwise through 360 degrees times the share; the athletes' slice fills the rest. Artists are `blue`, athletes are `slate`. Opacity in the 1932 column: artists 1, athletes 0.4. In the other columns: artists 0.55, athletes 0.22. No legend.

## Text

Above each pie in both rows, centred, bold 15 px `ink`, at y = 50 (top row) and y = 508 (bottom row): "Paris 1924", "Amsterdam 1928", "Los Angeles 1932", "Berlin 1936", "London 1948".

Under each pie, three centred lines, at 146, 173 and 192 px below the pie centre in the top row and 128, 155 and 174 px below it in the bottom row:

1. The share as a whole percent, bold: 32 px `blue` for 1932, 22 px `slate` for the others. Round from the exact share, not from a rounded one. Top row: 6%, 11%, 31%, 12%, 7%. Bottom row: 7%, 13%, 36%, 12%, 10%.
2. The number of artists, bold 14 px, `blue` for 1932 and `slate` for the others, for example "588 artists".
3. The number of athletes, regular 14 px `slate`, for example "1,334 athletes".

Left-aligned row headings, bold 17 px `ink`, at x = 0: "All competitors" at y = 12 and "Competitors from Europe only" at y = 434.

Left-aligned explanations, regular 14 px `slate`:

- At x = 144, y = 12, on the same line as the first heading: "In 1932 Europe sent far fewer athletes, and the host, the United States, entered 193 artists, up from 45 in 1928"
- At x = 0, y = 457: "From 1928 to 1932 the pie shrank but the blue slice did not:"
- At x = 0, y = 476: "74% fewer athletes, 15 more artists"

Title: "At the 1932 Olympics, 31% of competitors were artists"

Subtitle, two lines:

- "Medals were once given for painting, sculpture, architecture, music and literature. Summer Games, 1924-1948."
- "Pie area is the number of people who competed; the blue slice is those who entered the art contests."

Note, three lines, followed by the standard source line from `finish`:

- "Each person counts once per Games. The 5 people who entered both art and sport at one Games count as artists."
- "Art contests ran from 1912 to 1948. Not drawn: 1912 (33 artists, 1%) and 1920 (11 artists, under 1%)."
- "Europe follows the Olympic associations, so it includes Turkey. The data does not record whether artists travelled to the Games."
