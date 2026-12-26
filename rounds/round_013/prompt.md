# Recreate this chart

Build an annotated heatmap: 42 Olympic sports as rows, five age bands as columns, each cell showing a medal rate and coloured by how that rate compares with the sport's own average. Use Altair and the theme, palette, title and footer helpers in `src/slipstream.py`.

## Data
1. From `data/olympics.parquet` keep years 1988 to 2016 inclusive, Summer and Winter, and drop the sport Art Competitions. Age coverage = share of these rows with a recorded age (99.9%). Drop rows without an age.
2. Reduce to one row per sport, games and athlete id: first age, sex and nation code, and won = true if any row has a medal.
3. Age bands: Under 20, 20-24, 25-29, 30-34, 35+.
4. For each sport and band: n = number of rows, rate = mean of won. Sport average = mean of won over all the sport's rows.
5. Keep sports with n of at least 40 in both 20-24 and 30-34. That leaves 42 and drops 6.
6. ratio = rate at 30-34 divided by rate at 20-24. For each sport run a pooled two-proportion z test on the two bands (difference = 30-34 rate minus 20-24 rate, pooled rate p, standard error = square root of p(1-p)(1/n1 + 1/n2)).
7. Split the sports into three blocks: z above 1.96 (15 sports, top), z between -1.96 and 1.96 (22 sports, middle), z below -1.96 (5 sports, bottom). Within each block sort by ratio, largest first.
8. Repeat steps 4 to 6 for men only and women only, with the same minimum of 40. Men: 37 sports, 30-34 ahead in 17, clear gaps 13 for 30-34 and 2 for 20-24. Women: 32 sports, 30-34 ahead in 22, clear gaps 8 and 2. All athletes: 30-34 ahead in 24 of 42.
9. Repeat the test over all 42 sports with a standard error clustered on Games, nation code and sex: give each athlete (won minus band rate) / band n, with a minus sign for 20-24, sum within clusters, and take the square root of the sum of squared cluster totals. Clear gaps become 13 against 6.

## Layout
Work in pixel coordinates with y running downward and both axes hidden. Plot width 1,050: 190 for sport names, five columns of 118, then 270 for the side notes. A header band 34 high, rows 22 high, and gaps of 16 between the three blocks; total plot height is 34 + 42 x 22 + 2 x 16 = 990.

## Marks
- Cells: rectangles inset 1 px on every side. Colour is the diverging ramp (`blue` to `cloud` to `pine`) at position min(rate / sport average, 2) / 2, so blue is no medals, cloud is the sport's average and pine is double or more. Cells with fewer than 20 athletes are left blank with no label.
- Cell labels: the rate as a whole percentage, 12 px, centred; bold in the 20-24 and 30-34 columns, normal elsewhere. Text is `ink`, or `white` where rate / average is below 0.3 or above 1.7.
- Sport names: 13 px `ink`, right-aligned, 12 px left of the first column.
- Header, 14 px from the top: "Age at the Games" right-aligned over the sport names in 13 px `slate`; column names centred, "20-24" and "30-34" bold 16 px `ink`, the others 13 px `slate`.
- Three vertical rules, 4 px thick, 12 px right of the last column, one along each block: `pine`, `mist`, `blue`.

## Side notes
All start 26 px right of the last column, left-aligned, 13 px unless stated. Offsets are the vertical centre of each line, in px below the top of its block.
- Top block: "15 sports" (24 px bold `pine`, 14); `ink` "Ages 30-34 clearly ahead: they won" (42) / "medals more often than ages 20-24" (60); `slate` "Largest ratio: bobsleigh," (90) / "16% against 7%" (108); bold `ink` "Clear gaps, each sex on its own" (142); `slate` "Men: 13 for 30-34, 2 for 20-24" (162) / "Women: 8 for 30-34, 2 for 20-24" (180).
- Legend, also beside the top block: bold `ink` "Medal rate against the" (236) / "sport's own average" (254); five touching swatches, 40 x 14 px with a `mist` stroke, top edge at 270, at diverging positions 0, 0.25, 0.5, 0.75 and 1; under them in `slate` (298) "None" at the left end, "Average" centred, "Double+" at the right end; then "Blank: fewer than 20 athletes" (322).
- Middle block: "22 sports" (24 px bold `slate`, 14); `ink` "No clear gap: the difference" (42) / "could be chance" (60); `slate` "Counting every gap, however small," (96) / "ages 30-34 were ahead in:" (114); `ink` "24 of 42 sports overall" (138) / "22 of 32 for women" (156) / "17 of 37 for men, under half" (174).
- Bottom block: "5 sports" (24 px bold `blue`, 14); `ink` "Ages 20-24 clearly ahead" (40); `slate` "Largest ratio: taekwondo," (68) / "29% against 7%" (86).

## Text
Title, two lines: "In 15 Olympic sports, athletes in their early thirties clearly won medals" / "more often than those in their early twenties; the reverse was clear in only 5"

Subtitle, two lines: "Share of athletes who won at least one medal, by sport and age, Summer and Winter Games 1988-2016." / "Within each block, sports are ordered by the ratio of the 30-34 rate to the 20-24 rate."

Note, four lines above the standard source line: "Clear = the gap passes a 95% significance test that treats athletes as independent. Allowing for team-mates sharing results, the count is 13 against 6." / "Sports need 40 athletes in both compared bands: 42 qualify and 6 do not (37 qualify for men alone, 32 for women alone)." / "Each athlete counts once per sport per Games. Team medals count for every member. Age is recorded for 99.9% of entries." / "Those still competing past 30 are a selected group, so this does not show that ageing improves anyone's chances."
