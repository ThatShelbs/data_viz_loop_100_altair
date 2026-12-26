Build a Gantt timeline in Altair with the Slipstream theme (`src/slipstream.py`): one horizontal bar per long national winning streak in an Olympic event.

**Data.** From `data/olympics.parquet` keep rows with medal Gold, year up to 2016, year not 1906, sport not Art Competitions. Recode NOC EUN and RUS to URS; leave all other codes alone. For each event and year take the set of distinct winning NOCs. Within an event, walk through the years in which it has a gold. A gold shared between nations counts as a win for each of them; a gold shared by two athletes of one nation is one win for that nation. A nation's streak continues if it is among the winners at the next such year and otherwise ends there; that year is the fall year, and the first winning NOC alphabetically is the successor. A streak still running at the event's last year has no fall year. Keep streaks of 6 or more wins: 36 streaks, 27 with a fall year.

**Row order.** Fall year ascending, streaks without one last; ties by United States first, then first year, then original event name. One row each, 36 rows.

**Row labels.** Plain event names in ink, 12.5 px, right-aligned left of the plot, label limit 330. American rows show the event only; others add the nation in brackets, and the merged Soviet code reads "Soviet Union, Russia" where the streak runs past 1992. From top to bottom: Hammer, men; High jump, men; Platform diving, men; Ski jumping, normal hill, men (Norway); 4 x 100 m relay, men; Springboard diving, women; Rowing eights, men; Platform diving, women; Field hockey, men (India); Long jump, men; Decathlon, men; Fencing, team sabre, men (Hungary); Fencing, epee, men (Italy); 400 m hurdles, men; Fencing, sabre, men (Hungary); Pole vault, men; Springboard diving, men; Basketball, men; Shot put, men; 110 m hurdles, men; Gymnastics, team, women (Soviet Union); Gymnastics, floor, women (Soviet Union); Biathlon relay, men (Soviet Union); 4 x 100 m freestyle relay, men; Archery, women (South Korea); Pairs figure skating (Soviet Union, Russia); 400 m, men; 4 x 100 m medley relay, men; 4 x 400 m relay, women; Basketball, women; 100 m backstroke, men; 200 m backstroke, men; 3,000 m steeplechase, men (Kenya); Archery, team, women (South Korea); Springboard diving, women (China); Table tennis, singles, women (China).

**Size and axis.** Plot 960 px wide and 828 px tall (23 px per row). Shared linear year axis on top, domain 1887 to 2037, no grid, no title, ticks labelled 1896, 1912, 1928, 1936, 1948, 1956, 1976, 1984, 2000, 2016.

**Layers, back to front.**
1. A full-height rectangle from 1956 to 1976, mist at 0.6 opacity.
2. A 2 px horizontal rule from last win + 1 to the fall year. For unbroken streaks it has no length (it ends at 2017).
3. Bars 13 px high, corner radius 2, from first win - 1 to last win + 1.
4. White circles, size 16, at every winning year.
5. The number of wins, bold 12 px, right-aligned 7 px left of the bar.
6. End labels, 12 px, left-aligned 7 px right of the fall year (or of 2017), slate: successor nation, comma, fall year, for example "Ireland, 1928". Add " (Soviet boycott)" for the two Soviet streaks that fell in 1984. Unbroken streaks read "still unbroken in 2016". The four "Germany, 1960" labels are bold ink. NOC names come from `data/reference/noc.csv`, with URS as Soviet Union, USA as United States and GDR as East Germany.

Bars, rules and counts are blue for the United States and slate for other nations; the slate bars and rules have 0.5 opacity.

**Annotations.** Left-aligned, top baseline, line height 18. Headings are bold 17 px ink; body text is 13 px slate, starting one row lower and 2 px down.
- At year 1992, heading on the fourth row (ski jumping): "Rome 1960". Body, three lines: "Germany, entered as one team," / "ended four American streaks" / "at a single Games".
- At year 1889, heading on the 25th row (women's archery): "1956 to 1976". Body, four lines: "18 of the 27 long streaks that ended" / "did so in the shaded years. 13 were" / "American, and a European nation" / "ended 12 of those 13."

**Title, two lines.** "In 20 years, 13 long American winning streaks ended;" / "Germany broke four of them at Rome 1960"

**Subtitle, two lines.** "Every run of 6 or more straight Olympic golds by one nation in one event, 1896-2016. Blue: United States. Grey: other nations, named in brackets." / "White dots are golds, and the number counts them. Beside each bar: who won when the streak ended, and the year. Sorted by that year."

**Note, four lines, above the standard footer from `slipstream.finish`.** "Soviet Union, 1992 Unified Team and Russia are counted as one nation. Germany in 1960 was a joint East and West team." / "A gold shared with another nation counts as a win and keeps a streak alive: women's floor 1956, 1968 and 1980, and pairs skating 2002. No American streak has one." / "Only Games that held the event count, so cancelled Games do not break a streak. 1906 is excluded." / "Stops at 2016 because event names change in the data from 2018. An event renamed before then starts a new streak."
