# Recreation prompt

Build a connected scatterplot of the Summer Olympics on a plane of men competing against women competing, using Altair and `src/slipstream.py` (call `enable`, `finish`, `save`).

**Data.** Read `data/olympics.parquet`. Keep season Summer and drop the sport Art Competitions. For each year count distinct `id` by `sex`, filling missing with 0. This gives 31 points, 1896 to 2024, including 1906; 1956 includes the Stockholm equestrian rows. Women's share = women / (men + women). Key values: 1996 has 6,822 men and 3,517 women; 2024 has 5,625 men and 5,211 women. Fewer men = 1,197; more women = 1,694. Gap = men minus women: 3,305 in 1996, 414 in 2024. Men's part = 1,197 / (3,305 - 414) = 41%; women's part = 59%. Repeat the men's part with starting years 1992, 2000 and 2004 for the note, and once from 1996 to 2020: 709 fewer men / 2,613 closed = 27%. From 2020 to 2024 men fell by 488. Boxing athletes, distinct ids: 355 men and 0 women in 1996; 124 and 124 in 2024.

**Plane.** One panel, 1,106 by 840 px, 0.14 px per athlete on both axes so that parity is at 45 degrees. x is men, linear, 0 to 7,900, ticks every 1,000 to 7,000, title "Men competing". y is women, linear, 0 to 6,000, ticks every 1,000, title "Women competing". Tick labels size 13 with thousands separators. Mist gridlines on both axes. No legend.

**Marks, back to front.**
0. White rectangle, fully opaque, no outline, from (10, 4,010) to (2,990, 5,990). It hides the gridlines inside those six grid cells, so none runs through the upper-left text block; the gridlines around it stay visible.
1. Dashed slate rule, 1.5 px, dash 6-5, from (0, 0) to (6000, 6000). Label "Equal numbers of men and women", slate, size 14, rotated to run up along the line (angle 315), centred at (2690, 2890), just above it.
2. Path in year order from 1896 to 1996: slate, 45% opacity, 2.5 px, round joins.
3. Horizontal rule from the 1996 point left to x = 5,625 at y = 3,517: blue, 7 px. Vertical rule from there up to the 2024 point: pine, 7 px.
4. Path from 1996 to 2024: ink, 4 px, round joins.
5. Dots: slate, area 45, for Games before 1996; ink, area 70, for those between 1996 and 2024; ink, area 260, for 1996 and 2024.

**Labels.**
- Blue bold 18, centred 170 athletes below the blue rule: "1,197 fewer men".
- Pine bold 18, right-aligned 90 athletes left of the pine rule, two lines at y = 4,330 and 4,170: "1,694" and "more women".
- Right of the 1996 dot, starting 130 athletes to its right: "1996" in ink bold 20, and below it "34% women" in slate 14.
- 2024 is labelled on the far side of the parity line, right-aligned at x = 4,920: "2024" in ink bold 20 and "48% women" in slate 14 below, 75 athletes above and below y = 5,211. A 1 px slate leader runs from x = 4,960 to just left of the dot.
- Year labels in slate 13 next to the dots for 1896, 1932 and 1956 (above), 1924, 1972, 1984, 1988, 1992, 2000, 2004, 2008, 2016 and 2020 (right), 1936, 1976 and 2012 (below), and 1980 (left).
- Upper-left text block, left-aligned at x = 250. "The gap shrank from 3,305 to 414." in ink bold 18 at y = 5,560. "Fewer men account for 41% of that," and "more women for 59%." in ink 15 at y = 5,370 and 5,220. "Boxing shows the swap: 355 men and no women" and "in 1996, 124 men and 124 women in 2024." in slate 15 at y = 4,850 and 4,700.

**Title,** one line: "Since 1996, 41% of the closing Olympic gender gap came from fewer men".

**Subtitle:** "Men and women competing at each Summer Games, 1896-2024. Each dot is one Games, joined in order."

**Note,** four lines above the standard source line:
"Athletes counted once per Games; art competitions excluded. 1906 Intercalated Games and 1956 equestrian events in Stockholm included."
"The men's and women's shares split the change in the gap (men minus women) between 1996 and 2024. 1996 was the peak for men."
"The result depends on both the start and the end. Counting to 2024, men's share is 29% from 1992, 45% from 2000 and 41% from 2004."
"Stopping at 2020, it is 27% from 1996: 488 of the 1,197 fewer men come from 2024 alone."
