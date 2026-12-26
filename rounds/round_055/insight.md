## Headline

Olympic sports form two families: all 16 teams that overperform at riding underperform at weightlifting

## Insight

Cluster 17 Summer sports by which teams win them, 1960-2016, and they split into two families. Riding sits with sailing (correlation 0.74) and cycling (0.70); weightlifting sits with wrestling (0.72). The two families are, on average, slightly negatively related (-0.15). At the extremes the split is total: 16 teams overperform at riding, 17 at weightlifting, and none at both. If the two were unrelated, no overlap would happen about 1 time in 5,600. The riding teams won 240 of 263 riding medals but 47 of 431 in weightlifting. Cold War sport systems explain part of it: without Communist and formerly Communist states the correlation weakens from -0.62 to -0.26.

## So what

A team's medals come in bundles. Success in one sport says a lot about where else a team is likely to be strong or weak, so adding or cutting a sport from the programme helps a predictable group of teams, not a random one.

## Evidence

Keys in `facts.json`: `sports`, `teams`, `medals`, `riding_over`, `riding_over_n`, `lifting_over`, `lifting_over_n`, `riding_over_and_lifting_over`, `chance_of_no_overlap`, `riding_teams_medals`, `lifting_teams_medals`, `all_teams_medals`, `corr_riding_lifting`, `corr_riding_sailing`, `corr_riding_cycling`, `corr_lifting_wrestling`, `family_join`, `join_correlations`, `riding_family`, `lifting_family`, `same_families_complete_linkage`, `pairs_with_no_shared_overperformer`, `corr_riding_lifting_1960_1988`, `corr_riding_lifting_1992_2016`, `corr_riding_lifting_without_bloc`, `overlap_without_bloc`, `riding_won_and_expected`, `largest_gap_to_medal_table_in_any_games`, `strongest_teams`, `ratio_to_share`.

## Caveats

- The window stops at 2016 because for Tokyo 2020 and Paris 2024 the athlete table has no relay, pair, crew or doubles medals, nor team medals in individual sports such as riding and fencing; only ball-game teams have theirs (about 240 medals short of the medal table at each). Including those Games would undercount riding, rowing and other sports with team events. From 1960 to 2016 the count used here is within 3 medals of the medal table at every Games.
- Overperform means the sport's share of the team's medals is above its share of all medals counted here. It measures specialisation, not absolute strength: the United States has the second most riding medals here but is only slightly above its line (39 medals, 37.5 expected).
- Brazil is the closest call: 3 riding medals against 2.9 expected. Without it the count is 15, still with no overlap.
- Riding and weightlifting were picked because they are the most opposed pair of the 17 sports, so the 1-in-5,600 figure overstates the surprise. Three other pairs of sports also share no overperformer: riding and gymnastics, cycling and weightlifting, and diving and judo.
- Without Communist and formerly Communist states the fair-share line for weightlifting drops, and West Germany, Germany and Mexico then overperform at both.
- The riding-lifting correlation is -0.58 for 1960-1988 and -0.42 for 1992-2016 (teams with 20+ medals in each period).
- The same two families appear with complete linkage. Joins at low correlations, such as track and field with the rest of the riding family (0.00), are weak and should not be over-read.
- Teams are as recorded and never merged. The 49 teams have at least 30 medals in these sports; sports have at least 100 medals and 9 Games, which leaves out tennis, table tennis and badminton.
- Two medals of the same colour won by one team in one event count once.

## Builds on

Rounds 41 and 45 showed which kinds of sport particular nations lean on. This round reverses the view and asks which sports go together, across all nations at once.
