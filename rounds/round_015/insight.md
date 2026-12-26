## Headline

About 3 in 4 Olympic flag changes happened because the country changed, not the athlete

## Insight

From 1896 to 2016, Olympians turned up for a different team than at their previous Games 1,672 times. In 1,279 cases (76%) the state itself had split, merged, been renamed or been suspended. The end of the Soviet Union alone accounts for 529, and Germany's division and reunion for 400. Only 393 changes (24%), made by 389 athletes, were personal switches between countries. That is about 3 in every 1,000 Olympians. Of those switches, 36% were made by athletes leaving a Soviet or ex-Soviet team.

## So what

Counting athletes with two flags greatly overstates how often athletes trade nationality. Any debate about eligibility rules should first remove the redrawn borders; what is left is small, and more than a third of it starts in one region.

## Evidence

Keys in `facts.json`: `changes`, `athletes`, `all_athletes`, `redrawn`, `redrawn_pct`, `switched`, `switched_pct`, `switched_athletes`, `switched_athletes_per_1000`, `redrawn_soviet`, `redrawn_german`, `switched_from_ex_soviet`, `switched_from_ex_soviet_pct`, `redrawn_pairs`, `switched_pairs`.

## Caveats

- The split is a rule applied to pairs of team codes, not a record of motives. Any move from the Soviet Union or Unified Team to a former Soviet republic counts as the country changing, even if the athlete also chose a new home. The same holds for Yugoslavia and Germany. Every pair and its class is in `facts.json`.
- One athlete can count more than once: Soviet Union to Unified Team to Russia is two changes.
- Only changes between two Games an athlete entered are visible. Someone who switched before a first Olympics is not counted, so the figure is not a count of all naturalised Olympians.
- The window stops at 2016 because at least 1,000 returning athletes have a new id from 2018.
- Art Competitions are excluded. Rows without a known team are excluded.

## Builds on

Nothing directly.
