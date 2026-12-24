# Recreation prompt

Build a horizontal Marimekko (mosaic) chart in Altair with the shared `slipstream` theme and helpers.

**Data.** Read `data/olympics.parquet` and drop exact duplicate rows. Keep season Summer, years 2000 to 2016. Keep rows with a medal and count medals as follows. A team, pair or relay medal counts once: one row per year, event, medal, noc and team. In an individual event, meaning one where at least one medal that year went to a single athlete, every medallist counts, so compatriots tied for the same medal hold one each (three extra medals: United States gold in the 2000 men's 50 m freestyle and bronze in the 2000 women's 100 m freestyle, Jamaica silver in the 2008 women's 100 m). Remove events whose name contains "Mixed" or "Open" (171 medals). An event is a women's event if its name contains "Women"; every other remaining event is a men's event. The overall women's share is women's-event medals divided by all remaining medals over all nations (43.2% of 4,582). For each noc compute: medals; women's medals; share = women's / medals; surplus = women's medals minus the overall women's share times medals. Keep nations with at least 60 medals (19 nations), sorted by share, highest first: Romania, Netherlands, China, Canada, Belarus, United States, Japan, Australia, Russia, Ukraine, Hungary, Spain, Germany, South Korea, Great Britain, France, Brazil, Italy, Cuba. The United States should come to 506 medals, 249 of them women's. RUS is shown as "Russia"; nothing is merged.

**China by sport.** For each sport in which China won medals, take the women's share of that sport's medals over all nations, multiply by China's medals in the sport, and subtract that from China's women's medals. The sum over sports is 46. In judo China's women won 16 of 17.

**Layout.** Plot area 1,120 px wide. One row per nation, stacked top to bottom, thickness 0.31 px per medal, 4 px white gap between rows. The vertical scale is in pixels, has no axis, and leaves 52 px above the first row for headers. The horizontal scale is the share, domain -0.225 to 1.1, with axis labels only at 0%, 25%, 50%, 75%, 100% (13 px), no grid, and the axis title "Share of the nation's medals" centred under the 50% tick, not under the middle of the plot area. The space left of 0 holds names; the space right of 1 holds the surplus column.

**Marks.** In each row: a rectangle from 0 to the share in `pine` at 22% opacity; a rectangle from the share to 1 in `blue` at 14% opacity. Over them, where the share is above the overall women's share, a solid `pine` rectangle from the overall share to the nation's share; where it is below, a `blue` rectangle at 75% opacity from the nation's share to the overall share. A vertical `ink` rule, 2 px, at the overall women's share (43.2%) runs from 14 px above the first row to the bottom of the last.

**Text in rows,** vertically centred on each row:
- Nation name, right-aligned at -0.065, `ink`, 14 px. China is 20 px bold.
- Medal count, right-aligned at -0.012, `slate`, 13 px.
- Women's share as a whole percent, left-aligned at 0.012, `ink`, 13 px. China is 20 px bold.
- Men's share (100 minus the rounded women's share), right-aligned at 0.988, `slate`, 13 px.
- Surplus as a signed whole number with a true minus sign, right-aligned at 1.092, `ink`, 13 px. China is 20 px bold.

**Headers,** centred 14 px above the first row unless stated: "Medals" right-aligned at -0.012, `slate` 13 px; "Women's events" left-aligned at 0, `pine` bold 15 px; "Men's events" right-aligned at 1, `blue` bold 15 px; "Women's" and "surplus" on two lines right-aligned at 1.092, the same right edge as the values below (31 and 14 px above), `slate` 13 px. Centred on the rule, 28 px above the first row, `ink` bold 14 px: "43% of all medals were in women's events".

**Annotations in the China row.** In its solid green block, 0.012 right of the rule, white bold 14 px, two lines 20 px apart: "60 more than" / "a 43% share". In its pale blue part, 0.015 right of China's share, `ink` 14 px, three lines 20 px apart: "46 of the 60 came from beating the" / "all-nation women's share in each sport," / "led by judo: women won 16 of 17 medals".

**Title,** two lines: "Women won 59% of China's Olympic medals," / "though only 43% of medals were in women's events".

**Subtitle,** two lines: "Medals in women's and men's events, Summer Games 2000-2016. Thicker rows mean more medals." / "Solid green: the women's share beyond the 43% for all nations. Solid blue: the gap where it falls short of 43%."

**Note,** three lines above the standard source line: "Nations with at least 60 medals in women's and men's events. A team medal counts once; tied individual medals count separately. Left out: 171 medals in mixed and open events." / "Stops at 2016 because many team medals are missing from the athlete records after that. Totals can differ from official tables where medals were later stripped or reassigned." / "Women's surplus: medals won in women's events minus the number expected if the nation matched the 43.2% overall share."

No legend. Add the title block and footer with `slipstream.finish` and write the files with `slipstream.save`.
