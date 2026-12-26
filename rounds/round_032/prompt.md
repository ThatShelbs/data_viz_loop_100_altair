Build a labelled bubble chart, one circle per Olympic sport, comparing how often returning champions win again with how often a compatriot wins when the champion does not return. Use `src/slipstream.py` for the theme, colours, title block, footer and saving.

**Data.** From the main Olympics table drop Art Competitions and keep years from 1948. Take gold rows, one per athlete, Games and event. Keep only events (season, sport, event, year) with exactly one gold medallist. Link each title to the title in the same season with the identical event name at the next Games of that season; drop it if there is none with a single winner. This gives 3,566 linked titles. Then drop the 129 titles whose champion did not come back and whose country (after the recoding below) has no athlete in any event at that next Games; the 1980 and 1984 boycotts cause most of them. Keep a champion who came back even if the country was absent. This leaves 3,437 titles in 39 sports.

**Derived fields.** "Came back" is true if the champion has any row in the same event at that next Games. "Same" is true if the next winner has the same id. "Compatriot" is true if the next winner's NOC equals the champion's, after recoding URS, EUN and ROC to RUS, and FRG and GDR to GER (AIN stays separate). For each sport: x = 100 * same / titles whose champion came back; y = 100 * compatriot wins / titles whose champion did not come back; n = all its linked titles. Draw only sports with at least 20 titles in each of the two groups (17 sports). Overall, from all 39 sports: x = 23.1 (406 of 1,758), y = 23.6 (397 of 1,679).

**Canvas.** Square plot, 960 by 960 px. Both axes linear from 0 to 62, not niced, ticks every 10 from 0% to 60%. Horizontal gridlines only. Axis titles, 14 px: x "Champion came back: how often they won again"; y "Champion did not come back: how often a compatriot won".

**Marks, bottom to top.**
1. Diagonal line from (0, 0) to (62, 62), `slate`, 1.5 px.
2. Circles, area proportional to n, 0 to 1,500 square px at n = 645, white 1 px outline. `slate` at 40% opacity, except Boxing in `blue` and Cross-country skiing in `pine`, both at full opacity.
3. Dashed `ink` line (1.5 px, dash 5, gap 4) from (0, 23.6) to (23.1, 23.6) and down to (23.1, 0).
4. An `ink` diamond, size 230, white 1.5 px outline, at (23.1, 23.6).

**Circle labels.** 13 px `slate`, 5 px clear of the circle (10 px when above or below). Boxing and Cross-country skiing are bold 16 px in their own colour. Right of the circle: Boxing, Cycling, Diving, Gymnastics, Judo, Swimming, Weightlifting, Short-track skating (11 px lower than centre) and Shooting (6 px higher than centre). Left: Track and field, Biathlon. Above: Canoeing, Cross-country skiing, Fencing, Speed skating. Below: Alpine skiing, Wrestling. "Track and field" is the sport Athletics.

**Other text**, positions in axis units (x, y), left-aligned unless stated.
- (1.5, 59), top-aligned, bold 17 px `pine`: "The country is the better bet". Below it at (1.5, 57.3), 13 px `slate`, three lines: "Cross-country skiing: a returning champion won again" / "5 times in 50. When the champion did not" / "enter, a compatriot won 9 times in 32."
- (42, 18.9), top-aligned, bold 17 px `blue`: "The champion is the better bet". Below it at (42, 17.2), 13 px `slate`, three lines: "Boxing: a returning champion won again" / "16 times in 34. When the champion did" / "not enter, a compatriot won 13 in 140."
- (24, 1.8), bold 14 px `ink`: "All sports: 23%". (0.8, 25.2), same style: "All sports: 24%".
- (55.8, 57.6), right-aligned, 13 px `slate`: "Equally often".

**Title**, two lines: "When an Olympic champion leaves, a compatriot wins the next title" / "about as often (24%) as returning champions do (23%)"

**Subtitle**, two lines: "3,437 individual titles, Summer and Winter Games from 1948, each followed to the same event at the next Games." / "One circle per sport; larger circles are sports with more titles. Above the diagonal, the country did better without its champion than the champion did."

**Note**, five lines above the standard source footer: "Shows the 17 sports with at least 20 titles in each group; the overall figures use all 39 sports. Small sports are uncertain by 10 points or more." / "Came back means entered the same event at the next Games. Soviet and Russian teams count as one country, as do East, West and united Germany." / "Left out: 129 titles where the champion did not come back and the whole country was absent from the next Games, mostly because of boycotts." / "In sports with weight classes, a champion who changed class counts as not coming back." / "Handovers from 2014 to 2018 and from 2016 to 2020 are missing because event names change in the data. Shared golds and team events are excluded."
