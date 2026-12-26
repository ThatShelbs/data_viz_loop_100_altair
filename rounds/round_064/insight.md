## Headline

In 44 years, the heavy end of the men's Olympic field gained 10 kg; the light end, only 2 kg

## Insight

Line up the men of the 1960-72 Summer Games by weight, do the same for 2004-16, and compare people at the same place in line. At the 10th percentile the weight rose from 59.3 to 61.6 kg (+2.3). At the 90th it rose from 89.0 to 98.7 kg (+9.7), an 11% gain against 4%. Women show the same slope: +0.1 kg at the light end, +5.6 kg at the heavy end. New sports do not explain it. With the 1960-72 mix of sports held fixed, the men's gains are 1.7 and 9.9 kg, and the women's are -2.2 and 2.9 kg.

## So what

"Athletes are getting bigger" is mostly true of the big ones. An average hides that the range of Olympic bodies has stretched: men of 100 kg or more went from 3.4% to 9.6% of the field.

## Evidence

Keys in `facts.json`: `years_apart`, `coverage_2020_2024_pct`, and for `men` and `women`: `table` (then, now, gain, same = gain with the sport mix fixed), `gain_pct_p10`, `gain_pct_p90`, `ci95`, `share_100kg_then_pct`, `share_100kg_now_pct`, `sports_with_100_each`, `sports_where_heavy_end_gained_more`.

## Caveats

- These are places in line, not individuals followed over time.
- The 95% bootstrap interval for the men's difference between the two ends is 6.8 to 7.9 kg; it treats athletes as independent.
- The pattern also holds inside most sports: the 90th percentile gained more than the 10th in 18 of the 22 men's sports, and all 7 women's sports, with at least 100 weighed athletes in each period.
- Fixing the mix of sports does not fix the mix of events inside a sport, such as new weight classes. The chart does not say why the heavy end grew.
- Weight is recorded for at least 97% of athletes in both periods. The chart stops at 2016 because coverage falls to 37% in 2020-2024.
- Recorded weights cluster on round numbers, so both distributions are smoothed with a 1.5 kg normal kernel.
- Each athlete counts once per Games. Art Competitions are excluded.

## Builds on

Rounds 2 and 7 compared body size between and within single events; this measures the whole field at every point from lightest to heaviest and tests whether new sports explain the change. Round 40 found the round-number clustering that the smoothing deals with.
