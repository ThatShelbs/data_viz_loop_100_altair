Recreate a phase diagram: one large panel beside a three-by-three grid of small ones, showing which nation tops the medal table under every way of valuing silver and bronze. Use the Slipstream theme, `finish` and `save`.

**Data.** Use `medal_table`. Drop year 1906 and noc MIX. Sum gold, silver and bronze by year, season and noc, which merges the 1956 Stockholm equestrian events into Melbourne. Remove Art Competitions: from `olympics`, take rows with that sport and a medal, keep one row per year, event, noc and medal, and subtract one medal of that colour from that nation's Summer total for each. This leaves 55 Games.

**Scoring.** A nation's score is gold + s × silver + b × bronze, with s and b from 0 to 1 and b no greater than s. The valid schemes form a triangle with corners (s, b) = (0, 0), (1, 0) and (1, 1). If some nation has the highest score, ties included, at all three corners, the Games is unchanged (45). Otherwise it is changed (10). For each changed Games, the lead is the nation with most golds and the chaser is the only other nation that leads anywhere inside the triangle. The chaser's region is the triangle clipped by the straight line where the two scores are equal; compute the crossing points on the triangle's edges exactly.

The ten, as lead then chaser: Athens 1896 United States 11-7-2, Greece 10-18-19; Stockholm 1912 United States 25-19-19, Sweden 23-25-17; Tokyo 1964 United States 36-26-28, Soviet Union 30-31-35; Lake Placid 1980 Soviet Union 10-6-6, East Germany 9-7-7; Sarajevo 1984 East Germany 9-9-6, Soviet Union 6-10-9; Lillehammer 1994 Russia 11-8-4, Norway 10-11-5; Salt Lake City 2002 Norway 13-5-7, Germany 12-16-8; Beijing 2008 China 48-22-30, United States 36-39-37; Vancouver 2010 Canada 14-7-5, United States 9-15-13; Sochi 2014 Norway 11-6-10, Russia 10-10-9.

**Every panel.** x is 100 × s and y is 100 × b, both linear from 0 to 100, no gridlines, labels with a percent sign. Draw the whole triangle as a filled `blue` polygon with no stroke, then the chaser's region as a filled `pine` polygon on top. Above them, draw round points with `white` fill and a 1.5 px `ink` stroke, not clipped at the edges. The upper-left half stays white and holds text. The panel title is the city and year, bold `ink`, left-aligned with the plot, 8 px above it.

**Large panel, left: Beijing 2008.** 610 by 610 px, title 17 px. Ticks at 0, 25, 50, 75 and 100%, 12 px, with y labels 12 px from the axis. Axis titles: "Value of a silver, as % of a gold" and "Value of a bronze, as % of a gold". Points of size 110 at (0, 0), (100, 100), (66.7, 33.3), (60, 20) and (50, 25). The tie line runs from (50, 50) to (70.6, 0); blue is to its left.

Text, by position in axis units, middle baseline:
- Left-aligned at x 2: "China 48-22-30" at y 97, 17 px bold `blue`; "Leads if a silver is worth less than 50% of a gold," at 92.5 and "whatever a bronze is worth" at 89.2, 13 px `slate`; "United States 36-39-37" at 81, 17 px bold `pine`; "Leads if a silver is worth more than 71% of a gold," at 76.5 and "whatever a bronze is worth" at 73.2, 13 px `slate`; "Blank half: a bronze would be" at 60 and "worth more than a silver" at 57, 12 px `slate`.
- Centred, 20 px bold `white`: "China leads" at (35, 13); "United States" at (80, 52) and "leads" at (80, 47.5).
- 13 px `white`: "Golds only" left-aligned at (9, 3); "3-2-1 points" left-aligned at (69, 33.3); "5-3-1" right-aligned at (58, 20); "4-2-1" right-aligned at (48, 25).
- "All medals equal", 13 px `ink`, right-aligned at (96, 100).

**Small panels, right.** 168 by 168 px each, three per row in date order: 1896, 1912, 1964; 1980, 1984, 1994; 2002, 2010, 2014. Gaps are 26 px across and 16 px down, with 48 px between the grid and the large panel. Titles 13 px. Ticks at 0, 50 and 100%, 11 px, y labels 9 px from the axis, no axis titles. Points of size 34 at (0, 0), (66.7, 33.3) and (100, 100). Inside the top left at x 2, top baseline, 11 px bold: the lead's name and medals in `blue` at y 100, the chaser's in `pine` at y 89.

**Title, two lines:** "How you weigh silver and bronze changes who tops" / "the medal table at only 10 of 55 Olympics"

**Subtitle, two lines:** "These are the ten. Every point in a triangle is one way to score medals, from golds only (bottom left) to all medals equal (top right)." / "Blue: the nation with most golds leads. Green: another nation overtakes it. Medals are listed as gold-silver-bronze."

**Note, three lines above the standard footer:** "All 55 Summer and Winter Games, 1896-2026, without the 1906 Games. At the other 45, no scoring puts a different nation ahead, though the leader is sometimes tied." / "Norway and Sweden won identical medals in the winter of 1948. A silver counts at most as much as a gold, a bronze at most as much as a silver." / "Small panels: same axes; dots mark golds only, 3-2-1 points and all medals equal. Medals are as recorded in this dataset; official tables can differ after disqualifications. Art Competitions are left out."
