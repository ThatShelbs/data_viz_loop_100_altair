Build a ridgeline plot with Altair and `src/slipstream.py`.

**Data.** From `data/olympics.parquet` keep sport Gymnastics, sex F, years 1952 to 2024. In every year drop events whose name starts with "Rhythmic" or "Trampolin": before 2018 these are "Rhythmic Gymnastics Women's ..." (from 1984) and "Trampolining Women's Individual" (from 2000), in 2020 and 2024 "Rhythmic Gymnastics ..., Women" and "Trampolining Individual, Women". What remains is artistic gymnastics only. Keep one row per athlete id and Games. Count and drop rows with no age (8), leaving 1,797 (for example 65 in 1984, 105 in 1996, 98 in 2016). For each Games compute the number of gymnasts, the median age, the share aged 15 or younger, the share aged 20 or older, and the median among those aged 16 or more. For each Games also compute the share of gymnasts at each whole age, from one year below the youngest to one year above the oldest (zero at both ends), and interpolate it with a monotone cubic (PCHIP) every 0.25 years.

**Layout.** One layered plot, 1,040 px wide. The horizontal scale is age, 0 to 49, with ticks every 5 from 0 to 45, title "Age at the Games (years)", and mist gridlines visible only from 10 to 30. The vertical scale is in pixels, increasing downward, with no axis: the 1952 baseline is at 100 px, each later Games is 62 px lower (19 rows), and the plot ends 34 px below the 2024 baseline. Ridge height is share times 310 px.

**Ridges.** Draw oldest first so later ones overlap. Each has an opaque white area and a white line 7 px wide along its top edge, which leaves a clear white gap between a ridge and the one behind it. Then comes a pine area at 25% opacity (55% for 1964, 1980 and 2024), then an ink area at 50% opacity (90% for the key years) for ages up to 15.5, replacing the pine there, only in Games with at least one gymnast aged 15 or younger. Finish with a pine outline, 1.2 px (2 px for the three key years).

**Medians.** An ink dot with a white 1.5 px outline sits on each baseline at the median age (size 60, or 190 for the key years), joined in time order by an ink dashed line, 1.5 px, dash 3-3.

**Row labels.** 9 px above each baseline: the year left-aligned at age 0.4 and the median right-aligned at age 7.2, slate 13 px. For key years use bold ink, 16 px for the year and 18 px for the median. Column headings, slate 12 px, 46 px above the first baseline: "Games" and "Median age".

**Ridge key.** An ink vertical rule at age 40, 31 px tall, ending 30 px above the first baseline. To its right at age 40.4, slate 12 px, two lines 54 and 38 px above the first baseline: "Ridge height:" and "10% of gymnasts".

**Annotations.** Left-aligned at age 35.3, bold 16 px heading 28 px above the named baseline, slate 13 px body starting 20 px below the heading, 18 px line spacing.
- 1964, pine: "1964: median 21"; "65% were 20 or older".
- 1980, ink: "1980: median 16"; "48% were 15 or younger (black area)".
- 2000, ink: "Losing the youngest is only part of it"; "Leave out everyone under 16 and the median" / "still rises, from 18 in 1980 to 21 in 2024."
- 2024, pine: "2024: median 21"; "63% were 20 or older".

**Title,** two lines: "Women's Olympic gymnastics got five years younger from 1964 to 1980," / "and by 2024 was five years older again".

**Subtitle,** two lines: "Ages of women in artistic gymnastics at each Summer Games, 1952-2024. Taller ridge = more gymnasts of that age." / "Dots mark the median age. Grey and black areas are gymnasts aged 15 or younger."

**Note,** three lines above the standard footer: "1,797 entrants, each counted once per Games; 8 with no recorded age are left out. Rhythmic gymnastics and trampoline are excluded." / "The median had already slipped from 23 in 1952 to 21 by 1960. The 1980 field was small (62 gymnasts, a boycott year), but the median was also 16 in 1984, 1988 and 1996." / "Ages are whole years, joined by a smooth curve. Ages for 2020 and 2024 are approximated from dates of birth."
