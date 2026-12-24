## Headline
In 1972 teenagers won 31 of 36 individual medals in women's swimming. In 2024 they won 5 of 42.

## The insight
Women's swimming used to be a teenagers' sport. From 1956 to 1980 they took more than 80% of individual medals at every Games: more than their share of the swimmers up to 1964, about their share from 1968. The break came between 1992 and 1996: teenage medals fell from 22 to 8, yet teenagers were still 60% of the 1996 swimmers. They kept qualifying but won far less often. By 2024 they were 30% of swimmers and won 12% of medals, all five going to two people. What changed is who stays: in 1972, 11 of 36 medals went to women who had been to an earlier Summer Games; in 2024, at least 38 of 42 did.

## So what
A swimmer who has not peaked by 19 is no longer finished. Experience now beats precocity, so systems that discard athletes at the end of their teens are discarding likely medallists.

## Evidence
Keys in `facts.json`:
- `medals_*`, `teen_*`, `adult_*` for 1972, 1992, 1996 and 2024
- `teen_medal_share_pct_*`, `teen_swimmer_share_pct_*`, and `by_games` for every Games
- `min_teen_medal_share_pct_1956_1980`: 81.8%, in 1976
- `returning_medals_1972`, `returning_medals_2024_at_least`
- `distinct_teen_medallists_2024`
- `teen_medal_pct_1976_without_east_germany`: the 1976 share falls from 82% to 71% without East Germany, so the pattern does not rest on that one team
- `men_*`: among men, teenagers won 15 of 36 in 1972 and 6 of 42 in 2024, so the two sexes have converged

## Caveats
- Individual pool events only; relays and open water are excluded. Tiles are medals, not people.
- Tokyo 2020 was swum in 2021, but the data dates ages to 2020. Adding a year cuts its teenage medals from 13 to 7. This is disclosed on the chart.
- Ages for 2020 and 2024 are approximated from date of birth. All medallists have a known age; 52 swimmers across all Games do not and are left out of the swimmer percentages.
- Some athletes received a new `id` after 2016, so the 2024 returning count is a minimum. The returning figure for 2020 is not quoted for the same reason.
- The data shows that winners now return more. It does not show why.

## Builds on
Nothing: this is the first round.
