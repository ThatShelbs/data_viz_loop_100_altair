Build one Altair chart with the shared Slipstream theme from `data/olympics.parquet`.

**Data.** Drop sport "Art Competitions", year 1906 and every year after 2016. Collapse to one row per athlete id, year and season, with "won" true if the athlete has any medal at that Games. Sort by id and year and number each athlete's Games 1, 2, 3 and so on (Summer and Winter counted together); also store the athlete's total number of Games. Keep only athletes whose first Games was in 1948-1996. For each stage n from 1 to 4 compute: the number of athletes; the medal rate of everyone at stage n (percent with "won"); and the medal rate at stage n of only those whose total exceeds n (the returners). Expected values: everyone 15.6, 21.7, 24.7, 24.9; returners 21.2, 29.7, 34.7 for stages 1 to 3; athletes 72,496, 21,412, 6,619, 1,933. Plot unrounded rates. The headline share is (returner rate at stage 1 minus everyone at stage 1) divided by (everyone at stage 2 minus everyone at stage 1), which is 91%. In percentage points, from unrounded rates, the total gain is 6.1: 5.6 from who comes back and 0.5 from the same athletes' change. The same split by season of debut gives 100% for Summer and 55% for Winter.

**Form.** A single panel, 1,120 by 560 px plot area. X is the stage number, linear, domain 0.72 to 4.35, no axis. Y is the medal rate, linear, domain 0 to 38, with gridlines and percent labels at 0%, 10%, 20% and 30% only, no axis title.

**Marks, back to front.** The first step (n = 1) is the key mark: heavy and fully opaque. The later steps (n = 2 and 3) are thin and at 40% opacity. For every step the blue line runs from (n, returner rate at n) to (n+1, everyone's rate at n+1), and the pine arrow stands at x = n, from everyone's rate up towards the returner rate, topped by a filled pine upward triangle.
1. Later steps: blue lines 2.5 px; arrow shafts 4 px, ending 0.94 points below the returner rate; triangles of size 180 centred 0.55 points below it, so shaft and head meet without overlapping.
2. First step: blue line 7 px; arrow shaft 12 px, ending 1.15 points below the returner rate; triangle of size 900 centred on that end.
3. Filled ink dots, size 150, fully opaque, at everyone's rate for stages 1 to 4.

**Labels.** Everyone's rate in bold 15 px, left-aligned, 0.05 x-units right of each dot: ink for stages 1 and 2, slate for stages 3 and 4. The returner rate in pine, centred 1.6 points above the returner rate: bold 18 px at stage 1, regular 14 px at stages 2 and 3. All with one decimal and a percent sign. Below the baseline, centred at each stage: bold ink 15 px at y = -2 "First Games", "Second Games", "Third Games", "Fourth Games"; slate 13 px at y = -4 "72,496 athletes", "21,412 athletes", "6,619 athletes", "1,933 athletes".

**Annotations.** Left-aligned, vertically centred, each a bold heading over slate text (the y given for the text is its first line). The first two have 18 px headings and 14 px text; the third is quieter, with a 14 px heading and 13 px text.
- Pine heading "Who comes back" at (0.76, 28.7); text at (0.76, 27.2), three lines: "5.6 of the 6.1-point gain (91%). The 21,412" / "who returned had already won more often at" / "their first Games: 21.2%, against 15.6% overall".
- Blue heading "Same athletes, next Games" at (1.3, 18.6); text at (1.3, 17.0), two lines: "0.5 of the 6.1 points: the same people went" / "from 21.2% to 21.7%".
- Slate heading "Later returners slip back" at (3.5, 33.4); text at (3.5, 32.1), two lines: "From 34.7% at their third Games" / "to 24.9% at their fourth".

**Title.** "Second-time Olympians win medals more often, but 91% of the gain is who comes back"

**Subtitle, two lines.** "Share of athletes winning at least one medal at their first, second, third and fourth Olympics. Athletes who debuted 1948-1996, followed to 2016." and "Black dots: everyone competing at that stage. Green arrows: the jump when only those who will return are counted. Blue lines: those same athletes at their next Games."

**Note, two lines above the standard source footer.** "A medal in any event counts, team events included. Art Competitions are excluded. By season of debut, the share from who comes back is 100% for Summer and 55% for Winter." and "Medallists are likelier to return, so some lucky first results fade; that can hide a real gain from experience. The split describes averages, not causes."

Use the `finish` and `save` helpers for the title block, footer and export. No legend.
