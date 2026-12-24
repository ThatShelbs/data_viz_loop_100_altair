## Headline

When Olympic boxers come back in a new weight class, 91% of the time it is a heavier one

## Insight

In men's Olympic boxing from 1952 to 2016, 700 returns can be compared class to class. In 394 the boxer stayed in his class, in 279 he moved up and in only 27 he moved down. So 306 returns changed class, and 91% of those went up. Moving up did not go with fewer medals: 20.4% of those who moved up won a medal at the later Games, against 20.8% of those who stayed. Yet they had the weaker record beforehand: 18.6% had won a medal at the earlier Games, against 26.4%.

## So what

A weight class is a stage in a boxer's career, not a fixed home. Boxers aged 20 or under moved up in 52% of returns; those aged 25 or over, in 24%. A coach planning for the next Games should expect a young boxer to outgrow his class, and need not read the move as a step down in medal chances.

## Evidence

Keys in `facts.json`: `returns`, `boxers`, `up`, `same`, `down`, `changed_class`, `up_pct_of_changes`, `medal_pct_next`, `medal_pct_before`, `medal_gap_up_minus_same_ci95`, `medal_pct_next_same_past_record`, `young_up_pct`, `old_up_pct`, `left_out`.

## Caveats

- Only boxers who qualified again are seen. Those who changed class and did not return to the Games are missing, so the medal comparison is not the effect of moving up.
- The medal gap between the two groups is -0.4 points, with a 95% interval of about -6.6 to +5.8, so a modest difference either way cannot be ruled out.
- A return is a pair of consecutive appearances by one athlete id, not always four years apart. A boxer with three Games counts twice.
- 17 returns are left out because the boxer had no free choice: his old class was not held at the later Games, or he was a heavyweight before 1984, when super-heavyweight was split off.
- Classes are compared by name and order. The exact limits shifted slightly over the years. Light-flyweight has existed since 1968.
- The weights shown are the median weight recorded for boxers in each class, not the official limit.
- It starts in 1952, when light-welterweight and light-middleweight first appear, and stops at 2016 because many returning athletes have a new id in the data from 2018. Women's boxing (2012 and 2016 only) is excluded.

## Builds on

Round 39 showed how often earlier medallists win again; this round asks what happens when the athlete changes event between Games.
