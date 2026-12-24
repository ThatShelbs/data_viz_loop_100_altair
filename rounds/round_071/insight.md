## Headline

How you weigh silver and bronze changes who tops the medal table at only 10 of 55 Olympics

## Insight

Should a table rank by golds or by total medals? We tested every scoring in which a silver is worth no more than a gold and a bronze no more than a silver. At 45 of 55 Games no choice puts a different nation ahead. At the other 10 (four Summer, six Winter) it does. Beijing 2008 is the only Summer case since 1964: China leads if a silver is worth less than 50% of a gold, the United States if it is worth more than 71%. In between, bronze decides. Even common points systems disagree: 3-2-1 favours the United States, 5-3-1 and 4-2-1 favour China.

## So what

The argument over how to rank nations rarely matters for first place. When it does, the honest answer is a threshold: say what a silver is worth and the leader follows. At 7 of the 10 Games, simple 3-2-1 points overturn the nation with most golds.

## Evidence

Keys in `facts.json`: `games_total`, `games_changed`, `games_unchanged`, `changed_summer`, `changed_winter`, `beijing_silver_pct_below_which_china_leads`, `beijing_silver_pct_above_which_usa_leads`, `changed_where_3_2_1_overtakes_gold_leader`, `unchanged_with_a_tie_at_a_corner`, `by_games`.

## Caveats

- This is about first place only. Lower ranks may move much more.
- Scores are linear in medals, so a nation that leads at the three corners of the triangle (golds only; silver equal to gold with bronze worth nothing; all equal) leads everywhere inside it. That makes the count exact, not sampled.
- Five of the 45 unchanged Games have a tie for first at a corner (1924, 1948, 1952 and 2018 Winter, 2024 Summer). In 1948 Norway and Sweden won identical medals, so no scoring separates them.
- At Lake Placid 1980, 3-2-1 points give an exact tie; it is not counted among the 7.
- Medals are as recorded in the dataset's medal table, one per event. Official tables can differ after disqualifications.
- Art Competitions medals (1912-1948) are taken out, which removes one United States gold in 1912. The 1956 equestrian events in Stockholm are added to Melbourne. The 1906 Games and mixed-nation teams are left out. No nations are merged.

## Builds on

Round 24 showed that counting medals per athlete instead of per event reshuffles one table. This round keeps the standard count and tests every possible weighting at every Games.
