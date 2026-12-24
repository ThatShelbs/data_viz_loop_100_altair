Recreate a two-panel wedge chart from `data/olympics.parquet` in Altair, using the Slipstream theme and its finish and save helpers.

**Data.** Keep Summer rows from 1960 to 2016, without Art Competitions and without the boycotted Games of 1980 and 1984. Keep one row per athlete, year and sport. For the chart use 1976 onward (1976, 1988, 1992, 1996, 2000, 2004, 2008, 2012, 2016) and rows with a known height. Work separately for women and men. For each sport and Games compute mean height h and share w of that sex's measured athletes. The overall mean H is the sum of w times h.

**Decomposition.** For each pair of consecutive Games a and b, for every sport:
- inside effect = average of the two shares times (h in b minus h in a);
- mix effect = (share in b minus share in a) times (average of the sport's two mean heights minus average of the two overall means).
If a sport has no athletes at one of the two Games, use its height from the other, so its inside effect is zero. Add up each effect over time from zero in 1976. Sum inside effects over all sports (path "inside"). Split mix effects into sports with athletes of that sex in 1976 ("old") and all others ("new"). Inside plus old plus new equals the change in the plain average exactly. The 2016 values should be: women inside +2.70, new -1.08, old -1.16, average +0.46; men inside +2.98, old plus new together +0.32, average +3.30.

**Layout.** Two panels side by side, 40 px apart, 540 px high; women 720 px wide, men 650 px. In both, x is the year at 11 px per year starting at 1976 at the left edge, so data end at 440 px and the rest is label space. X labels show the nine Games years, centred under the points, with no title. Y is change in cm from 0 to 3.8, same scale in both, no axis. Draw mist horizontal rules at 0, 1, 2 and 3 from 1976 to 2016, with slate 12 px labels right-aligned 10 px left of the start: "0", "+1 cm", "+2 cm", "+3 cm".

**Marks, women.** Upper wedge: area between inside and inside plus new, sky at 50% opacity. Lower wedge: area between that middle path and the average, slate at 30% opacity. A white 2.5 px line on the middle path separates them. Then a 4 px pine line with small dots for inside and a 4 px ink line with small dots for the average, straight segments. **Marks, men.** One area between inside and average, solid mist (paler than the women's grey, because it means something else: the net effect of all mix changes); a blue inside line and an ink average line, same style.

**Panel headings**, left-aligned at the plot edge, 19 px bold, with a 14 px slate line under each. Pine: "Women: the average hides the growth" / "Their programme went from 14 sports to 31". Blue: "Men: the average shows it" / "Their programme went from 23 sports to 30".

**Labels**, left-aligned 16 px right of the 2016 points. Women, top to bottom:
- at the end of the pine line, pine bold 17 px: "+2.7 cm inside their sports";
- centred on the upper wedge's end, ink bold 15 px: "−1.1 cm: shorter sports joined", and below it in slate 13 px, four lines: "Field hockey, football, judo and others / added since 1976 had 37% of the women / in 2016: 168.0 cm on average, against / 171.2 cm in the older sports";
- centred on the lower wedge's end, ink bold 15 px: "−1.2 cm: tall sports lost share", and below it in slate 13 px, three lines: "Rowing, basketball and volleyball / had 30% of the women in 1976, / 11% in 2016";
- at the end of the ink line, ink bold 17 px: "+0.5 cm average of all women", and 22 px below in slate 13 px: "169.6 to 170.0 cm".

Men: at the end of the ink line, ink bold 17 px: "+3.3 cm average of all men", raised 12 px, with "178.9 to 182.2 cm" in slate 13 px 22 px above it. Centred on the gap's 2016 end, ink bold 15 px: "+0.3 cm: mix of sports". At the end of the blue line, lowered 12 px, blue bold 17 px: "+3.0 cm inside their sports", and 26 px below in slate 13 px, four lines: "Pale gap: net effect of all changes in / the mix of sports, older and newer. / Men had most of their sports by / 1976, so it stayed small".

**Title**, two lines: "Sport for sport, Olympic women got 2.7 cm taller in 40 years." / "Their overall average rose only 0.5 cm"

**Subtitle**, two lines: "Change in average height since 1976, in centimetres, Summer Games 1976-2016." / "Coloured line: height change inside each sport, averaged over sports by number of athletes. Black line: the plain average of all athletes."

**Note**, five lines above the standard source line:
"The change between each pair of Games is split into height change inside sports and change in each sport's share of athletes, then added up."
"Changes are calculated before rounding, so women's 169.6 to 170.0 cm is a rise of 0.5 cm (0.46), and rounded parts may not add up exactly."
"Tall sports lost share: the net effect for all 14 women's sports of 1976. Gymnastics, a short sport, also lost share, which offsets part of the loss from the tall ones."
"The start matters: rowing, basketball and handball for women began in 1976. From 1972 the average rose 2.7 cm and height inside sports 3.2 cm; from 1960, 4.4 and 3.8 cm."
"Boycotted Games of 1980 and 1984 are left out. Height is known for 80% of women and 80% of men in 1992, 85% and 87% in 1996, and at least 96% at the other Games. Stops at 2016, before height records thin out."
