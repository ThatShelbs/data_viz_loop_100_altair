# Recreation prompt

Build a top-down decision tree in Altair with the Slipstream theme. Each node is a circle whose horizontal position is a medal rate on a real percent axis.

**Athletes.** From `data/olympics.parquet` keep Summer rows, 1948-2016, without Art Competitions. Recode SCG and YUG to SRB, here and in `data/medal_table.parquet`. Make one row per athlete (`id`) per year, with first noc, sport, sex and age, the number of distinct events, and "won" = any medal that year. Keep 2000-2016 for the tree: 2000-2012 is the training set (42,620 athlete-Games), 2016 is the readout (11,179 athletes).

**Nine yes/no questions.**
- Past medal: first Summer medal since 1948 came in an earlier year.
- Past Games: first Summer Games since 1948 was in an earlier year.
- Country medal in the sport: the noc has any medal row in that sport four years earlier.
- Country 20: the noc's `total` in the Summer medal table four years earlier is 20 or more. (The table can differ from the medals in the athlete rows: Spain in 2012 has 20 in the table and 17 distinct event-medal pairs in the rows. Use the table for the tree.)
- Age 30 or older; age under 20 (missing age counts as 25); woman; more than one event.
- Host: noc is AUS, GRE, CHN, GBR, BRA for 2000, 2004, 2008, 2012, 2016.

**Tree.** At each group choose the question with the largest value of n_yes x (rate_yes - rate)^2 + n_no x (rate_no - rate)^2, using training rows only. Skip a question that leaves fewer than 300 training athletes on either side; past Games is therefore skipped among past medallists, who had all been before. Stop after three questions, or when a group has fewer than 2,500 training athletes. Apply the same splits to Rio.

**Result (Rio rate, Rio athletes; training rate for final groups).** All 16.6%, 11,179: past medal?
- No: 13.6%, 10,120: country medal in the sport?
  - No: 8.3%, 5,797: country 20? No: 6.4%, 4,554 (5%). Yes: 15.4%, 1,243 (17%).
  - Yes: 20.7%, 4,323: country 20? No: 15.5%, 1,964 (16%). Yes: 25.0%, 2,359 (25%).
- Yes: 45.1%, 1,059: age 30 or older? Yes: 40.5%, 556 (39%). No: 50.3%, 503 (55%).

**Layout.** Plot 1,200 by 740 px. x is the Rio rate, linear, 0 to 57%, ticks 0% to 50% by 10 at size 14, mist vertical gridlines, title "Share of the group that won at least one medal in Rio" (size 14). y is a hidden pixel scale, 0 at the top to 740. Node heights: root 50; second level 195; third level 350; the two children of the 8% node at 500; the two children of the 21% node at 625. The 40% and 50% nodes sit at 350.

**Marks.** Straight branches join node centres, slate, 2 px, 50% opacity, behind the nodes. At 56% of the way down each branch a white disc of area 900 carries "Yes" or "No", bold slate size 14. Circles have area proportional to Rio athletes, radius 46 px for the root. Groups that are split are solid slate; the six final groups are solid blue. Circles with a radius over 26 px show the whole-percent rate inside, bold white size 18: 17%, 14%, 8%, 21%, 6%. All other text has a 6 px white halo.

**Question labels** (bold ink size 16, line height 20), with slate size 14 counts:
- Root, to its right: "Won a Summer Olympic medal before?", beneath it "All 11,179 athletes in Rio".
- 14% node, to its upper right: "Did their country win a medal" / "in the sport at London 2012?"; to its left "10,120 athletes".
- 45% node, to its upper right: "Aged 30 or older?" at y 134, left edge 24 px right of the node centre; beneath it, from y 156, two slate lines "45% won a medal in Rio" / "1,059 athletes".
- 8% node, to its left, right-aligned: "Did the country" / "win 20 or more" / "medals in all" / "in London?"; to its right "5,797 athletes".
- 21% node, to its upper right: "Did the country win 20 or" / "more medals in all in London?", beneath it "4,323 athletes".

**Final-group labels**, beneath each circle and centred on it, except the 1,243 group, which is right-aligned to just past its circle's centre. First the rate in bold blue size 22 (not for the 6% group, which has it inside), then two slate lines of size 14: the count, and the training rate. In full: "4,554 athletes" / "2000-2012: 5%"; "15%", "1,243 athletes" / "2000-2012: 17%"; "15%", "1,964 athletes" / "2000-2012: 16%"; "25%", "2,359 athletes" / "2000-2012: 25%"; "40%", "556 athletes" / "2000-2012: 39%"; "50%", "503 athletes" / "2000-2012: 55%".

**Two notes**, left-aligned at x = 32.5%, heading bold ink size 17, body slate size 14 with line height 18.
- Heading at y 500, body from 525: "The questions had never seen Rio". "They were picked for how well they separated medallists from" / "the rest at the four Games of 2000-2012. In Rio, every final group" / "came within 5 points of its earlier rate."
- Heading at y 604, body from 629: "Experience alone did not make the tree". "“Been to the Games before?” was tried on all athletes, then on" / "those with no past medal, and was never picked. In Rio, returners" / "with no past medal won one 13% of the time, newcomers 14%."

**Title** (two lines): "Up to three yes-or-no questions sorted Rio’s Olympians" / "from a 6% medal rate to 50%"

**Subtitle** (two lines): "Every athlete at the 2016 Summer Games, split by age and past results. Further right means more of the group won a medal." / "Circle area shows the number of athletes; blue circles are the final groups. “2000-2012” is the rate of the same group at those four Games."

**Footer notes** (four lines, then the standard source line from `slipstream.finish`):
- "At each step the tree takes the question that best separates medallists in 2000-2012, stopping after three questions or when a group has fewer than 2,500 athletes in those years."
- "Nine questions were offered: past medal, past Games, country medal in the sport last time, country with 20 or more medals last time, 30 or older, under 20, woman, more than one event, host nation."
- "Every member of a medal-winning team counts as a medallist. Past medals and Games are Summer only, since 1948. Yugoslavia, Serbia and Montenegro, and Serbia count as one country."
- "Country totals come from the dataset’s medal table, which can differ from the medals recorded at the time: Spain has 20 for London in the table but 17 in the athlete rows."
