# Headline
In 15 Olympic sports, ages 30-34 clearly won medals more often than ages 20-24; the reverse held in 5

## The insight
At the 1988-2016 Games, 42 sports had enough athletes to compare medal rates at 30-34 and 20-24. The older group was clearly ahead (95% level) in 15 and the younger in 5; the other 22 show no clear gap. The pattern holds within each sex: 13 against 2 for men, 8 against 2 for women. Bobsleigh shows the largest ratio, 16% against 7%. Youth clearly wins in taekwondo, rugby sevens, table tennis, weightlifting and judo. Counting every gap, however small, the older group leads in 24 of 42 sports, but the sexes disagree: 22 of 32 for women, only 17 of 37 for men.

## So what
"Past your prime at 30" is not a general rule of the Games. Among athletes who competed, a clear medal-rate advantage for the early thirties was three times as common as one for the early twenties, and in about half the sports neither age group was clearly ahead.

## Evidence
`sports_compared`, `clear_30_34`, `no_clear_gap`, `clear_20_24`, `split_all`, `split_men`, `split_women`, `split_allowing_for_team_mates`, `clear_30_34_sports`, `clear_20_24_sports`, `largest_ratio`, `largest_ratio_other_way`, `rates`, `athletes`, `ratio_30_34_to_20_24`, `age_coverage`.

## Caveats
- Selection, not ageing: athletes still competing past 30 are a selected group, so the comparison does not show that anyone improves with age.
- The simple majority of 24 in 42 rests on near-ties such as cycling (12.85% against 12.88%) and reverses for men, who favour 20-24 in 20 of 37 sports. It is not the headline for that reason.
- The heatmap pools men and women. The by-sex counts use the same test and the same 40-athlete minimum within each sex, so fewer sports qualify.
- The 95% test treats athletes as independent. Grouping athletes of the same nation, sex and Games within a sport, the clear count is 13 against 6. With 42 tests, about two could look clear by chance alone.
- Rates count athletes, not medals: every member of a medal-winning team counts, and all events within a sport are pooled.
- Football's older players may be a special case, because the men's tournament limits their number.
- Six sports with fewer than 40 athletes in either compared band are left out. The window stops at 2016 because later ages are approximated.

## Builds on
Round 003 showed that returning Olympians win more mainly because of who comes back. This round looks at age instead of experience, and shows which sports clearly favour the older athletes and which do not.
