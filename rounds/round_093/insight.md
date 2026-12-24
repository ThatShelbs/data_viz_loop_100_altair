## Headline

In 28 years, 18 of 25 big Olympic nations never had a Games too good or bad to be luck

## Insight

Scatter each nation's 1996-2024 medals over the eight Summer Games at random and its results still swing. For 18 of 25 big nations, no single Games fell outside the range such luck would produce. The United States went from 93 medals to 126 without leaving it. Only 6 of 175 changes between Games (3%) were flagged as unusual, no more than luck alone would flag. Being inside is not proof: over all eight Games, New Zealand and Australia swung more than luck suggests. Seven nations did break out: China, Japan and France rose above their band at home; Britain began below; Germany, Romania and Cuba declined.

## So what

One "good" or "bad" Olympics is weak evidence that a nation has changed. Before crediting a programme or sacking a coach, check whether the change is bigger than chance; it takes a home Games or a long climb or decline to show clearly.

## Evidence

Keys in `facts.json`: `nations`, `nations_inside`, `inside_list`, `nations_outside`, `points_outside`, `usa_min`, `usa_max`, `usa`, `swings`, `swings_flagged`, `swings_flagged_pct`, `hosts_outside_at_home`, `false_alarms_expected_from_luck`, `inside_but_uneven_overall_p`.

## Caveats

- Inside the band means no single Games was beyond luck, not that luck was the cause or explains the whole record. New Zealand (p = 0.003) and Australia (p = 0.035) fail a chi-square test of all eight results taken together; the other 16 pass.
- The band is set so that a nation driven only by luck stays inside at all eight Games at least 95% of the time. Luck alone would push about 1 of the 25 out.
- The model treats medals as independent. One athlete can win several, which makes real luck swing wider than the band; limits on entries per nation make it swing less.
- The single-change test compares two neighbouring Games, allowing for the medals awarded at each, at the 5% level.
- Nations need 70 or more medals. Russia (coded RUS, ROC and AIN) and Belarus are left out because they were renamed or barred during the period.
- Home Games: the United States, Australia, Britain and Brazil also hosted and stayed inside their bands at home.
- Medals are counted once per event from `medal_table`.

## Builds on

Round 8 tested the gold share of nations against chance; this tests their totals over time. Round 85 showed lasting host gains are uncertain; here three of seven home Games stand out from luck.
