## Headline

The flag beats an athlete's own record at picking Olympic medallists: right 71% of the time, against 62%

## Insight

Take one medallist and one beaten rival from the same individual event at the Summer Games of 1996-2016 and guess which is which. Knowing only how many medals their compatriots won in that sport at the last two Games, you would be right 71% of the time. Knowing only the athletes' own Olympic medals and appearances, 62%. Being taller (53%) or older (51%) barely beats a coin toss. The flag won at all six Games and in 18 of the 22 sports with at least 30 medals. It works even better among first-time Olympians, who have no record to read: 74%. In a list ranked by flag, passing 20% of the non-medallists finds 49% of the medallists.

## So what

A nation's strength in a sport says more about who will win than the athlete's own Olympic past. That fits an advantage built up around athletes, through coaching, selection and money, though this data cannot separate those causes.

## Evidence

Keys in `facts.json`: `hit_rate_pct`, `hit_rate_ci95`, `found_after_passing_20pct`, `flag_hit_rate_first_timers_pct`, `first_timer_medallists`, `level_pairs_pct`, `hit_rate_by_games`, `sports_with_30_medals`, `sports_flag_beats_record`, `sport_hit_rate_flag`, `sport_hit_rate_record`, `events`, `entries`, `medals`, `height_known_pct`, `age_known_pct`.

## Caveats

- This is association, not cause. Results outside the Olympics, such as world championships or season's bests, are not in the data and would be stronger clues.
- When a clue rates two rivals level it counts as half right. That happens in 37% of comparisons for the athlete's record, because many have none, and 13% for the flag.
- The flag clue leaves out the athlete's own individual medals. A team medal counts once and stays in even if the athlete was on that team; the 74% among first-timers is free of this overlap.
- The athlete's record counts Summer medals in any sport or event, then breaks ties by the number of past Summer Games.
- Height and age are tested in one direction (taller first, older first). A best age or height in the middle would not show up. Height is missing for 3% of entries, which are left out of that curve only.
- Soviet and 1992 Unified Team medals count for Russia, East and West German for Germany, Czechoslovak for the Czech Republic, and Yugoslav and Serbia and Montenegro for Serbia. Other successor states start from zero.
- The flag does not win in canoeing, rowing, triathlon or modern pentathlon.
- Stops at 2016 because many later rows have no country code and event names change. Exact duplicate rows are removed.

## Builds on

- Rounds 3 and 39 showed that past medallists win more often. This round measures how good a clue that is, and finds a better one.
- Round 52 sorted athletes into groups with yes-or-no questions, and found past medals the best first question. Compared rival against rival inside the same event, the order flips: the flag separates more pairs, because most athletes have no past medal to go on.
