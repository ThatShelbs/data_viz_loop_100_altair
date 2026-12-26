## Headline

The right birth year doubles a man's chance of playing Olympic football: 430 players against 203

## Insight

Men's Olympic football is limited to age 23, with up to three older players per squad from 1996. The Games come every four years, so your birth year fixes your age when they arrive. Men who were 19 at one Games and 23 at the next supplied 430 players across five cycles of birth years (1973-1992). Men who were 20, then over the limit at 24, supplied 203. That is 2.1 times as many (95% interval 1.8 to 2.5), and the gap appears in all five cycles. Women's football has no such limit, and the same birth years give no advantage: 130 players against 137.

## So what

An age limit that looks neutral hands out chances by birthday when the event is held only every four years. Any age-capped event on a long cycle does the same to talent born in the wrong year.

## Evidence

Keys in `facts.json`: `men_by_quarter`, `women_by_quarter`, `men_best_over_worst`, `men_best_over_worst_ci95`, `cycles_where_23_beats_20`, `women_same_quarters_ratio`, `men_vs_women_chi2_p`, `men_first_picked_by_23_age_23_quarter`, `men_first_picked_by_23_age_20_quarter`, `players_by_birth_year`.

## Caveats

- "Chance" assumes that similar numbers of boys were born in each year of the cycle, added up over five cycles. The data holds players only, not births.
- The data gives age, not date of birth. Birth year is Games year minus age, so "1974" means roughly August 1973 to July 1974. The 23 group therefore includes some men born just before the cut-off, which is a birth date of 1 January.
- Each player counts once, at his or her first Games in the window, whatever the number of Games played. Older players are included. Counting only men first picked by age 23, the gap is wider: 411 against 155.
- The interval treats players as independent.
- The birth year 1987 is an exception among the unlucky years, with 76 men.
- The women's quarters are not identical: women aged 21 at a Games are the largest group, with 173. Women's football began in 1996.
- The count stops at 2016 because many returning players have a new id in the data after that. Players from the latest birth years who first appeared after 2016 are missed.
- The age rule itself is background knowledge; the data shows only its effect.

## Builds on

Nothing directly. Round 14 followed the ages of women gymnasts over time; this round shows how an age rule and the four-year cycle combine to favour some birth years.
