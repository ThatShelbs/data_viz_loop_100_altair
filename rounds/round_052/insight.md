## Headline

Up to three yes-or-no questions sorted Rio's Olympians from a 6% medal rate to 50%

## Insight

A decision tree was grown on the 2000-2012 Summer Games from nine yes-or-no facts about each athlete and country, then read out on the 11,179 athletes at Rio 2016, where 17% won a medal. The most useful question is whether the athlete had already won a medal (45% against 14%). For the rest it is about the country: a medal in that sport last time, then 20 or more medals in all. Three noes leave 4,554 athletes, 41% of the field, at a 6% medal rate. Past medallists under 30 reached 50%. Every final group landed within 5 points of its 2000-2012 rate.

## So what

Much of an athlete's medal chance is visible before the Games start, and for those without a medal the country does most of the sorting. Having been to the Games before was tried on all athletes, then on those with no past medal, and never picked: in Rio, returners with no past medal won one 13% of the time and newcomers 14%.

## Evidence

Keys in `facts.json`: `nodes` (rate, n, won, train_rate, question for each group), `low_pct`, `high_pct`, `low_share_of_athletes_pct`, `low_share_of_medallists_pct`, `max_miss_points`, `been_no_medal_pct`, `debut_pct`, `questions_offered`, `cutoff_flips`, `rio_athletes_flipped`, `recount_same_questions`, `recount_final_rates`, `past_medallists_never_been`.

## Caveats

- The tree describes association, not cause. Rates are for groups; they are not forecasts for named athletes.
- Every member of a medal-winning team counts as a medallist, so big team sports weigh more.
- Country totals come from the dataset's medal table, which can differ from the medals recorded at the time, so the 20-medal question is not strictly what was known before each Games. For London the table gives Spain 20 and Ukraine 19; the athlete rows give 17 and 20, one medal per event. That changes the answer for 511 Rio athletes. Romania (1996 total) and Canada (2008 total) also cross the line in the 2000-2012 data. Counted from the athlete rows, the tree picks the same questions and keeps its 6% and 50% ends; both 15% groups become 16% and the 25% group becomes 24%.
- A question is skipped where fewer than 300 athletes in 2000-2012 would give one of the answers. Past Games could not be tried among past medallists, because all of them had been before.
- The question list, the round cut-offs (20 medals, ages 20 and 30) and the stopping rule (three questions, no split of a group under 2,500 athletes in 2000-2012) were set by hand. While exploring, medal cut-offs of 10, 30 or 50 left the first two rows of questions unchanged and could change the third.
- The two past-medallist groups are small (503 and 556 athletes), and the under-30 group fell from 55% to 50%.
- Past medals and past Games are Summer only, from 1948. Yugoslavia, Serbia and Montenegro, and Serbia are treated as one country; no other codes are merged.
- Art Competitions are excluded. The analysis stops at 2016 because athlete ids and country codes are incomplete after it.

## Builds on

Rounds 3 and 39 showed that past medallists win more often. This round ranks that fact against eight others, adds what the country contributes, and tests the result on Games it was not built on.
