## Headline

Second-time Olympians win medals more often, but 91% of the gain is who comes back

## Insight

Among 72,496 athletes who debuted from 1948 to 1996, 15.6% won a medal at their first Games. At second Games the rate is 21.7%, which looks like the value of experience. But the 21,412 who returned had already medalled at a rate of 21.2% as debutants. So 5.6 of the 6.1-point gain (91%) is a change in who is competing; the same athletes improved by only 0.5 points (95% interval -0.1 to 1.1). Later it reverses: those who reached a fourth Games fell from 34.7% at their third to 24.9%.

## So what

A team that sees its returning athletes outperform its newcomers should not credit Olympic experience for the gap. Most of it was visible at the debut: 40.1% of debut medallists came back, against 27.6% of the rest.

## Evidence

Keys in `facts.json`: `stages`, `all_first`, `returners_first`, `returners_second`, `share_from_who_returns`, `gain_total`, `gain_from_who_returns`, `same_athlete_change`, `same_athlete_change_ci95`, `return_pct_after_medal`, `return_pct_after_no_medal`, `by_group`.

## Caveats

- This is an accounting split, not a causal estimate. Medallists are likelier to return, so some lucky results fade at the next Games. That regression to the mean can hide a real gain from experience, and it probably contributes to the later falls.
- The pattern is weaker for Winter debutants: 55% of their gain is who comes back, against 100% for Summer. Women (89%), men (92%), 1948-1972 debuts (88%) and 1976-1996 debuts (94%) are close to the headline.
- The split uses unrounded rates.
- A medal in any event counts, team events included, so one team medal counts for every member. The interval treats athletes as independent and is therefore somewhat too narrow.
- "Next Games" means the next one the athlete entered, which is not always four years later.
- Careers are followed to 2016 only, because many athletes have a new id from 2018. The few who debuted by 1996 and competed again after 2016 are cut short.
- Art Competitions and the 1906 Games are excluded.

## Builds on

Nothing directly. Round 1 compared hosts' new and existing events; this round asks a different question, about athletes' careers.
