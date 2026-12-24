## Headline

Only 1 in 41 Olympic medallists has won gold, silver and bronze

## The insight

Of 27,821 athletes who won an Olympic medal in 1896-2016, 672 own all three colours. The first filter is volume: 25% won a second medal, and 34% of those won a third. But volume is not enough. Among the 2,333 athletes with three or more medals, only 29% have the full set. If each medal were equally likely to be gold, silver or bronze, 37% would. Medals of one athlete tend to share a colour. That is how Paavo Nurmi (9 gold, 3 silver) and Carl Lewis (9 gold, 1 silver) finished without a bronze, and Merlene Ottey (3 silver, 6 bronze) without a gold.

## So what

A full set is not a mark of greatness beyond a pile of golds: some of the most decorated careers lack one because they were too good, or never quite good enough, to collect every colour.

## Evidence

Keys in `facts.json`: `medallists`, `two_or_more_medals`, `three_or_more_medals`, `full_set`, `one_in`, `pct_with_second_medal`, `pct_with_third_medal`, `full_set_pct_of_three_or_more`, `equal_odds_pct`, `near_misses`.

## Caveats

- Counts athletes, not medals. Team, pair and relay medals count for every member, in Summer and Winter alike.
- The 37% treats an athlete's medals as independent and the three colours as equally likely. It is a yardstick, not a model: strong athletes and strong teams repeat results, which is the point.
- Stops at 2016 because many athletes have a new id from 2018, which would split their medals. Some may have completed a set since.
- The 1906 Games and Art Competitions are excluded; exact duplicate rows are dropped.
- The six named athletes are chosen as well-known examples, not a ranking. Birgit Fischer's total includes East German medals.

## Builds on

Rounds 4 and 39 followed whether champions and medallists win again. This asks what colours the medals add up to over a career.
