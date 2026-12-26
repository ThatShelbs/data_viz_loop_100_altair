## Headline

Only 5 of 88 nations turn Olympic medals into gold more often than chance predicts

## Insight

From 1952 to 2026, 32.4% of the medals won by nations were gold. If every medal had that same chance of being gold, small nations would scatter widely and large ones would sit close to 32%. That is what 64 of the 88 nations with at least 10 medals do. Only the United States (39%), the Soviet Union (39%), China (40%), Norway (38%) and East Germany (37%) are above the range that luck allows. The United States has 142 more golds than an average nation with its 2,182 medals. Nineteen nations fall below, including Canada (27%), Poland (25%) and France (29%).

## So what

A nation's gold share says little until it has hundreds of medals. For most countries, a "good" or "poor" year for gold as against silver and bronze needs no explanation beyond luck. Total medals are the steadier measure of strength.

## Evidence

Keys in `facts.json`: `nations`, `above`, `within`, `below`, `pooled_gold_pct`, `above_list`, `below_list`, `above_strict`, `chance_expected_above`, `all_sports_to_2016`, `athlete_rows_above`, `athlete_rows_below_count`, `athlete_rows_nations`, `athlete_rows_norway_z`, `norway_combat_medals_1952_2016`, `no_combat_above`, `no_combat_above_names`, `no_combat_added`, `no_combat_norway_z`, `no_combat_below_count`, `no_combat_nations`, `combat_pct_of_medals_1952_2016`, `nation` (gold, total, share, extra golds and z for each).

## Caveats

- Testing 88 nations at 95% puts about 2 above the funnel by luck. Only the United States, the Soviet Union and China also pass a Bonferroni-corrected limit (z above 3.45). Norway and East Germany are weaker cases.
- Norway is above only when the Games since 2018 are counted. With every sport included but stopping at 2016, it has 123 golds in 335 medals and falls inside (z 1.66), while the other four stay above.
- Inside the funnel means consistent with luck, not proof that skill plays no part. Small nations have wide limits, so a real difference could go unseen.
- Boxing, judo, wrestling and taekwondo usually award two bronzes, which lowers the gold share of nations that specialise in them (92% of Mongolia's medals and 86% of Azerbaijan's, 1952-2016). As a separate check, athlete rows for 1952-2016 were tested with and without those sports. The United States, the Soviet Union, China and East Germany are above both times, and South Korea joins them without combat sports. Nations below go from 15 of 77 to 10 of 66. This check says little about Norway, which won only 5 combat medals in that window and is inside either way (z 1.29 with them, 0.90 without).
- The limits treat medals as independent. Repeat winners and swept events break that somewhat, so the true limits are a little wider or narrower.
- NOCs are not merged: East, West and unified Germany, and the Soviet Union, Unified Team, Russia and ROC, are separate. Mixed-nation teams are left out.
- The window starts in 1952, after the last Art Competitions medals (1948).

## Builds on

Nothing directly.
