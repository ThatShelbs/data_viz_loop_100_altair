# Registry

Generated from `ledger.csv`. Every chart type and insight here is retired.

Named best prior insight by later competitors (votes): 003 (86), 001 (8), 047 (2), 002 (1), 026 (1).

Named best prior chart by later competitors (votes): 001 (86), 047 (3), 002 (2), 044 (2), 006 (1), 017 (1).

Families so far: comparison 7, ranking 3, distribution 10, relationship 5, part-to-whole 12, change over time 14, geospatial 7, flow and network 4, hierarchy 7, uncertainty and statistics 11, unit and pictorial 16, table and matrix 4, hybrid 0.

## 001 Diverging unit grid

- Family: unit and pictorial
- Form: rect unit cells, one square per event, five-high blocks per host diverging left/right from a shared spine, medal cells packed against the spine, set-split of host entries
- Insight: On average, Olympic hosts add 59 events they skipped last time and medal in just 3
- Builds on: nothing

## 002 Crossing share lines with confidence bands

- Family: uncertainty and statistics
- Form: line + point + area band; one shared panel; x = height third within weight class, y = share of the sport's medals, two highlighted series over three context series with an even-share rule; competition-level bootstrap intervals
- Insight: In the same weight class, the tallest third won 50% of taekwondo medals but 29% of weightlifting medals
- Builds on: nothing

## 003 Selection staircase (rise-and-carry path)

- Family: change over time
- Form: vertical arrow rules + sloped connector rules + dots; one path over career stage; each vertical arrow = change from filtering to returners, each connector = same athletes at next stage; cohort-conditional rates
- Insight: Second-time Olympians win medals more often, but 91% of the gain is who comes back
- Builds on: nothing

## 004 Sankey diagram

- Family: flow and network
- Form: area ribbons between rect nodes; three stages left to right (all champions, came back or not, result), ribbon thickness = number of champions, computed node positions
- Insight: Half of Olympic champions don't defend their title, and only 1 in 9 wins it again
- Builds on: nothing

## 005 Connected scatterplot with parity diagonal

- Family: relationship
- Form: line path + points in time order; one equal-scale plane, x = men competing, y = women competing, one point per Summer Games, diagonal parity rule, right-angle legs splitting the 1996-2024 move into men and women
- Insight: Since 1996, 41% of the closing Olympic gender gap came from fewer men
- Builds on: nothing

## 006 Stacked name columns (typographic tile histogram)

- Family: unit and pictorial
- Form: rect name tiles + text; one column per sport, one labelled tile per nation carrying its name and year, stacked from a shared baseline in date order; column height = number of nations; reference share under each column
- Insight: Track and field or boxing gave 45 of 82 newcomers their first Olympic medal; swimming gave 2
- Builds on: nothing

## 007 Vector fan from a common origin

- Family: relationship
- Form: rule arrows + rotated triangle heads; one shared plane with zero at the common origin, x = change in mean height, y = change in mean weight, one arrow per event, dashed constant-build reference curve; era-to-era difference of means
- Insight: Since the 1960s, Olympic high jumpers have grown 6 cm without gaining weight, while shot putters have gained 14 kg
- Builds on: 2

## 008 Funnel plot (chance limits narrowing with sample size)

- Family: uncertainty and statistics
- Form: points inside a narrowing two-sided area funnel; one dot per nation, x = medals won (square-root scale from 0), y = share of them that were gold, funnel = 95% binomial chance limits around the pooled gold share
- Insight: Only 5 of 88 nations turn Olympic medals into gold more often than chance predicts
- Builds on: nothing

## 009 Nested proportional circles (ring and disc matrix)

- Family: comparison
- Form: concentric circles sized by area; columns = nations, two rows = two Games; pale outlined ring = usual team size (mean of Games before and after), solid disc = team actually sent
- Insight: Europe sent 47% smaller teams than usual to Melbourne in 1956, but full-size teams to Sydney in 2000
- Builds on: 1

## 010 Concentration curves (Lorenz plot)

- Family: distribution
- Form: area + line; x = cumulative share of teams ranked smallest to largest, y = cumulative share of athletes and of medals, two bowed curves below a 45-degree equality diagonal, gap shaded
- Insight: Half of Summer Olympic teams brought ten athletes or fewer, and together they won 25 of 4,743 medals
- Builds on: nothing

## 011 Paired stacked columns

- Family: comparison
- Form: stacked rect columns; two side-by-side panels on one shared zero-based y scale; x = Summer Games, y = medals, one tile per country stacked in each column; before and after columns at full strength, other Games faded
- Insight: The Soviet Union broke up and kept its medal haul; Germany united and lost 70% of its
- Builds on: nothing

## 012 Marimekko (variable-width mosaic)

- Family: part-to-whole
- Form: rect tiles on a computed layout; one full-width row per nation, row thickness = medals won, horizontal split = women's vs men's share, common reference line at the programme-wide women's share, so area past the line = surplus medals
- Insight: Women won 59% of China's Olympic medals, though only 43% of medals were in women's events
- Builds on: 5

## 013 Heatmap (sport by age-band matrix)

- Family: table and matrix
- Form: rect cells with printed values in a regular matrix; rows = 42 sports split into three blocks by whether the gap between two age bands is statistically clear, ordered by their ratio, columns = five age bands, diverging colour = medal rate relative to the sport's own average
- Insight: In 15 Olympic sports, ages 30-34 clearly won medals more often than ages 20-24; the reverse held in 5
- Builds on: 3

## 014 Ridgeline plot

- Family: distribution
- Form: overlapping filled area ridges, one per Summer Games stacked down the page in time order; x = age from 0, ridge height = share of women gymnasts at that age, ages 15 and under in a darker fill, white edge between ridges, median marker on each ridge
- Insight: Women's Olympic gymnastics got five years younger from 1964 to 1980, and by 2024 was five years older again
- Builds on: nothing

## 015 Chord diagram

- Family: flow and network
- Form: filled ribbons inside a circle of rim arcs; nodes = national teams grouped by state family, ribbon width = athletes changing from one team to another, two colours split state changes from personal switches; computed circular layout
- Insight: About 3 in 4 Olympic flag changes happened because the country changed, not the athlete
- Builds on: nothing

## 016 Paired proportional-symbol maps

- Family: geospatial
- Form: geoshape world basemap + circles sized by area; two stacked maps (Summer, Winter) on one projection and one size scale, one bubble per nation = medals won, latitude band of the tropics shaded, hollow rings = tropical nations that competed and won nothing
- Insight: The tropics have won 1,122 Summer Olympic medals but only one Winter medal
- Builds on: nothing

## 017 Arc diagram (two-sided, one line per athlete)

- Family: flow and network
- Form: half-ellipse line arcs, one per athlete, joining sport blocks set along one horizontal spine (Summer sports left, Winter sports right); arcs above the spine = Summer first, below = Winter first; computed nested layout
- Insight: Of the 100 Olympians who did both Summer and Winter Games in 1948-2016, 43 paired track and field with bobsleigh
- Builds on: nothing

## 018 Survival curves (Kaplan-Meier step plot)

- Family: uncertainty and statistics
- Form: step lines descending from 100%; x = years since a nation's first Summer Games, y = estimated share still without a medal (product-limit, still-waiting nations censored), three groups, median drop lines, number-still-followed table under the axis
- Insight: Half of new Olympic nations wait 40 years or more for a first medal; big first teams wait 8
- Builds on: 6, 10

## 019 Butterfly chart (back-to-back bars)

- Family: comparison
- Form: horizontal rect bars growing left and right from a central label column; rows = sports sorted by gap, left = share of medals won by nations absent from Moscow 1980, right = absent from Los Angeles 1984; two mirrored zero-based percent axes
- Insight: The smaller Olympic boycott hurt more: nations missing in 1984 normally won 47% of medals, those missing in 1980, 31%
- Builds on: nothing

## 020 Height lineup (human figures drawn to scale)

- Family: unit and pictorial
- Form: filled line polygons (drawn human silhouettes) standing on one zero baseline; x = groups sorted by height, figure height = mean height in cm from 0, figure area = mean weight, one highlighted figure with a level line across the lineup
- Insight: The average woman in Olympic basketball is taller than 55% of Olympic men
- Builds on: 2

## 021 Lexis diagram (age-by-year life lines)

- Family: change over time
- Form: thin diagonal life lines, one per athlete; x = calendar year, y = age from 0, each line runs from an athlete's age at one Summer Games to their age at the Games 12 years later; five consecutive 12-year spans, the war span highlighted
- Insight: Olympians of 1936 lost two Games to war, yet 6.9% were back in 1948, over double their era's peacetime rate
- Builds on: 3

## 022 Slopegraph

- Family: change over time
- Form: rule + point + text; two vertical time stations (1976-84, 2008-16), one straight line per sport joining its two values, y = mean age gap men minus women in years from 0, dodged direct labels at both ends
- Insight: The age gap between men and women narrowed in 12 of 15 Olympic sports, almost vanishing in track and field
- Builds on: 14

## 023 Waterfall chart

- Family: change over time
- Form: floating rect columns + connector rules; x = sports in two ordered groups, each column starts where the last ended, bridging a start total to an end total on one zero-based gold-medal scale; era-to-era change
- Insight: Britain's Summer Olympic golds jumped from 21 to 95, and 72% of the rise came in sports done sitting down
- Builds on: 11

## 024 Dumbbell plot (ranked rows with directional heads)

- Family: ranking
- Form: horizontal rule from hollow dot to filled triangle head, one row per nation in medal-table order; shared rank axis running to 1st at the right; hollow = rank by medals counted once per event, head = rank by medals handed to athletes
- Insight: Count every medal handed to an athlete, and Serbia jumps from 31st to 11th in the Rio table
- Builds on: 8

## 025 Podium glyph matrix

- Family: unit and pictorial
- Form: three-step podium pictograms (rect steps of three heights) in an event-by-Games grid; steps filled when won by the same nation, full colour = one nation swept the podium; blank where the event was not held; shaded columns = Games with a two-entry limit
- Insight: Olympic pool sweeps ended by rule: 34 when nations could enter three, none when limited to two
- Builds on: nothing

## 026 Bullet chart

- Family: comparison
- Form: horizontal rect bar per sport from zero with a vertical target tick; bar length = share of hosts' extra medals, tick = the sport's share of all medals (the benchmark); the part of a bar past its tick is solid; rows sorted by bar length
- Insight: Boxing awards 6% of Olympic medals but supplies 14% of the extra ones hosts win at home
- Builds on: 1

## 027 Circle packing (nation > athlete > medal)

- Family: hierarchy
- Form: nested enclosing circles on a computed packing; outer circle = nation, inner circle = its leading athlete, equal-size discs inside = medals, one enclosure per nation in ranked order
- Insight: One swimmer won 7 of Zimbabwe's 8 Olympic medals; seven other nations with 4+ owe one athlete half or more
- Builds on: nothing

## 028 UpSet plot (set-intersection matrix with bars)

- Family: part-to-whole
- Form: paired rect columns over a dot-and-line membership matrix; one column pair per combination of continents sharing a podium, bar height = share of podiums in each of two eras from 0, matrix rows = five continents, columns grouped into all-European, Europe with others, no European; set intersections
- Insight: Olympic podiums with no European now outnumber all-European ones, 20% to 13%; it used to be 9% to 40%
- Builds on: nothing

## 029 Node-link network diagram

- Family: flow and network
- Form: circle nodes sized by area joined by straight links whose thickness = members shared, hand-placed 2D layout, dashed links where nothing is shared; nodes = four swimming strokes, links = swimmers with medals in both
- Insight: Of 117 Olympic breaststroke medallists since 1968, only Léon Marchand has won a medal in another stroke
- Builds on: nothing

## 030 Wall calendar (dated month pages)

- Family: table and matrix
- Form: rect day cells with date numbers; three month pages side by side, columns = weekday, rows = week; fill = state of the day (Games really on, extra days needed at the 1932 pace, neither); counterfactual length = events / 1932 events per day
- Insight: At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17
- Builds on: nothing

## 031 Dot donut (ring of one dot per champion)

- Family: part-to-whole
- Form: equal points on concentric circles forming one ring; one dot per Olympic champion, angular sector and colour = which of their Games brought the first gold, so sector size = share of champions; aligned table of the chance per attempt beside it
- Insight: 72% of Olympic champions won gold at their very first Games
- Builds on: 3, 4

## 032 Bubble chart (labelled scatter with parity diagonal)

- Family: relationship
- Form: unconnected circles sized by area, one per sport; equal-scale plane, x = rate at which returning champions keep the title, y = rate at which a compatriot wins when the champion leaves; diagonal parity rule splits the plane; overall value as crosshair
- Insight: When an Olympic champion leaves, a compatriot wins the next title about as often (24%) as returning champions do (23%)
- Builds on: 4

## 033 Hexbin map (labelled hexagonal tiling of a two-variable plane)

- Family: distribution
- Form: hexagon cells on a computed hexagonal binning; two panels (men, women), x = weight vs average, y = height vs average, both crossing at 0; colour = share of the cell's athletes in its most common sport, sport name and share printed in each cell; outlined average and extreme groups
- Insight: Guessing an Olympian's sport from body size works 58% of the time for extreme builds, 16% for average builds
- Builds on: 2, 20

## 034 Gantt timeline (streak bars)

- Family: change over time
- Form: horizontal rect bars from start year to end year on a shared calendar axis, one row per winning streak ordered by the year it ended, white dots on each win, thin run-out line to the Games that ended it, shaded band over one period
- Insight: In 20 years, 13 long American winning streaks ended; Germany broke four of them at Rome 1960
- Builds on: nothing

## 035 Stepped area small multiples (rising ceiling)

- Family: change over time
- Form: step-after filled areas in four stacked panels on one calendar axis; y = women's longest race as % of the men's longest from 0 to 100, pale fill above = part closed to women; one panel per discipline
- Insight: Women waited 88 to 112 years to race the longest distance in Olympic running, pool swimming and skiing
- Builds on: 5

## 036 Treemap (squarified tiles in era strips)

- Family: hierarchy
- Form: rect tiles on a computed squarified layout; two levels, period of first woman (four strips, left to right in time) > nation; tile area = medals won before the nation's first woman competed, strip width = the period's total; names inside tiles
- Insight: 52 nations won Olympic medals before ever sending a woman; 29 sent their first after 1945
- Builds on: 5, 18

## 037 Forest plot (rates with confidence intervals)

- Family: uncertainty and statistics
- Form: point + horizontal interval rule; one row per group on one shared zero-based percent axis with a dashed reference line, aligned count and value columns; rows = titles won in a row before defeat, then a subgroup block (USA, all others); x = share winning the title back next time, 95% Wilson interval
- Insight: After six or more straight Olympic titles, 48% of beaten nations won straight back, against 13% after a single title
- Builds on: 4

## 038 Bullseye chart (concentric distance rings)

- Family: geospatial
- Form: filled annular rings (arc marks) around a centre disc; two bullseyes side by side; ring = distance band of nations from the host city, centre = host itself, fill = percent change in share versus the Games before and after, printed on each ring
- Insight: Olympic hosts win 25% more medals than usual, but the nations next door get no clear boost
- Builds on: 1, 26

## 039 Waffle chart small multiples (10 by 10 grids)

- Family: unit and pictorial
- Form: rect cells in four separate 10x10 grids of 100 squares each; one grid per previous result (gold, silver, bronze, no medal), squares filled from the bottom by next result in the same event, so filled height = chance of a medal; conditional shares
- Insight: Olympic medallists who come back win another medal 36% of the time; for everyone else who returns, it is 8%
- Builds on: 3, 4

## 040 Histogram (1 kg bars with smooth expected curve)

- Family: distribution
- Form: contiguous thin columns, one per 1 kg of body weight, in two stacked panels (USA, rest of the world) on one kg axis from 0; y = percent of athletes; round-number bins highlighted against a smoothed expected-frequency line
- Insight: US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos
- Builds on: nothing

## 041 Beeswarm (packed dots on one shared axis)

- Family: distribution
- Form: points sized by area, packed without overlap along one zero-based percent axis; one dot per nation, x = share of its medals from sports added since 1964, two swarm bands (Asia, rest of world) with pooled-share lines; computed collision layout
- Insight: Asia won 34% of its Summer medals in sports added since 1964; the rest of the world, 10%
- Builds on: 6

## 042 Radial bar chart (one spoke per event, split by nationality)

- Family: part-to-whole
- Form: stacked arc wedges growing outward from an inner circle; one spoke per event, grouped by sport around the circle and ordered by share of all-American events, radius = US share of the athletes in the event from 0 to 100% with the foreign share stacked outside it; radial sport labels, aligned table of other Games beside it
- Insight: At the 1904 St. Louis Olympics, Americans faced no foreign opponent in 43 of 95 events
- Builds on: 1

## 043 Track map (era-by-era paths on a basemap)

- Family: geospatial
- Form: geoshape basemap zoomed to Europe and Africa + two line paths with a dot per era in time order; dot = median latitude and longitude (midpoint) of competing nations and of medals; geographic position
- Insight: The midpoint of Olympic nations moved 2,800 km south, into Chad; the midpoint of medals moved only 800 km
- Builds on: 10, 16

## 044 Bump chart (rank lines with nation badges)

- Family: ranking
- Form: line + coded circle badges; x = Summer Games 1952-2016, y = medal-table rank 1 to 14 (1st at top), one line per team across Games, one nation split into two highlighted series against pale nations; ranks recomputed from golds, silvers, bronzes; aligned share rows underneath
- Insight: US women alone would have finished 2nd at Rio 2016, ahead of the US men, up from 13th in 1976
- Builds on: 5, 12

## 045 Ternary plot (triangle of three shares)

- Family: part-to-whole
- Form: circles sized by area in an equilateral triangle; three barycentric axes each 0-100% (medals won against the clock or measure, against an opponent, from judges); one circle per nation; computed coordinates
- Insight: Jamaica won every Summer medal against the clock or tape; next door, Cuba won 73% by beating an opponent
- Builds on: nothing

## 046 100% stacked area chart (paired panels)

- Family: part-to-whole
- Form: area layers stacked to 100%; two side-by-side panels (men, women); x = ordered weight-class groups light to heavy, y = share of medals from 0 to 100%, four nation groups stacked with one highlighted at the base; computed shares
- Insight: China, Japan and the Koreas win 6% of men's heaviest-class combat and lifting medals but 37% of women's
- Builds on: 2

## 047 Pictogram queue (one-in-N isotype rows)

- Family: unit and pictorial
- Form: custom two-person glyph points on a computed layout; one queue per sport, queue length = pairs you meet before one shares a surname (1 in N), last glyph highlighted; a wrapped 421-glyph block shows the chance benchmark at the same scale
- Insight: 1 in 17 Olympic pairs share a surname, 25 times more often than chance
- Builds on: nothing

## 048 Seesaw pictogram (balance beams tilted by the gap)

- Family: unit and pictorial
- Form: drawn seesaws in a 4 by 3 grid; solid beam on a triangular pivot with a disc sized by weight at each end, drop between beam ends = partners' mean weight gap as % of the gap between random rivals, dashed beam = the rivals' gap (100%); within-event permutation benchmark
- Insight: Synchronized divers are 33% closer in weight to their partner than to rivals; two-person dinghy crews are 23% further apart
- Builds on: 33

## 049 Box plot (box-and-whisker by Games, every couple dotted)

- Family: distribution
- Form: box + whisker rule + median tick + spread dots; two side-by-side panels (pairs, ice dance) on one zero-based y; x = Winter Games in time order, y = height difference in cm between the two partners, one dot per couple; quartile summary
- Insight: The height gap between Olympic pairs skaters grew from 14 cm in the 1960s to 25 cm in the 2010s
- Builds on: 7

## 050 Running balance lines (cumulative surplus over fair share) with medal bead strip

- Family: change over time
- Form: line + point; one zero-centred panel, x = Summer Games, y = running total of medals won by women minus medals expected from their share of riders, one line per discipline; aligned strip of dots beneath, one per medal, coloured by winner's sex
- Insight: Women have won the last 21 individual dressage medals, though 37% of the riders were men
- Builds on: 5, 12

## 051 Split violin plot (men left, women right)

- Family: distribution
- Form: mirrored half-density areas around a vertical spine, one pair per race distance, mean dots joined by a line; three side-by-side panels (foot, ice, water) on one zero-based kg axis; kernel density of body weight
- Insight: Male Olympic runners are 16 kg lighter at 10,000 m than at 100 m; speed skaters differ by 1 kg
- Builds on: 2, 7

## 052 Decision tree on a probability axis

- Family: hierarchy
- Form: circle nodes sized by number of athletes joined by yes/no branches, one row per question; node x = medal rate on a zero-based percent axis, depth = question asked; binary splits chosen greedily on 2000-2012 and read out on 2016
- Insight: Up to three yes-or-no questions sorted Rio's Olympians from a 6% medal rate to 50%
- Builds on: 3, 39

## 053 Ranked bar chart (names against one group)

- Family: ranking
- Form: single horizontal rect bars from a shared zero, one per men's first name in descending count with one bar for all women ranked among them; aligned table of other Games beside it; counts of distinct athletes
- Insight: At the 1908 Olympics, 86 men were named John; only 44 competitors were women
- Builds on: 5

## 054 Barcode plot (sorted outcome stripes)

- Family: uncertainty and statistics
- Form: thin full-height rect stripes, one per team, side by side in order of share of roster kept (rebuilt to intact), stripe filled if the team won a medal; two stacked barcodes split by last result, bracketed group rates beneath
- Insight: Keeping an Olympic medal team together brought no clear edge: 59% won a medal again, against 67% of rebuilt teams
- Builds on: 3

## 055 Dendrogram (hierarchical clustering tree of sports)

- Family: hierarchy
- Form: right-angle bracket rules forming a binary merge tree; leaves = 17 Summer sports on one side, x of each join = average rank correlation between the two branches' medal profiles across nations (1 to below 0), two families coloured; average-linkage clustering; aligned nation names per leaf
- Insight: Olympic sports form two families: all 16 teams that overperform at riding underperform at weightlifting
- Builds on: 41, 45

## 056 Radar chart (paired spider webs against a circle)

- Family: comparison
- Form: closed line polygon over radial spokes from a shared zero centre; two radars (decathlon, heptathlon), one spoke per component event in competition order, radius = mean body weight of that event's specialists in kg, combined-event athlete drawn as a constant-radius circle; group means
- Insight: Olympic decathletes weigh almost exactly the average of their ten specialists, yet even the closest average about 7 kg lighter
- Builds on: 2, 7

## 057 Back-to-back stem-and-leaf plot

- Family: distribution
- Form: text digits; shared central stem column of ages in two-year rows, one printed leaf digit per medal reading outward, riders to the left and all other sports to the right; aligned medal-rate table by age band beneath; raw values shown, no bars
- Insight: Riders won 45 of the 74 Olympic medals taken by athletes aged 50 and over, 1948-2016
- Builds on: 13

## 058 Choropleth map (diverging country fills)

- Family: geospatial
- Form: geoshape countries filled in five diverging steps; fill = share of a nation's medals from track and field minus share from combat sports; circles for nations too small to draw; aligned continent table beneath
- Insight: Africa wins 71% of its Summer Olympic medals in track and field; Asia wins 4% there
- Builds on: 16, 41, 45

## 059 Connection map (curved links between places on a world map)

- Family: geospatial
- Form: geoshape world basemap + curved line arcs joining pairs of places; one arc from each of 40 nations to the nation with the most similar medal mix, arcs crossing continents highlighted; aligned text list of the crossing pairs; nearest neighbour by share overlap
- Insight: By the sports it wins in, Cuba's closest Olympic match is Uzbekistan; 17 of 40 nations match across continents
- Builds on: 45

## 060 Funnel chart (centred narrowing stages)

- Family: part-to-whole
- Form: centred horizontal rect bars joined by tapering trapezoid areas, four nested stages top to bottom (one medal, two, three, all three colours), width = athletes remaining from a shared zero centre line, pass-through rate printed on each taper; aligned table beside it
- Insight: Only 1 in 41 Olympic medallists has won gold, silver and bronze
- Builds on: 4, 39

## 061 Area-proportional Venn diagrams (two-set Euler circles)

- Family: part-to-whole
- Form: two overlapping circles per panel sized by area on a computed Euler layout, overlap lens area = athletes in both sets; 2 by 2 panels (swimming, track and field by United States, everyone else), circles = champions with a relay gold and champions with an individual gold, all on one area scale; set membership counts
- Insight: 71% of US Olympic swimming champions won gold only in relays; for the rest of the world it is 33%
- Builds on: nothing

## 062 Circular year calendar (ring arcs on a 12-month clock)

- Family: change over time
- Form: thick curved line arcs on a circular 12-month dial; one arc per Games, angle = opening to closing ceremony day of the year, distance from centre = year of the Games, July-August wedge shaded; Summer and Winter in two colours; aligned count per era beside it
- Insight: Six of the nine Summer Olympics in 1956-1988 strayed outside July and August; only one of nine has since
- Builds on: nothing

## 063 Lollipop chart small multiples (stems from zero by roster rank)

- Family: comparison
- Form: rule stems from a shared zero line to round heads, twelve per panel; x = teammates ordered shortest to tallest, y = change in mean height in cm between two eras; one large panel over four small comparison panels; rank-by-rank difference of means
- Insight: Olympic women's volleyball teams have grown 5 cm at the tall end and not at all at the short end
- Builds on: 2, 7

## 064 Shift function (change at every percentile)

- Family: distribution
- Form: line over shaded area from a zero line; two side-by-side panels (men, women); x = percentile of body weight from lightest to heaviest, y = kg gained at that percentile between two eras; dashed counterfactual line with the sport mix held fixed; aligned then/now weights beneath; quantile differences
- Insight: In 44 years, the heavy end of the men's Olympic field gained 10 kg; the light end, only 2 kg
- Builds on: 2, 7, 40

## 065 Wedge chart (gap between two paths sliced by cause)

- Family: change over time
- Form: area wedges + line; two paths fanning out from one zero point (height growth inside sports vs the plain average), the gap between them sliced into cause wedges; panels for women and men; x = Games, y = change in cm since 1976 from 0; chained mix/within decomposition
- Insight: Sport for sport, Olympic women got 2.7 cm taller from 1976 to 2016; their overall average rose only 0.5 cm
- Builds on: 3, 7

## 066 Spiral chart (birth years coiled on a four-year cycle)

- Family: change over time
- Form: filled band segments standing on an Archimedean spiral baseline; two side-by-side coils (men, women), one turn = four birth years, one quarter-turn segment per birth year, band thickness = number of players from zero at the spiral line; quarters compared by total; counts of distinct athletes
- Insight: The right birth year doubles a man's chance of playing Olympic football: 430 players against 203
- Builds on: 14

## 067 Percentile fan chart (nested quantile bands over time)

- Family: change over time
- Form: nested area bands (10th-90th, 25th-75th percentile) around a median line; two side-by-side panels on one zero-based kg axis; x = Summer Games 1972-2016, y = body weight, rule segments mark the class limit where one exists; aligned row of band widths beneath; per-Games quantiles
- Insight: Olympic wrestling limited its heaviest class to 120 kg; in 2004, 31 of 40 men were listed at exactly that
- Builds on: 2, 7

## 068 Sunburst (paired two-ring sunbursts)

- Family: hierarchy
- Form: arc segments in two concentric rings; two sunbursts side by side (smallest teams, largest teams); inner ring = sport, outer ring = event within sport, angle = share of the group's athletes, four events highlighted where they meet at 12 o'clock; hierarchical part-to-whole
- Insight: A third of athletes from the tiniest Olympic teams enter one of four sprints; from the biggest, it is 1.5%
- Builds on: 10

## 069 Icicle chart (left-to-right partition)

- Family: hierarchy
- Form: rect blocks in three adjoining vertical columns, each block split into its children to the right; sports > different contests > one equal slice per gold medal event coloured by sex category; block height = number of events; events merged by sex category and weight class; aligned 1964 vs 2016 table
- Insight: Rio 2016 had 306 gold medal events but only 143 different contests
- Builds on: 5, 30

## 070 Origin-destination dot matrix (one dot per boxer, staircase)

- Family: table and matrix
- Form: small equal dots packed in the cells of a 12 by 12 class grid; x = weight class at one Games, y = weight class at the boxer's next Games, one dot per return, diagonal = same class, above = moved up, below = moved down; transition counts
- Insight: When Olympic boxers come back in a new weight class, 91% of the time it is a heavier one
- Builds on: 39

## 071 Phase diagram (winner regions in a weighting plane)

- Family: uncertainty and statistics
- Form: filled polygon regions + reference points; x = value of a silver as % of a gold, y = value of a bronze as % of a gold, both from 0, valid schemes form a triangle cut by an exact tie line into two winner regions; one large labelled panel beside nine small ones, one per disputed Games; linear scoring over all weightings
- Insight: How you weigh silver and bronze changes who tops the medal table at only 10 of 55 Olympics
- Builds on: 24

## 072 Covariance ellipse plot (one tilted body-size ellipse per sport)

- Family: distribution
- Form: tilted closed ellipses, one per sport, each drawn from the mean and covariance of its athletes to hold about the middle half, with a centre dot; two side-by-side panels (1960s, 2008-2016) on one plane, x = weight and y = height versus the average sport, both crossing at 0; average gap between sport centres
- Insight: The height gap between Olympic men's sports has grown 57% since the 1960s
- Builds on: 7, 33

## 073 Tally chart (five-bar gates)

- Family: unit and pictorial
- Form: slanted and upright rule strokes in groups of five, four uprights crossed by a slash; one row per Summer host, one stroke per event new to the Olympics, stroke highlighted if the host won it; aligned rate columns for new and established events; counts
- Insight: From 1988 to 2016, Summer Olympic hosts won 20% of brand-new events but only 7% of established ones
- Builds on: 1, 26

## 074 Comet chart (tapered trails from men to women)

- Family: comparison
- Form: tapered trail marks with a round head in one plane; one comet per sport, tail = men, head = women; x = entries (square-root scale from 0), y = medals per 100 entries from 0; men-only sports as plain dots; aligned side strip with two aggregate comets, one rising, one falling (Simpson reversal)
- Insight: Women had better medal odds than men in all 12 Olympic sports with individual events for both, but worse overall
- Builds on: 5, 12

## 075 Voronoi map (world divided by nearest host city)

- Family: geospatial
- Form: geoshape Voronoi cells on a globe-true tessellation over a world basemap + one dot per nation; each cell = all places closer to one Summer host city than to any other, one cell highlighted; Europe enlarged in a second map; aligned continent table; great-circle nearest neighbour
- Insight: Africa has never hosted the Summer Olympics; for 33 of its 54 nations, the nearest host is Athens
- Builds on: 38

## 076 Tile grid map (one equal square per nation)

- Family: geospatial
- Form: equal rect tiles on a hand-placed world grid, one per national Olympic committee; code and year printed in tile; fill = sex of the winner of the nation's first gold, split tile = both, faded = before 1980; first-event lookup
- Insight: Since 1980, women have won the first Olympic gold for 20 nations; before that, for 1
- Builds on: 6, 36

## 077 Mirrored stream chart (stacked areas above and below one spine)

- Family: change over time
- Form: stacked area bands in absolute counts growing up and down from one shared zero spine; x = Summer Games 1952-2024, up = medals of two nations, down = medals of three nations on the same scale; vertical bracket rules compare the two sides at 1988 and 2024; aligned side table
- Insight: In 1988 Bulgaria and Romania out-medalled Britain, France and Italy combined; by 2024 they trailed 16 to 169
- Builds on: 11

## 078 Flower glyph field (petals show events entered)

- Family: unit and pictorial
- Form: drawn five-petal flower glyphs (custom point shapes) in rows; one flower per medal, one row per Summer Games in time order, one column per apparatus, petal position = apparatus, petal filled if the medallist also competed on it, pale if not; aligned share columns at right
- Insight: All-rounders won all 210 medals on five men's Olympic gymnastics apparatus in 1936-1992, but only half in 1996-2016
- Builds on: nothing

## 079 Proportional pie chart trellis (pies sized by total)

- Family: part-to-whole
- Form: arc pie slices; 2 rows (all competitors, Europe only) by 5 Summer Games in time order; pie area = number of competitors on one scale, highlighted slice = artists, so slice area compares counts and angle compares shares; distinct-person counts
- Insight: At the 1932 Olympics, 31% of competitors were artists
- Builds on: 9

## 080 Event-aligned spaghetti plot (one line per host, bold average)

- Family: change over time
- Form: thin line per host nation + bold mean line with points; two side-by-side panels on one zero-based count axis (first-time Olympians sent, those of them who came back); x = Games relative to the home Games (-2 to +2); event-study alignment, mean over hosts
- Insight: Olympic hosts send 67% more first-timers than usual, but for every ten extra, at best about one more comes back
- Builds on: 1, 3

## 081 Diverging stacked bars (Likert-style, centred on zero)

- Family: part-to-whole
- Form: horizontal rect segments stacked outward in both directions from a shared zero line, four ordered categories summing to 100% per row; rows = nations ordered by height against rivals in the same event, left = share of medals in shorter people's events, right = taller; three groups of rows with pooled share beside each
- Insight: The 19 nations tallest for their events win 53% of their medals in tall people's events; the 19 shortest, 26%
- Builds on: 2, 45

## 082 Volcano plot (size of gap against strength of evidence)

- Family: uncertainty and statistics
- Form: two side-by-side panels, one dot per individual event; x = medallists' mean height minus other entrants' in cm, zero in the middle, y = strength of evidence (gap divided by its standard error) from 0, dots form a V; dashed cut-off splits clear from unclear events; second panel adjusts for national height, rings = events that drop out
- Insight: Medallists were clearly taller than their rivals in 60 of 186 Olympic events; allow for nationality, and it is 40
- Builds on: 2

## 083 Parliament chart (paired hemicycles, one seat per gold)

- Family: part-to-whole
- Form: equal dots seated in concentric half-circle rows, one dot per gold medal; two hemicycles side by side (1988, 2024), nations as angular blocs seated largest first from the left, blocs needed to pass a vertical halfway line highlighted; aligned per-Games table of the bloc count beneath
- Insight: In 1988, three countries won most of the Olympic golds; in 2024 it took eight
- Builds on: 10, 11

## 084 Lane diagram (pool and track seen from above)

- Family: unit and pictorial
- Form: drawn swimmers (tapered trail bodies, arms, heads) touching a finish wall in horizontal pool lanes, one lane per tied race in date order, beside a running track drawn at the same lane height with one lane per tied race; number of lanes = number of races with a shared medal; aligned rate per race held
- Insight: Medals were shared in 13 Olympic pool races since 1972, but in only 2 on the running track
- Builds on: nothing

## 085 Specification curve (one dot per way of asking, choices marked below)

- Family: uncertainty and statistics
- Form: points sorted by result around a zero line, one per analysis variant (48), over an aligned dot matrix marking which choice of season, medal, window, average and period made each variant; pale second series = home-Games boost under the same variants; yes-count column per choice
- Insight: Does hosting the Olympics bring lasting medal gains? It depends how you ask: 29 ways say yes, 19 say no
- Builds on: 1, 26, 38

## 086 Filled contour map (topographic medal-odds surface)

- Family: relationship
- Form: filled isoline bands (rect runs) + contour lines (rules) on a smoothed surface; x = years older or younger than the average rival in the event, y = previous Games attended from 0, colour = medals won relative to an even share; kernel-smoothed observed/expected ratio, blank where too few athletes
- Insight: Older Olympians beat the odds only if they have been before; older first-timers win 15% fewer medals than their share
- Builds on: 3, 13

## 087 Horizon chart (folded two-year bands, one strip per sport)

- Family: change over time
- Form: filled area bands folded onto one thin strip per sport; x = Summer Games 1960-2016, value = mean age minus the sport's own 1976-80 mean, cut into 2-year slices overlaid on a shared zero baseline, darker = further from zero, blue older, grey younger; strips sorted by change; aligned then/now columns
- Insight: By 2016, athletes were older than around 1980 in 17 of 23 Olympic sports; even first-timers were 1.2 years older
- Builds on: 3, 14

## 088 Iceberg diagram (drawn berg sliced by area)

- Family: part-to-whole
- Form: filled polygon silhouette of an iceberg cut by horizontal lines into five slabs; slab area = share of Olympians by best outcome of a whole career, waterline at the medal/no-medal boundary, bracket joining the two one-Games slabs; computed equal-area cuts; aligned subgroup table
- Insight: 60% of Olympians go to one Games and never win a medal
- Builds on: 3, 60

## 089 Chain-link diagram (interlocking drawn links)

- Family: unit and pictorial
- Form: drawn oval links woven through each other into literal chains, one chain per sport; each link = one athlete's Olympic career from first to last Games on a shared calendar scale, links hook where the two competed at the same Games; number of links = fewest athletes needed; shortest-path chain
- Insight: Three sailors link the Olympics of 1912 to 2016; modern pentathlon needs 12 athletes
- Builds on: 21

## 090 Boat plan (crew seating diagram seen from above)

- Family: unit and pictorial
- Form: two drawn rowing hulls with oars, nine seats each; seat disc area = mean body weight, number in the disc = share of crews in which that crew member is the oldest, coxswain seat highlighted, rowers seated lightest to heaviest; aligned rows of age and weight under the seats; within-crew ranking
- Insight: The coxswain, the lightest person in an Olympic rowing eight, is the oldest aboard 31% of the time
- Builds on: 3

## 091 Mileage-chart triangle (pyramid of area-filled diamonds)

- Family: table and matrix
- Form: two pyramids of tilted diamond cells standing on a line of race distances, one cell per pair of distances where their diagonals meet; inner diamond area = share of the smaller field that also raced the other distance (full cell = 100%); height = steps apart; block of sprint-to-distance pairs outlined; set overlaps
- Insight: Of 1,289 Olympic 400 m and 800 m runners in 1988-2016, only 17 raced both
- Builds on: 17, 29

## 092 Rarefaction curves (nations found as medals are drawn at random)

- Family: uncertainty and statistics
- Form: rising saturating lines from zero ending at different lengths, one per Summer Games; x = medals handed out in random order, y = expected number of different nations holding one; vertical equal-medals cut line where curves are compared, gap split by bracket; hypergeometric expectation
- Insight: 305 extra medals explain only 6 of the 40 nations added to the Summer Olympic medal table since 1988
- Builds on: 10, 83

## 093 Control chart (Shewhart limits, one panel per nation)

- Family: uncertainty and statistics
- Form: line + points weaving through a shaded band of chance limits around a centre line; one large panel plus a grid of small ones, one per nation; x = eight Summer Games in order, y = medals won from 0, limits = range if the nation's medals were scattered at random over the Games; points outside the limits flagged; binomial limits
- Insight: In 28 years, 18 of 25 big Olympic nations never had a Games too good or bad to be luck
- Builds on: 8, 85

## 094 Tug-of-war pictogram (rope teams and a shifted knot)

- Family: unit and pictorial
- Form: drawn rope-pulling figures on both ends of one rope per rival nation; figures per team = Olympic golds won (one per 100), knot position = share of gold-silver finishes won, measured from a zero centre line; head-to-head counts
- Insight: The US outscored Australia 7.1 to 1 in Olympic golds, but only 53–42 when they finished first and second
- Builds on: nothing

## 095 Voronoi treemap (paired circles of area-true polygon cells)

- Family: hierarchy
- Form: filled irregular polygon cells packed inside two equal-scale circles on a computed power diagram; circle and cell area = medals; left circle split by sport (Finland), right circle split by nation (Africa); cells coloured Summer or Winter; aligned era table beside them; counts
- Insight: Finland has won more Olympic medals than all of Africa, 490 to 479
- Builds on: 16

## 096 Word cloud (paired surname clouds packed in circles)

- Family: unit and pictorial
- Form: surnames as text packed without overlap outward from the centre of two same-scale round clouds, the two Koreas and the United States; letter size (area) = share of the country's Olympic medals won with someone of that surname, top name highlighted in each cloud; event-level medal counts by surname
- Insight: Athletes named Kim shared in 28% of the two Koreas' Olympic medals; America's top surname, Johnson, reached 1.6%
- Builds on: 47, 53

## 097 Graveyard pictogram (rows of drawn headstones)

- Family: unit and pictorial
- Form: custom drawn headstone shapes standing in rows on ground lines, one stone per dropped Olympic event with its last year carved on it; two plots of equal stone size (held once, held more than once), so plot area = number of events; a front row of large named stones; counts of event lifespans
- Insight: Of the 277 events the Summer Olympics had dropped by 2016, 169 were held only once
- Builds on: 1, 73

## 098 Parallel coordinates plot (one line per nation across five measures)

- Family: relationship
- Form: one unbroken line per nation crossing five parallel vertical axes, each its own measure and unit from zero (athletes sent, events entered, medals won, medals per 100 athletes, share of entered events ending in a medal); three lines highlighted over 41 pale ones; aligned value rows under the axes; totals and ratios over four Games
- Insight: In 2004-2016 Ethiopia won a medal in 42% of the Olympic events it entered, more often than the US (38%)
- Builds on: 10

## 099 Galton board (balls falling through pegs into bins, chance v real)

- Family: uncertainty and statistics
- Form: two side-by-side drawn bean machines; triangular recombining lattice of pegs, one row per Olympic Games attended, step left = no medal, step right = medal, path thickness = athletes; one ball per athlete piled in six bins by number of medal-winning Games; left board = independent chance at the same medal rates, right board = real careers
- Insight: If medals were luck, 1 of 545 five-time Olympians would have won one at every Games; 32 did
- Builds on: 3, 39

## 100 Loyalty stamp cards (dated stamps on drawn cards)

- Family: unit and pictorial
- Form: drawn rounded cards carrying round dated stamps, one stamp per Olympic Games attended in date order; one large card for one nation with a single prize stamp, small cards for the next four nations; ring colour = season; counts of Games attended without a sports medal
- Insight: Monaco has been to 35 Olympics, and its only medal was for architecture
- Builds on: 18, 79
