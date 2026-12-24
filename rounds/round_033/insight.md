## Headline

Guessing an Olympian's sport from body size works 58% of the time for extreme builds, 16% for average builds

## Insight

Put 47,403 Summer Olympians of 1992-2016 on a map of height and weight, and guess the most common sport in each cell. Around the average build the guess is right for 15% of men and 17% of women: the very middle cell holds athletes from 34 of the 35 men's sports and all 36 of the women's. In the drawn cells at least three standard deviations out, it is right for 53% of men and 71% of women: the most common sport there is always basketball, throwing, wrestling, boxing, weightlifting or gymnastics. But 18 cells in neither group also reach 50% or more. Over all drawn cells the guess is right about 22% of the time.

## So what

Height and weight are a weak clue to the sport of an Olympian of average build, and a much stronger one for an Olympian of extreme build. Knowing only an athlete's size, you would name the wrong sport about five times in six in the middle of the map, but be right more often than not in its extreme cells.

## Evidence

Keys in `facts.json`: `average_right_pct`, `extreme_right_pct`, `athletes_with_size`, `coverage_pct`, and for `M` and `F`: `average_right_pct`, `extreme_right_pct`, `average_athletes`, `extreme_athletes`, `extreme_athletes_not_drawn`, `other_hexagons_half_right_or_more`, `central_hexagon_groups`, `groups`, `all_right_pct`. For both sexes together: `extreme_athletes_all_cells`, `extreme_athletes_not_drawn`, `extreme_not_drawn_pct`, `extreme_right_pct_all_cells`, `other_hexagons_half_right_or_more`. Keys ending `_leave_one_out` repeat the test guessing each athlete only from the others in the cell.

## Caveats

- The extreme figures cover drawn cells only. Cells with fewer than 20 athletes are left out, which removes 579 of the 1,297 athletes of extreme build (45%): 290 of 792 men and 289 of 505 women. With those cells included the best guess is right 65% of the time, or 57% when each athlete is guessed only from the others in the cell, so the finding holds.
- The share is the hit rate of the best single guess, so sports with many athletes are named more often. It does not say which sport a body is best suited to.
- The drawn extreme cells are small (20 to 47 athletes each). Guessing each athlete only from the others lowers the extreme figure from 58% to 57% and leaves the average figure at 16%.
- Track and field is split into running, walking, jumping, throwing and combined events, because its bodies differ so much. Other sports are kept as recorded.
- Each athlete counts once, at the first Games in the period; an athlete entered in several disciplines counts in the first event alphabetically.
- Height and weight are known for 92% of athletes. The window stops at 2016 because coverage collapses from 2020.
- Extremeness adds the height and weight deviations as if independent. Undrawn cells hold 1.6% of all men and 2.3% of all women.

## Builds on

Round 2 showed how height matters within a weight class, and round 20 compared average heights by sport. This round asks how much height and weight together tell you about the sport itself.
