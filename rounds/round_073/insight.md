## Headline

From 1988 to 2016, Summer Olympic hosts won 20% of brand-new events but only 7% of established ones

## Insight

From Seoul 1988 to Rio 2016, hosts won gold in 22 of the 112 events new to the Olympics (20%). In established events at the same Games they won 156 of 2,164 (7%). The new-event rate was higher for seven of the eight hosts; Greece is the exception. Favourite sports do not explain it all: hosts won 17 of the 89 new events added to sports already on the programme, against about 8 at their rate in the same sports' established events. Part of the edge lasted: four years later, away from home, the same nations won 13 of 106 new events held again (12%), but 6% of established ones.

## So what

Home advantage is partly about which events are on the programme, not only crowds or familiar venues. A forecast of a host's golds should treat new events separately. Whether hosts pick events that suit them, or prepare for them better, this data cannot say.

## Evidence

Keys in `facts.json`: `new_won`, `new_n`, `new_pct`, `old_won`, `old_n`, `old_pct`, `ratio`, `by_games`, `games_with_higher_new_rate`, `same_sport_n`, `same_sport_won`, `same_sport_expected`, `new_sport_n`, `new_sport_won`, `shuffle_mean`, `shuffle_p`, `later_n`, `later_won_home`, `later_won_away`, `later_home_pct`, `later_away_pct`, `later_old_n`, `later_old_won_home`, `later_old_won_away`, `later_old_away_pct`, `strict_new_won`, `strict_new_n`, `strict_new_pct`, `early_new_won`, `early_new_n`, `early_new_pct`, `early_old_won`, `early_old_n`, `early_old_pct`, `boycott_new_pct`, `boycott_old_pct`, `continued_n`, `early_continued_n`.

## Caveats

- One rule decides what is new, for every period. An event is new when its name first appears, unless it directly took over from an event dropped at the same Games and only the name, sex label, distance or crew format changed. Fifteen events of 1988-2016 count as established for that reason, identified by hand: six in sailing, three in canoeing (200 m replaced 500 m), and two each in rowing (coxed to coxless), shooting and athletics (women's 3,000 m to 5,000 m, 10 km walk to 20 km). Hosts won three of them: Spain's men's one person dinghy (1992), and Britain's men's heavyweight dinghy and 200 m kayak singles (2012).
- New weight classes count as new. So do different contests that took a dropped event's place, such as team table tennis for doubles and team synchronised swimming for solo and duet. A stricter reading keeps the finding: leaving out every new event in a sport that dropped an event for the same sex at that Games gives 15 of 91 (16%).
- Counts per host are small (5 to 34 new events), so single-host percentages are rough. For all eight together, shuffling which events are new within each Games gives 9.1 wins on average, and 22 or more in fewer than 1 in 10,000 shuffles. That test treats events as independent, which related events are not.
- The four-years-later comparison covers the hosts of 1988-2012 and events whose name has a gold at both Games: 13 of 106 new, 112 of 1,803 established. At home those nations had won 21 of the 106.
- The window was chosen after looking at the data. 1980 and 1984 are left out because boycotts lifted hosts to about 40% of both kinds of event. In 1948-1976 there was almost no gap: 5 of 85 new events (6%) and 62 of 1,226 established ones (5%), with 13 more replacements counted as established under the same rule.
- The window stops at 2016 because event names change in the data from 2018.
- An event counts once, however many golds were given. The 1906 Games and Art Competitions are excluded.

## Builds on

Round 1 set aside events that were not on the programme four years earlier and noted that hosts won medals often there. This round isolates the truly new events, counts gold only, compares them with established events in the same sports, and follows them to the next Games. Round 26 asked which sports supply the home gain; this asks which events do.
