Build a four-panel stepped area chart in Altair with the Slipstream theme, helpers and colour tokens.

**Data.** Read sex, year, season, sport and event from `data/olympics.parquet`, drop duplicate rows and drop 1906. Keep individual races whose name, after removing the leading sport name, the "Men's " or "Women's " prefix and the ", Men" or ", Women" suffix, is exactly a number plus unit. Names before and after 2018 differ, so handle both.

- Running: Athletics, Summer; "N metres" exactly, plus "Marathon" as 42,195 m.
- Pool swimming: Swimming, Summer; "N metres Freestyle" exactly. This leaves out the 10 km open-water race (2008 onward, both sexes).
- Cross-country skiing: Cross Country Skiing, Winter; "N kilometres", optionally followed by "(Classical)" or "(Freestyle)".
- Speed skating: Speed Skating, Winter; "N metres" exactly.

The men's longest race is fixed at the marathon, 1,500 m (the longest pool race since 1908), 50 km and 10,000 m. Each panel starts the first year men raced it (1896, 1908, 1924, 1924). For each Games of that season from then on, take the longest women's distance (0 if none) and divide by the men's longest, times 100. Merge consecutive Games with the same value into steps. Hold every last step to 2030. Wait = first year women raced the men's longest distance minus the start year; for speed skating, which has none, use 2026 minus 1924.

**Layout.** Four panels stacked in the order above, each 900 px wide and 128 px high, 26 px apart. Shared x scale 1896 to 2030, linear, no vertical grid; year labels every 20 years from 1900 to 2020 with slate ticks under the bottom panel only, 13 px. Each y axis runs 0 to 100 with gridlines and labels at 0%, 50% and 100%, 12 px, no title.

**Marks.** First a blue area at 13% opacity filling 0 to 100 from the panel's start year to 2030. In the skiing panel only, put a white rectangle under the blue area, from 1984 to 1992 and from 48 to 52 on the y scale, so the 50% gridline stops at 1984 and does not run behind the "20 km" label. Over the blue area, a solid pine area with step-after interpolation showing the women's share.

**Text in each panel.**
- Bold blue, 13 px, just inside the top-left corner of the pale area: "Men race the marathon from 1896", "Men race the 1,500 m from 1908", "Men race the 50 km from 1924", "Men race the 10,000 m from 1924".
- Bold pine, 13 px, just above the left end of each step below 100%, the distance: running 800 m, 100 m, 200 m, 800 m, 1,500 m; swimming 100 m, 300 m, 400 m, 800 m; skiing 10 km, 20 km, 30 km; skating 3,000 m, 5,000 m. For steps shorter than six years (the 1928 800 m, the 1920 300 m) right-align the label to the right end of the step instead.
- Bold 13 px near the top at the step to 100%: "Women: 1984" in white just inside the green; "Women: 2020" and "Women: 2026" in pine, right-aligned just left of the green.
- Left of the axis, right-aligned 60 px left of the plot: panel name in bold ink 15 px at the top ("Running", "Pool swimming", "Cross-country skiing", "Speed skating"), and 21 px below it in slate 12 px "Men's longest: marathon", "Men's longest: 1,500 m", "Men's longest: 50 km", "Men's longest: 10,000 m". Pool swimming has a third line, 17 px lower in the same style: "Freestyle, since 1908".
- 18 px right of the plot, left-aligned at mid-height: "88 years", "112 years", "102 years", "102 years" in bold ink 26 px, and 26 px below in slate 13 px "behind the men" for the first three and "and still waiting" for speed skating.

**Title (two lines):** "Women waited 88 to 112 years to race the longest distance" / "in Olympic running, pool swimming and skiing"

**Subtitle (two lines):** "Green: women's longest individual race of the kind named at left, at each Games, as a share of the men's longest. Pale blue: the part closed to them." / "In 1980 women could run no farther than 1,500 m, 4% of a marathon. Women speed skaters still have no 10,000 m."

**Note (three lines), above the standard footer:** "Each step holds until the next Games, across cancelled ones. The 1906 Games are left out. Running is flat races and the marathon. Skiing is cross-country, whatever the technique." / "Pool swimming is freestyle, from the first 1,500 m in 1908; in 1900 men swam up to 4,000 m. It leaves out the 10 km open-water swim, which women have raced since it began in 2008, as men have." / "Relays, walks, hurdles, steeplechase, pursuits and skiathlons are also left out."

Use `slipstream.finish` for title, subtitle and note, and `slipstream.save` to write the files.
