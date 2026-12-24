Recreate a two-panel stacked column chart with Altair and the helpers in src/slipstream.py (enable, finish, save).

**Data.** From data/medal_table.parquet keep Summer rows for 1968 to 2024 in steps of four years. Drop 1980 and 1984 from the columns but keep their slots on the x axis. Use the `total` column. Left group, in stacking order from the bottom: URS, EUN, AIN, RUS, ROC, UKR, BLR, KAZ, UZB, AZE, GEO, ARM, MDA, LTU, EST, LAT, KGZ, TJK, TKM. Right group, from the bottom: FRG, GER, GDR. In each year, stack one tile per country code with the cumulative sum of `total`.

**Entries.** From data/olympics.parquet keep Summer 1988 and 2016 rows with a known noc, take distinct year, noc and event, and count them per group and year (left 221 and 870, right 351 and 217). Medals per 100 entries is 100 times the group's medals divided by its entries (left 59.7 and 16.2, right 40.5 and 19.4). Percent changes compare 2016 with 1988, from unrounded values (entries +294% and -38%; medals per 100 entries -73% and -52%).

**Layout.** Two panels side by side, each 620 wide by 500 tall, 46 apart. x is the year as an ordinal band (inner padding 0.14, outer 0.1), horizontal labels at 13 px, no title. y runs from 0 to 200 in both panels, with mist gridlines and labels at 0, 50, 100 and 150; the axis title "Medals won" appears on the left panel only.

**Marks.** Bars with a white 1.2 px stroke, so every country is a visible tile. Colours: URS, EUN and GDR in ink; RUS, ROC, FRG and GER in blue; the other 14 Soviet successor states in sky. AIN (2024 only, at the foot of the column) is the exception: a white tile with a 1.5 px slate outline at full opacity. Columns for 1988 and 2016 have full opacity, all others 0.3. A white copy of the bars lies underneath so gridlines do not show through. Above every column is its total, 6 px up: 24 px bold ink for 1988 and 2016, 13 px slate for the others, with no halo. Where a gridline runs through the digits (150 at 2008 and 2016 on the left; 150 at 1988 and 50 at 2012 and 2016 on the right), a fully opaque white horizontal tick, 4 px thick and one column step plus 6 px wide (about 47 px), centred on the column and drawn under the number, clears one clean gap. All other gridlines stay whole, including 100 above the 1968 total on the left and 50 above the 2008 total on the right. In the gap for 1980 and 1984, centred between the two slots just above the baseline, is one 12 px slate label: "boycotts".

**Panel titles** (19 px bold ink, with 14 px slate subtitle, left-aligned to the plot):
- Left: "One country became 15"; "Soviet Union, then its 15 successor states added together".
- Right: "Two countries became one"; "East and West Germany added together, then united Germany".

**Colour key.** At the top of each plot, 8 px down, a row of small squares (size 170), each followed by 14 px ink text.
- Left: ink "Soviet Union (1992: Unified Team)" at x 0, blue "Russia" at x 262, sky "The other 14 states, one tile each" at x 344. Below the last one, at x 344 and 31 px down, a white square with a 1.5 px slate outline: "Neutral athletes, 2024 only".
- Right: ink "East Germany" at x 0, blue "West Germany, then united Germany" at x 124.

**Annotations.** 14 px, left-aligned, line height 19: a bold ink heading 46 px from the top of the plot and slate text from 66 px.
- Left panel at x 0: "More chances, fewer medals from each", then "Country entries in events rose 294%, from 221 in" / "1988 to 870 in 2016. Medals per 100 entries" / "fell 73%, from 59.7 to 16.2."
- Right panel at x 290: "Fewer chances, fewer medals from each", then "Country entries in events fell 38%, from 351 in" / "1988 to 217 in 2016. Medals per 100 entries" / "fell 52%, from 40.5 to 19.4."

**Title:** "The Soviet Union broke up and kept its medal haul; Germany united and lost 70% of its"

**Subtitle:** "Medals won at each Summer Games, 1968-2024. Strong colour compares 1988, the last Games before both changes, with 2016."

**Notes, one line each, above the standard source line:**
- "There were more medals to win in 2016 (972) than in 1988 (739). As a share of all medals, the Soviet group went from 17.9% to 14.5%, Germany from 19.2% to 4.3%."
- "1980 and 1984 are left out: West Germany missed the first, the Soviet Union and East Germany the second. In 1992 the Baltic states already competed separately."
- "Russia competed as ROC in 2020. Russia and Belarus had no teams in 2024; the outlined tile at the foot of that column is the 5 medals won by their Individual Neutral Athletes. An entry is one country in one event, whatever the number of athletes."
