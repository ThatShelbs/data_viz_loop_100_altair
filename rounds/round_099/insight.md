## Headline

If medals were luck, 1 of 545 five-time Olympians would have won one at every Games; 32 did

## Insight

Up to 2016, 545 athletes had been to exactly five Olympics. Between 22% and 38% of them won a medal at each successive Games. If those medals had fallen at random, 90 would have finished with none and 1 with a medal at all five. In reality 203 (37%) never won one and 32 won every time. Sport explains part of this: only 1 of 27 rowers left empty-handed, against 40 of 71 shooters. But even with each sport's own average medal rate, luck would leave 130 with none and 7 with all five.

## So what

Long Olympic careers are of different kinds. Some athletes are medal contenders for their whole career; more than a third keep qualifying for the Games without ever reaching the podium. An average medal rate describes few of them.

## Evidence

Keys in `facts.json`: `athletes`, `medal_rate_pct_by_games`, `real_bins`, `chance_bins`, `chance_bins_unrounded`, `never_pct_real`, `never_pct_chance`, `luck_by_sport_never`, `luck_by_sport_all_five`, `never_by_sport`.

## Caveats

- The luck board is a benchmark, not a theory: it gives every athlete the group's average medal rate at each Games, independent of earlier results. Its counts are expected values, rounded to whole athletes.
- A medal in any event counts, team events included, so one team medal counts for every member. Athletes who enter more events have more chances.
- Careers are counted to 2016 because many athletes have a new id from 2018. At least 15 of the 545 competed again later, and 1 of those won a medal then.
- Sport is the one an athlete entered at the most Games. In the sport version, each athlete keeps their sport's average rate at all five Games; small sports make that rate noisy.
- Art Competitions are excluded. The 1906 Games are included. Summer and Winter Games both count.

## Builds on

Round 3 showed that who comes back drives the higher medal rate of returners, and round 39 that medallists repeat more often from one Games to the next. This round follows whole five-Games careers and measures how far they end up from chance.
