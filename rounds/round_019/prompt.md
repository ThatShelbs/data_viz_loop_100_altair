Recreate a butterfly chart (back-to-back horizontal bars) comparing the medal strength missing from the 1980 and 1984 Summer Olympics.

**Data.** Use the main olympics table, Summer rows for 1976, 1980, 1984 and 1988. For each year, list the NOCs with at least one row. Keep only sports that appear in all four years (23 sports; tennis, table tennis and synchronized swimming drop out). Take medal rows from 1976 and 1988 and keep one row per year, event, NOC and medal colour, so a team medal counts once: 1,317 medals. Mark a medal "Moscow" if its NOC has no rows in 1980, and "Los Angeles" if its NOC has no rows in 1984. Iran is marked both. For each sport compute the medal count and the share marked Moscow and Los Angeles, and do the same over all sports (31% and 47%). Do not merge any NOCs. Sort sports by the Los Angeles share minus the Moscow share, descending, ties by medal count descending. Canoeing is first and archery last.

**Layout.** One panel about 1,094 px wide and 794 px tall on white, no axes, gridlines or legend. A central column 184 px wide holds the sport names, centred. Bars start at its edges: Moscow bars grow left, Los Angeles bars grow right, both from zero at 500 px per 100%. An "All sports" row sits on top with bars 34 px tall. After a gap, the 23 sport rows follow at a pitch of 29 px with bars 19 px tall. A thin slate vertical rule marks zero on each side, broken between the total row and the sport rows.

**Colour.** Moscow is ink, Los Angeles is blue. In every row the longer bar is at full opacity and the shorter at 30% opacity. That includes the total row, where Moscow is pale.

**Labels.** Every bar has its whole-number percentage just beyond its outer end, 13 px: bold in the side's colour for the longer bar, regular slate for the shorter. The two totals are 26 px bold in ink and blue. Sport names are 13 px ink; "All sports" is 17 px bold. Rename Athletics to "Track and field" and Hockey to "Field hockey"; write "Modern pentathlon" and "Water polo". At the far right edge, a right-aligned slate 12 px column headed "Medals counted" gives each sport's medal count.

**Side headings**, above the total row and aligned to the inner edge of each side. Left, right-aligned: "Missing from Moscow 1980" (17 px bold ink), and under it "80 nations came; the United States led the boycott" (13 px slate). Right, left-aligned: "Missing from Los Angeles 1984" (17 px bold blue), and under it "140 nations came; the Soviet Union led the boycott" (13 px slate).

**Title**, two lines: "The smaller Olympic boycott hurt more: nations missing in 1984" / "normally won 47% of medals, those missing in 1980, 31%"

**Subtitle**, two lines: "Share of medals at the 1976 and 1988 Summer Games, just before and after the boycotts, won by nations that sent no athletes in 1980 or in 1984." / "The boycott that cost each sport more is in solid colour. Sorted by the gap between the two."

**Notes**, three lines above the standard footer: "The order holds at either Games: 51% against 30% of 1976 medals, 44% against 32% of 1988 medals. A team medal counts once." / "Absent means no athletes entered, whatever the reason. China, absent in 1980, did not compete in 1976. Cuba skipped 1988 and most African nations skipped 1976, so their strength is understated." / "West and East Germany are counted separately. Only sports held at all four Games, 1976-1988, are included, so tennis, table tennis and synchronized swimming are left out."

Use the slipstream theme, `finish` for the title block and footer, and `save` for output.
