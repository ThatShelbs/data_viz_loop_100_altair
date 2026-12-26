## Headline

Olympic medallists who come back win another medal 36% of the time; for everyone else who returns, it is 8%

## Insight

From 1948 to 2016, athletes re-entered the same individual Olympic event 37,134 times. Those who had won a medal the time before won one again in 36% of 4,643 returns; those who had not, in 8% of 32,491. The chance falls step by step with the earlier result: 46% after gold, 35% after silver, 28% after bronze, then 8%. Even a bronze medallist is 3.7 times as likely to medal as a returner who had missed the podium. The gap is not just a matter of easier events: compared inside the same events it is 36% against 10%. Still, the non-medallists are so numerous that they won 59% of the medals returning athletes took.

## So what

An Olympic medal carries real information about the next Games, and its colour adds a little more. But backing only past medallists would miss most of the returning athletes who reach the podium.

## Evidence

Keys in `facts.json`: `pairs`, `athletes`, `events`, `counts`, `n`, `next_result_pct`, `medal_again_pct`, `squares`, `medallists_n`, `medallists_medal_pct`, `others_n`, `others_medal_pct`, `bronze_vs_no_medal_ratio`, `same_event_medallists_pct`, `same_event_others_pct`, `share_of_medals_won_by_others_pct`, `entered_again_pct`.

## Caveats

- Only athletes who came back are counted. Medallists re-enter more often (48.4% after gold, 44.3% after silver, 40.6% after bronze, 26.5% after no medal; entries up to 2012), so returners are not a random sample.
- This describes who wins, not why: a medal marks ability and funding as well as experience.
- "No medal" covers everyone from fourth to last; the data has no finishing places.
- An event is individual if its medals typically went to one athlete per nation. Pairs, relays, team events and Art Competitions are excluded.
- Events must keep the same name, so a renamed event or a changed weight class breaks the link. The next entry is usually, not always, four years later.
- The window stops at 2016 because event names and many athlete ids change in the data from 2018.
- The same-event comparison weights each event by its number of returning medallists.

## Builds on

Round 3 showed that returners were already better at their debut; this measures how strongly one result predicts the next. Round 4 followed champions only; this adds silver, bronze and the unplaced as the comparison.
