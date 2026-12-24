## Headline

Male Olympic runners are 16 kg lighter at 10,000 m than at 100 m; speed skaters differ by 1 kg

## Insight

At the Games of 1996-2016, men entered in the 100 m run averaged 74.6 kg and men in the 10,000 m averaged 58.7 kg, a gap of 15.9 kg (21%). Speed skaters show almost none of this: 78.8 kg at 500 m and 77.9 kg at 10,000 m. Freestyle swimmers fall between, 80.3 kg at 50 m and 77.0 kg in the 10 km open-water race. So over the same 10,000 m, the average male skater outweighs the average male runner by 19 kg. Women repeat the pattern: 9.4 kg lighter on foot, 1.1 kg on ice (500 m to 5,000 m), 1.5 kg in water.

## So what

Long races do not call for a light body everywhere: in these three sports, only the runners get much lighter with distance. One likely reason is that a runner lifts body weight at every stride, while ice and water carry it. The data show the pattern, not the cause.

## Evidence

Keys in `facts.json`: `On foot M`, `On foot F`, `On ice M`, `On ice F`, `In water M`, `In water F` (each with `shortest_kg`, `longest_kg`, `lighter_kg`, `lighter_ci95`, `lighter_pct`), `men_10km_skater_minus_runner_kg`, `men_10km_swimmer_minus_runner_kg`, `entries`, `with_weight`, `coverage_pct`, `by_event`.

## Caveats

- Weight is recorded for 96% of entries (at least 89% in every event). The window stops at 2016 because coverage collapses afterwards.
- The men's skating gap has a 95% interval from 1.0 kg heavier to 2.8 kg lighter, so it may be zero. Intervals treat entries as independent, though some athletes appear at several Games or distances.
- The shortest races differ: 100 m on foot, 500 m on ice, 50 m in water. Women's skating stops at 5,000 m.
- The 10,000 m swim is the open-water event, held from 2008, not a pool race (75 entries per sex).
- Hurdles, steeplechase, walks, relays, the marathon, short-track skating and other strokes are left out.
- Part of the runners' gap is height: 10,000 m men are 5.3 cm shorter than 100 m men.

## Builds on

Rounds 2 and 7, which linked body size to results and to change over time. This adds how body weight depends on race distance, and that the link nearly vanishes when ice or water carries the athlete.
