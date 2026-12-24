Build a Kaplan-Meier survival chart in Altair of how long new Olympic nations wait for a first Summer medal.

**Data.** From `olympics`, keep Summer rows, drop 1906, Art Competitions and rows with no `noc`. From `medal_table`, keep Summer rows, drop 1906. In both, recode LIB to LBN, YAR and YMD to YEM, VNM to VIE, MAL and NBO to MAS. For each noc: debut = first year present; first team = distinct `id` in that year; first medal = first year in `medal_table`. Keep debuts from 1948 on. Remove URS, EUN, RUS, ROC, KGZ, TKM, UZB, AZE, ARM, GEO, MDA, KAZ, BLR, TJK, UKR, LTU, LAT, EST, SCG, SLO, BIH, CRO, MKD, MNE, KOS, CZE, SVK, FRG, GDR, SAA, WIF, UAR, RHO, IOA, AIN, ROT, EOR. 130 nations remain. Wait = first medal year minus debut, or 2024 minus debut if there is no medal (censored).

**Estimate.** At t = 0, 4, 8 and so on: followed = nations with wait at least t; multiply the running share by 1 minus (nations that won exactly at t / followed). Start each curve at share 1 at t = 0, then add the value after each t. Median = first t at which the share is 50% or lower. Groups: all 130; first team of 5 or fewer (62); first team of 20 or more (13). Medians 40, 60 and 8. The interval in the note is the 2.5 to 97.5 percentile of the overall median over 1,000 bootstrap resamples of nations (seed 18).

**Main panel, 980 x 560.** x = years, 0 to 60, ticks every 10, no gridlines, label flushing off so every tick label is centred on its value, title "Years since the nation's first Summer Games". y = share, 0 to 100%, ticks every 25%, mist gridlines, title "Nations still without a medal". Step-after lines cut at 60 years, drawn in this order: 5 or fewer in slate, 3 px; all in ink, 5 px; 20 or more in blue, 4 px. A dashed slate horizontal rule at 50% spans the panel. At each group's median put a dot (size 170, white outline) on the 50% rule and a dotted 1.25 px rule in the group colour down to zero.

**Text in the main panel.** All top-anchored; plain text is slate, 14 px, unless stated.
- Just left of and below each dot, right-aligned bold in the group colour: "8 years" and "60 years" at 17 px, "40 years" at 24 px.
- Just above the 50% rule, starting at 9.3 years, 12 px: "Half of the nations have won a medal".
- Under the long flat part of the blue line, starting at 8.8 years: "20 athletes or more" (blue, bold, 15 px), then "at the first Games (13 nations)".
- Under the last flat part of the blue line, before its drop to zero, starting at 41 years: "12 of the 13 have won" (blue, bold, 15 px, 12.5% high), then at 8% high on two lines "El Salvador is still waiting, but has been" and "followed for 56 years, not 60."
- Outside the right edge, at the end of the slate line: "Five athletes or fewer" (slate, bold, 15 px), then "at the first Games (62 nations)". At the end of the ink line: "All new nations" (ink, bold, 17 px), then "130 nations".
- Upper right, starting at 37 years, 95% high: "60 of the 130 are still waiting" (ink, bold, 17 px), then on two lines "Myanmar has waited longest: 76 years," and "since its debut in 1948."

**Table strip, 980 x 66, 14 px below, same x scale, no x axis.** Heading in 12 px slate, left: "Nations followed that long with no medal before then". Three rows labelled "5 or fewer", "All nations", "20 or more", with label padding 26. At 0, 10, 20, 30, 40, 50 and 60 years print the number of nations with wait at least that long, 13 px bold in the group colour.

**Title, two lines:** "Half of new Olympic nations wait 40 years or more for a first medal;" / "those that arrive with 20 or more athletes typically wait 8"

**Subtitle, two lines:** "Estimated share of nations still without a Summer Games medal, by years since their debut. 130 nations that debuted from 1948, followed to 2024." / "Each step down is nations winning their first medal. Dots mark the median wait."

**Note, four lines, above the standard source footer from `slipstream.finish`:**
1. "Kaplan-Meier estimate: nations with no medal yet count for as long as they have been followed. 95% interval for the overall median: 32 to 60 years."
2. "The 13-nation group is small, and few nations can be followed for 60 years. Not drawn: 55 nations with 6 to 19 athletes, median 32 years."
3. "Left out: the Soviet Union and the states formed from it, Yugoslavia or Czechoslovakia; East and West Germany, Saar, two short-lived federations, Rhodesia, neutral and refugee teams."
4. "Merged: Malaya and North Borneo with Malaysia, North and South Yemen with Yemen, South Vietnam with Vietnam, and the two codes for Lebanon (LIB and LBN)."

Use the Slipstream theme and save with `slipstream.save`.
