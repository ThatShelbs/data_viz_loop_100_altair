# Recreation prompt

Build a wall calendar in Altair: three month pages side by side (July, August, September 2024) that show the days the Paris Olympics really used and the extra days it would have needed at the 1932 pace. Use the theme and helpers in `src/slipstream.py`.

## Data

Read `data/editions.parquet` and `data/olympics.parquet`. Keep Summer editions from 1932 on that have an opening ceremony date, without the 1956 Stockholm row: 22 Games. For each:

- days = closing ceremony minus opening ceremony, plus 1.
- events = `medal_events` minus the number of distinct event names in the main table for that `games` in the sports Art Competitions, Alpinism and Aeronautics.
- per day = events / days. Needed days = events / the 1932 per-day value.

Check values: 1932 has 117 events in 16 days (7.3 a day); 2024 has 329 in 17 days (19.4 a day) and needs 45 days. Needed days are 24 for 1968, 32 for 1988, 41 for 2000 and 46 for 2020, the highest of all 22 Games. Those four Games lasted 16 or 17 days. Days range from 15 to 18. At the 1936 rate, 2024 needs 41.

The real Games run from the 2024 `opening_ceremony` date, July 26, to the `closing_ceremony` date, August 11: 17 days. The extra days are the next 28, August 12 to September 8.

## Layout

Plot area 1,188 by 520 px, no axes; coordinates are pixels with y pointing down, x domain 0 to 1188, y domain from -76 at the top to 444 at the bottom. One day is a 52 px pitch: a rounded rectangle of 48 by 48 px, corner radius 4. Weeks start on Monday, seven columns per page, and the first of the month sits in its true weekday column. Pages start at x = 0, 412 and 824. The first week row starts at y = 0. July and August have five rows, September six.

Each cell has its date number centred, 17 px. Three looks:

- Real Games days: solid `blue`, bold `white` number.
- Extra days: `sky` at 50% opacity, bold `ink` number.
- All other days of the three months: `cloud`, regular `slate` number.

Blank positions before the first and after the last day are left empty.

## Text on the chart

- Month names at the left edge of each page, y = -56, bold `ink` 20 px: "July 2024", "August 2024", "September 2024".
- Weekday names centred over each column, y = -18, `slate` 12 px: "Mon" "Tue" "Wed" "Thu" "Fri" "Sat" "Sun".
- Under the pages, three text blocks aligned with the left edge of each page. Headings are vertically centred at y = 358, bold 21 px. Body text starts at y = 380, `slate` 15 px, line height 22.
  1. A 20 px `blue` swatch with corner radius 3, then 30 px from the page edge the heading in `blue`: "The real Games: 17 days". Body, three lines: "July 26 to August 11, 2024." / "329 medal events," / "19.4 a day on average".
  2. The same swatch in `sky` at 50%, heading in `ink`: "At the 1932 pace: 28 more days". Body: "Closing on September 8." / "Los Angeles 1932 decided 117 events" / "in 16 days, or 7.3 a day".
  3. No swatch, heading in `ink` at the page edge: "A long rise, peaking at Tokyo 2020". Body: "Days needed at the 1932 pace, not 16 or 17:" / "Mexico City 1968: 24. Seoul 1988: 32." / "Sydney 2000: 41. Tokyo 2020: 46".

The swatches are the only legend.

## Title, subtitle, footer (through `finish`)

Title: "At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17"

Subtitle, two lines: "Since 1932 the Summer Games have grown from 117 medal events to 329, but by only one day. The rest was squeezed in." / "The calendar shows the days Paris really used, and the days it would have needed at the 1932 number of medal events per day."

Note, two lines: "Days run from opening to closing ceremony, both included. All 22 Summer Games from 1932 to 2024 lasted 15 to 18 days. At the 1936 pace, Paris would have needed 41." / "Art competitions and the alpinism and aeronautics prizes are not counted as events. Some sports, such as football, can start before the opening ceremony." The standard source line follows.

Save with `save`.
