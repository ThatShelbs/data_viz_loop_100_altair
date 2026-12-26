Build a pair of two-ring sunburst charts, side by side, comparing what athletes from the smallest and the largest Summer Olympic teams compete in. Use Altair with the Slipstream theme and only `data/olympics.parquet`.

**Data.** Keep Summer rows from 2000 to 2016 inclusive and drop country codes ROT and IOA. Remove duplicates on athlete id, games and event. Team size is the number of distinct athlete ids for one country code at one Games. The small group is every row from teams of 5 or fewer; the large group is every row from teams of more than 100. The four sprints are the events "Athletics Men's 100 metres", "Athletics Women's 100 metres", "Swimming Men's 50 metres Freestyle" and "Swimming Women's 50 metres Freestyle".

**One event per athlete per Games.** Within each group, count rows per event. For each athlete at each Games keep one row: a sprint if they entered one, otherwise their event with the highest count in that group, ties broken alphabetically by event name. The small group has 1,087 athletes in 312 teams, the large group 36,910 athletes in 153 teams. The sprint share is the share of kept rows that are sprints: 33.4% and 1.5%.

**Angles.** One full turn is the whole group, starting at 12 o'clock and running clockwise. The inner ring has one segment per sport: Athletics first, then every other sport by number of athletes descending, with Swimming last. The outer ring splits each sport into events by number of athletes descending (ties alphabetical), except that Athletics starts with the men's 100 metres then the women's 100 metres, and Swimming ends with the men's 50 metres freestyle then the women's 50 metres freestyle. The four sprints therefore meet at 12 o'clock.

**Canvas and geometry.** One plot 1,280 wide by 700 tall in pixel coordinates, y pointing down, no axes. Circle centres are at x 330 (small) and x 950 (large), y 355. Inner ring radius 92 to 184, outer ring 186 to 262. All segments have white strokes: 1.2 px on the inner ring, 0.5 on grey outer segments, 1 on the sprints.

**Colour.** Inner ring in slate at 38% opacity for Athletics and Swimming and 16% for all other sports. Outer ring in slate at 22% opacity, except men's sprints in solid blue and women's sprints in solid pine.

**Text.** All centred, ink unless stated.

- Above each circle at y 14, bold 18 px: "Teams of 1 to 5 athletes" and "Teams of more than 100 athletes". At y 38, slate 13 px: "1,087 athletes in 312 teams" and "36,910 athletes in 153 teams".
- In each hole, bold 42 px at 12 px above centre: "33%" and "1.5%". Under it, slate 13 px in two lines at 20 and 37 px below centre: "ran or swam one" / "of four sprints".
- On the inner ring, sports with at least 3% of the group are labelled. Above 12%, bold 14 px horizontal lines centred in the segment with the rounded share beneath: "Track / and field / 53%" and "Swimming / 22%" on the left, "Track / and field / 16%" on the right. Smaller ones are 11.5 px, set along the radius and turned so they never read upside down: Judo, Shooting, Weightlifting on the left; Rowing, Cycling, Hockey, Volleyball, Football, Sailing, Canoeing, Gymnastics, Shooting, Handball, Basketball, Water polo, Judo and "Swimming 8%" on the right. Athletics is always shown as "Track and field".
- Inside the four coloured segments of the left circle, white bold 13 px, three lines 17 px apart, centred in the segment and moved left by 5 px times the sine of its mid-angle: "Men's / 100 m / 11%", "Women's / 100 m / 9%", "Men's / 50 m / 7%", "Women's / 50 m / 6%".
- Over the right circle at y 61, bold 13 px blue: "The same four sprints", with a 1.5 px blue vertical line under it from y 71 to y 89, pointing at the coloured slivers.
- Under the circles at y 651, bold 15 px: "0.6% won a medal, none of them in a sprint" (left) and "21% won a medal" (right). At y 674, slate 13 px: "204 of the 312 teams had at least one sprinter" (left) and "They entered 337 different events; the smallest teams entered 162" (right). The medal share is distinct athletes per Games with any medal divided by athletes in the group.

**Title, two lines:** "A third of athletes from the tiniest Olympic teams enter one of four sprints;" / "from the biggest, it is 1.5%"

**Subtitle, three lines:** "Athletes at the Summer Games, 2000-2016, by the sport (inner ring) and event (outer ring) they entered. Angle shows the share of athletes." / "The four sprints: 100 metres on the track and 50 metres freestyle in the pool, men's (blue) and women's (green)." / "Why 2000-2016: in the smallest teams the sprint share was 11% in 1992 and 13% in 1996, then jumped to 30% in 2000. The count stops at 2016 because many later rows have no country code."

The three percentages in the last subtitle line are the small group's sprint share computed the same way for each of those Games alone (teams of 5 or fewer, one event per athlete, events ranked within that Games), rounded to whole numbers.

**Note, two lines above the standard source footer:** "Each athlete counts once per Games. Anyone in several events is placed in a sprint if they entered one, otherwise in their event with the most athletes from that group." / "A team is a national Olympic committee's athletes at one Games. Teams of 6 to 100 are not shown. Independent and refugee athletes are left out. Sports under 3% are not labelled."

Add title, subtitle and note with `slipstream.finish` and save with `slipstream.save`.
