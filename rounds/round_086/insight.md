## Headline

Older Olympians beat the odds only if they have been before; older first-timers win 15% fewer medals than their share

## Insight

From 1948 to 2016, athletes two to six years older than their average rival won 12% more medals than an even share of the event. That looks like an advantage of maturity. It belongs entirely to the ones who had been to the Games before: they won 34% more than their share, while first-timers of the same relative age won 15% fewer. First-timers two to six years younger than their rivals also won 15% fewer. Older athletes look better as a group because 57% of them are returning, against 10% of the younger group. At every age drawn, first-timers fall short of an even share.

## So what

An older average age among medallists is not evidence that age helps. Before reading anything into a competitor's age, ask how many Games they have been to.

## Evidence

Keys in `facts.json`: `older_all_pct`, `older_all_ci95`, `older_by_previous_games_pct`, `older_first_timers_ci95`, `older_returners_pct`, `older_returners_ci95`, `younger_first_timers_pct`, `younger_first_timers_ci95`, `older_been_before_pct`, `younger_been_before_pct`, `first_timers_best_pct`, `older_single_winner_events_pct`, `older_by_group_pct`.

## Caveats

- This is a pattern, not a causal effect of experience. Athletes who are sent again were better to begin with (round 3).
- An even share is the event's medal rows divided by its entries with a known age, at that Games. Every member of a medal-winning team counts. In events with a single gold medallist the split is wider: first-timers 25% below, returners 43% above.
- The sign holds for men, women, Summer, Winter, 1948-1980 and 1984-2016 separately.
- Been before does not guarantee an edge: second-timers far older than their rivals fall below an even share.
- Previous Games count Summer and Winter together, from 1896, leaving out the 1906 Games and Art Competitions. Intervals resample whole competitions.
- The surface is smoothed over age and interpolated between the four levels of experience. A strip between two levels is left blank wherever either level has fewer than 25 expected medals.
- Stops at 2016 because many returning athletes have a new id from 2018. Entries without an age are left out, and exact duplicate rows are removed.

## Builds on

Round 13 showed that ages 30-34 win more often than ages 20-24 in many sports; this round shows that the edge of being older than one's rivals disappears among first-timers. Round 3 split the gain from first to second Games into selection and improvement; this round adds age.
