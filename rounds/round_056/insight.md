## Headline

Olympic decathletes weigh almost exactly the average of their ten specialists, yet even the closest average about 7 kg lighter

## Insight

From 1984 to 2016 the average Olympic decathlete weighed 85.6 kg. Take the specialists in each of his ten events, average each group, then average the ten: 85.2 kg. The match hides how unlike them he is. Shot putters are 37 kg heavier and 1,500 m runners 21 kg lighter. Even the closest group, the 110 m hurdlers, averages about 7 kg lighter. Three heavy throwing events offset seven lighter running and jumping ones. The same nearly holds for women: heptathletes weigh 64.4 kg, their seven specialists average 65.6 kg, and the closest group, high jumpers, is almost 4 kg lighter.

## So what

The all-rounder's build is a compromise that no single event asks for. On average, an athlete built for one event is the wrong weight for the decathlon.

## Evidence

Keys in `facts.json`, under `decathlon` and `heptathlon`: `combined_kg`, `specialists_mean_kg`, `difference_kg`, `difference_ci95`, `difference_by_games`, `largest_gap_any_games`, `nearest_event`, `nearest_gap_kg`, `nearest_gap_rounded_kg`, `nearest_by_games`, `games_with_smaller_nearest_gap`, `games`, `smallest_nearest_gap_kg`, `smallest_nearest_gap_games`, `heavier_range_kg`, `lighter_range_kg`, `events`. Also `weight_coverage_pct`.

## Caveats

- Averages only: individual specialists overlap with decathletes in weight.
- The gap of about 7 kg to the closest event is for all Games pooled. Unlike the match, it does not hold at every Games: it was smaller at 6 of the 9, down to 3.3 kg (110 m hurdlers) in 2016. Which event is closest also changes; pole vaulters are nearly level with hurdlers.
- The decathlon difference is 0.4 kg (95% interval -0.6 to 1.3) and stayed within 2.1 kg at every Games. The heptathlon difference, -1.2 kg, is small but larger than chance (-2.0 to -0.4).
- Weight is known for 97% of these athletes. The window starts in 1984, the first Olympic heptathlon, and stops at 2016 because weights are sparse afterwards.
- Each athlete counts once per event, at the first Games with a recorded weight. Someone who entered two single events counts in both. Anyone also entered in the decathlon or heptathlon at that Games is left out of the specialists.
- The match is a description. It does not show that averaging is why this build succeeds.

## Builds on

- Round 2 showed that events select for body build within a weight class; this asks what happens when one athlete must do them all.
- Round 7 tracked how single athletics events drifted apart in build; this adds the athlete who sits in the middle.
