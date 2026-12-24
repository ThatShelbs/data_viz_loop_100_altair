# Recreation prompt

Build one Altair chart with the Slipstream theme from `data/olympics.parquet` and `data/medal_table.parquet`. It shows each Summer Olympics host as a block whose width is entries, whose height is medals per 100 entries and whose area is therefore medals. The block for the previous Games is extended sideways by the host's extra entries and raised or cut by the change in hit rate. One large block pools 15 hosts; 17 small blocks show each host.

## Data
1. Main table: drop exact duplicate rows; keep season Summer; drop sport Art Competitions and year 1906.
2. Team events: for every event name, count gold-medal rows per year and NOC, then take the median of those counts. An event with a median of 2 or more is a team event.
3. Entries: drop rows with no NOC. An entry is a distinct year, event, NOC and unit, where the unit is the athlete `id` in an individual event and the `team` name in a team event. Count entries per year and NOC.
4. Medals: `total` from the medal table, Summer, summed by year and NOC, minus that year and NOC's art medals. Art medals are the rows of the deduplicated main table, before the filters in step 1, with sport Art Competitions and a medal, one row each. In this chart it changes only Finland 1948, from 24 to 20.
5. Hosts and NOC codes: Finland 1952 FIN, Australia 1956 AUS, Italy 1960 ITA, Japan 1964 JPN, Mexico 1968 MEX, West Germany 1972 FRG, Canada 1976 CAN, Soviet Union 1980 URS, United States 1984 USA, South Korea 1988 KOR, Spain 1992 ESP, United States 1996 USA, Australia 2000 AUS, Greece 2004 GRE, China 2008 CHN, Great Britain 2012 GBR, Brazil 2016 BRA. Compare each with the same NOC four years earlier, except United States 1984, which is compared with 1976.
6. For each host, with e0 and m0 the entries and medals before, e1 and m1 at home: hit rate r0 = 100 m0/e0 and r1 = 100 m1/e1. Medals from entries = (e1 - e0) x m0/e0, rounded. Medals from hit rate = m1 - m0 minus that rounded number.
7. The pooled block sums e0, e1, m0 and m1 over the 15 hosts other than 1980 and 1984, then applies the same formulas.
8. Check values: pooled 3,353 to 5,039 entries, 422 to 596 medals, hit rate 12.6 to 11.8, +212 and -38. Finland 170 to 296 entries, 20 to 22 medals, +15 and -13. China 335 to 401, 63 to 100, +12 and +25. United States 1984: 391 to 424, 94 to 174, +8 and +72.

9. Same events and added events, for the 15 hosts: compare event names entered by the host at the previous Games and at home. In names present at both, pool medal-winning entries and entries: 12.4 per 100 before, 13.9 at home. The host's other entries at home number 1,620 and won 7.5 per 100. An entry wins a medal if its first row has one.
10. All 17 hosts pooled: 4,103 to 5,864 entries (+43%), 641 to 965 medals (+51%), hit rate 15.6 to 16.5. Splitting the 15 hosts one by one and summing the unrounded parts gives +174 from entries and 0 from hit rate.

## Layout
A single layered chart 1,400 px wide and 905 px tall in invisible pixel coordinates, origin top left, y downward, both axes hidden. All text is vertically centred on the y given.

**How a block is drawn**, from its left edge x and baseline:
- A white underlay over the whole block, e1 wide and as tall as the higher of r0 and r1, so no gridline shows through the grey or the dashed strip.
- Grey: `slate` at 0.35 opacity, e0 wide, as tall as the lower of r0 and r1.
- Extra entries: solid `blue`, from e0 to e1, same height as the grey.
- If the hit rate rose: a `mint` strip from r0 up to r1 across the full width e1. If it fell: an unfilled strip from r1 up to r0 across the full width e1, outlined in dashed `ink`, 1.2 px, dash 3-2.
- On top, a 1 px `slate` outline around the whole previous-Games rectangle, e0 by r0.

**Large block, upper left.** Left edge x 44, baseline y 332. Width scale: 5,039 entries = 348 px. Height scale: 17 px per medal per 100 entries. A 1 px `slate` baseline runs 6 px past the right edge.
- At x 0: "15 hosts, boycotted Games excluded", 18 px bold `ink`, y 10. "422 medals at the previous Games, 596 at home", 14 px `slate`, y 32. "Block area = medals", 13 px bold `ink`, y 62. "Height = hit rate, medals per 100 entries", 12 px `slate`, y 80.
- Centred in the grey: "Previous Games", 15 px bold `ink`, y 214; "422 medals", 14 px `ink`, y 234.
- Centred in the blue, `white`: "+212", 20 px bold, y 206; "medals from" and "more entries", 13 px, y 228 and 244.
- Right-aligned to the block's right edge, 14 px above its top: "−38 medals: lower hit rate", 13 px bold `ink`.
- Heights, 13 px bold `ink`: "12.6" just left of the previous-Games top, "11.8" just right of the home top. A 12 px `slate` "0" sits left of the baseline.
- Widths, 16 px under the baseline with short ticks: "3,353" and "5,039", 13 px bold `ink`, centred on their edges, and "0" in 12 px `slate` at the left. Below, 36 px under the baseline: "Width = entries (athletes, or teams in team events)", 12 px `slate`.

**Same events and added events, middle left.** At x 0: "Same events: better. Added events: weaker", 16 px bold `ink`, y 398. Then 13 px `slate`: "In events entered at both Games, the hit rate rose from 12.4 to 13.9.", y 420, and "The 1,620 entries in other events at home won only 7.5 per 100.", y 439.

**Small blocks.** All 17 share one scale: 0.33 px per entry and 6 px per medal per 100 entries. Above each, left-aligned: name and year ("Finland 1952"), 14 px bold `ink`, then in 13 px `slate` the medals ("20 → 22 medals") 18 px lower and the entries ("170 → 296 entries") 35 px lower. Below the baseline: "+15 from more entries", 12 px bold `blue`, at 15 px, and "−13 from hit rate", 12 px bold `ink`, at 31 px. Use a true minus sign. Horizontal `mist` gridlines mark the hit rate behind each row, with 11 px `slate` tick labels at the left, and the zero line is `slate`.

**Boycotted Games, lower left.** At x 0: "Excluded: the two boycotted Games", 16 px bold `ink`, y 481; "With rivals absent, the hit rate itself jumped.", 13 px `slate`, y 502. Baseline y 865, gridlines at 0, 10, 20, 30 and 40 from x 44 to 392. Soviet Union 1980 at x 44 and United States 1984 at x 232, names at y 526.

**The other 15 hosts, right.** Sort by medals from hit rate, unrounded, lowest first, and cut into three rows of five. Columns start at x 484 and are 188 px apart; gridlines at 0, 10 and 20 run from x 484 to 1,388. Baselines are at y 223, 532 and 865. In each row the names sit 50 px above the tallest block, or above a height of 21 if that is taller, and the row heading, 16 px bold `ink`, 28 px above the names.
- Row 1, "Hit rate fell, costing 9 to 13 medals": Italy, Finland, United States 1996, Brazil, Greece.
- Row 2, "Hit rate barely moved, worth 4 medals or fewer either way": South Korea, Great Britain, Australia 1956, Japan, Australia 2000.
- Row 3, "Hit rate rose, adding 5 to 25 medals": Canada, Mexico, West Germany, Spain, China.

## Title, subtitle and notes, through `slipstream.finish`
- Title: "Summer Olympic hosts win 41% more medals at home, but they also make 50% more entries"
- Subtitle line 1: "15 Summer Games hosts from 1952 to 2016, at home and at the Games before. The boycotted Games of 1980 and 1984 are excluded from these totals and shown separately."
- Subtitle line 2: "Grey: the previous Games. Blue: medals from extra entries, had the hit rate held. Mint: added by a higher hit rate. Dashed: the part of the grey and blue lost to a lower one."
- Note line 1: "With 1980 and 1984 included, medals rise 51%, entries 43%, and the hit rate climbs from 15.6 to 16.5. Splitting each of the 15 hosts separately and adding up gives +174 medals from entries and 0 from hit rate."
- Note line 2: "An entry is one athlete in an individual event or one team in a team event. Medals count once per event; art competitions are left out. Events are matched by name, so a renamed event counts as another event. The small blocks share one scale."
- Note line 3: "United States 1984 is compared with 1976, because it boycotted 1980. Tokyo 2020 and Paris 2024 are left out because 23% of their athlete rows have no country; a rough repair suggests the hit rate fell in Tokyo and rose in Paris."
- The standard source line follows automatically. Save with `slipstream.save`; the canvas is about 1,456 by 1,114 px, exported at 2x.
