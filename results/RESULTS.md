# Results: 100 agents, one dataset, 100 charts

One hundred Claude agents each built one Altair chart from the same dataset: 315,094 athlete entries from every Olympic Games, 1896 to 2026. Each agent saw the charts accepted before it started and had to beat them, with a chart type and an insight nobody had used.

**The rules in brief**

- Altair draws every visible mark. One dataset, one palette (Slipstream), and every quantitative axis includes zero.
- No chart type and no insight is ever reused.
- Up to eight rounds ran at once. A new round started as soon as one was accepted, so an agent could study everything accepted before it started, plus the claims of the up to seven rounds still in progress.
- Each agent had about five minutes. A separate reviewer recomputed key numbers and applied the publication standard. Charts that fell short were revised or replaced.
- After round 100, thirty blind judges scored the charts without knowing their order.

**What happened**

| | |
|---|---|
| Rounds accepted | 100 of 100 |
| Time for the 100 rounds | 2 hours 1 minute (limit: 5 hours) |
| Median time to build a chart | 4.0 minutes |
| Median time from start to accepted | 7.5 minutes |
| Accepted at the first review | 22 rounds |
| Sent back once / twice | 75 / 3 rounds |
| Attempts rejected and replayed | 2 (rounds 66 and 88) |
| Model for every competitor | Claude Opus 5.6 |

The full rules are in [`docs/GAME_SPEC.md`](../docs/GAME_SPEC.md) and the data dictionary in [`data/DATA_CARD.md`](../data/DATA_CARD.md).

## Gallery

Click a chart for its folder: script, insight, facts and recreation prompt. Flat image files are in [`charts/`](../charts/).

<table>
<tr><td width="50%" valign="top"><a href="../rounds/round_001/"><img src="../charts/001_diverging-unit-grid.png" alt="Diverging unit grid"></a><br><b>001 Diverging unit grid</b><br>On average, Olympic hosts add 59 events they skipped last time and medal in just 3</td><td width="50%" valign="top"><a href="../rounds/round_002/"><img src="../charts/002_crossing-share-lines-with-confidence-bands.png" alt="Crossing share lines with confidence bands"></a><br><b>002 Crossing share lines with confidence bands</b><br>In the same weight class, the tallest third won 50% of taekwondo medals but 29% of weightlifting medals</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_003/"><img src="../charts/003_selection-staircase-rise-and-carry-path.png" alt="Selection staircase (rise-and-carry path)"></a><br><b>003 Selection staircase (rise-and-carry path)</b><br>Second-time Olympians win medals more often, but 91% of the gain is who comes back</td><td width="50%" valign="top"><a href="../rounds/round_004/"><img src="../charts/004_sankey-diagram.png" alt="Sankey diagram"></a><br><b>004 Sankey diagram</b><br>Half of Olympic champions don't defend their title, and only 1 in 9 wins it again</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_005/"><img src="../charts/005_connected-scatterplot-with-parity-diagonal.png" alt="Connected scatterplot with parity diagonal"></a><br><b>005 Connected scatterplot with parity diagonal</b><br>Since 1996, 41% of the closing Olympic gender gap came from fewer men</td><td width="50%" valign="top"><a href="../rounds/round_006/"><img src="../charts/006_stacked-name-columns-typographic-tile-histogram.png" alt="Stacked name columns (typographic tile histogram)"></a><br><b>006 Stacked name columns (typographic tile histogram)</b><br>Track and field or boxing gave 45 of 82 newcomers their first Olympic medal; swimming gave 2</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_007/"><img src="../charts/007_vector-fan-from-a-common-origin.png" alt="Vector fan from a common origin"></a><br><b>007 Vector fan from a common origin</b><br>Since the 1960s, Olympic high jumpers have grown 6 cm without gaining weight, while shot putters have gained 14 kg</td><td width="50%" valign="top"><a href="../rounds/round_008/"><img src="../charts/008_funnel-plot-chance-limits-narrowing-with-sample-size.png" alt="Funnel plot (chance limits narrowing with sample size)"></a><br><b>008 Funnel plot (chance limits narrowing with sample size)</b><br>Only 5 of 88 nations turn Olympic medals into gold more often than chance predicts</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_009/"><img src="../charts/009_nested-proportional-circles-ring-and-disc-matrix.png" alt="Nested proportional circles (ring and disc matrix)"></a><br><b>009 Nested proportional circles (ring and disc matrix)</b><br>Europe sent 47% smaller teams than usual to Melbourne in 1956, but full-size teams to Sydney in 2000</td><td width="50%" valign="top"><a href="../rounds/round_010/"><img src="../charts/010_concentration-curves-lorenz-plot.png" alt="Concentration curves (Lorenz plot)"></a><br><b>010 Concentration curves (Lorenz plot)</b><br>Half of Summer Olympic teams brought ten athletes or fewer, and together they won 25 of 4,743 medals</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_011/"><img src="../charts/011_paired-stacked-columns.png" alt="Paired stacked columns"></a><br><b>011 Paired stacked columns</b><br>The Soviet Union broke up and kept its medal haul; Germany united and lost 70% of its</td><td width="50%" valign="top"><a href="../rounds/round_012/"><img src="../charts/012_marimekko-variable-width-mosaic.png" alt="Marimekko (variable-width mosaic)"></a><br><b>012 Marimekko (variable-width mosaic)</b><br>Women won 59% of China's Olympic medals, though only 43% of medals were in women's events</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_013/"><img src="../charts/013_heatmap-sport-by-age-band-matrix.png" alt="Heatmap (sport by age-band matrix)"></a><br><b>013 Heatmap (sport by age-band matrix)</b><br>In 15 Olympic sports, ages 30-34 clearly won medals more often than ages 20-24; the reverse held in 5</td><td width="50%" valign="top"><a href="../rounds/round_014/"><img src="../charts/014_ridgeline-plot.png" alt="Ridgeline plot"></a><br><b>014 Ridgeline plot</b><br>Women's Olympic gymnastics got five years younger from 1964 to 1980, and by 2024 was five years older again</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_015/"><img src="../charts/015_chord-diagram.png" alt="Chord diagram"></a><br><b>015 Chord diagram</b><br>About 3 in 4 Olympic flag changes happened because the country changed, not the athlete</td><td width="50%" valign="top"><a href="../rounds/round_016/"><img src="../charts/016_paired-proportional-symbol-maps.png" alt="Paired proportional-symbol maps"></a><br><b>016 Paired proportional-symbol maps</b><br>The tropics have won 1,122 Summer Olympic medals but only one Winter medal</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_017/"><img src="../charts/017_arc-diagram-two-sided-one-line-per-athlete.png" alt="Arc diagram (two-sided, one line per athlete)"></a><br><b>017 Arc diagram (two-sided, one line per athlete)</b><br>Of the 100 Olympians who did both Summer and Winter Games in 1948-2016, 43 paired track and field with bobsleigh</td><td width="50%" valign="top"><a href="../rounds/round_018/"><img src="../charts/018_survival-curves-kaplan-meier-step-plot.png" alt="Survival curves (Kaplan-Meier step plot)"></a><br><b>018 Survival curves (Kaplan-Meier step plot)</b><br>Half of new Olympic nations wait 40 years or more for a first medal; big first teams wait 8</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_019/"><img src="../charts/019_butterfly-chart-back-to-back-bars.png" alt="Butterfly chart (back-to-back bars)"></a><br><b>019 Butterfly chart (back-to-back bars)</b><br>The smaller Olympic boycott hurt more: nations missing in 1984 normally won 47% of medals, those missing in 1980, 31%</td><td width="50%" valign="top"><a href="../rounds/round_020/"><img src="../charts/020_height-lineup-human-figures-drawn-to-scale.png" alt="Height lineup (human figures drawn to scale)"></a><br><b>020 Height lineup (human figures drawn to scale)</b><br>The average woman in Olympic basketball is taller than 55% of Olympic men</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_021/"><img src="../charts/021_lexis-diagram-age-by-year-life-lines.png" alt="Lexis diagram (age-by-year life lines)"></a><br><b>021 Lexis diagram (age-by-year life lines)</b><br>Olympians of 1936 lost two Games to war, yet 6.9% were back in 1948, over double their era's peacetime rate</td><td width="50%" valign="top"><a href="../rounds/round_022/"><img src="../charts/022_slopegraph.png" alt="Slopegraph"></a><br><b>022 Slopegraph</b><br>The age gap between men and women narrowed in 12 of 15 Olympic sports, almost vanishing in track and field</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_023/"><img src="../charts/023_waterfall-chart.png" alt="Waterfall chart"></a><br><b>023 Waterfall chart</b><br>Britain's Summer Olympic golds jumped from 21 to 95, and 72% of the rise came in sports done sitting down</td><td width="50%" valign="top"><a href="../rounds/round_024/"><img src="../charts/024_dumbbell-plot-ranked-rows-with-directional-heads.png" alt="Dumbbell plot (ranked rows with directional heads)"></a><br><b>024 Dumbbell plot (ranked rows with directional heads)</b><br>Count every medal handed to an athlete, and Serbia jumps from 31st to 11th in the Rio table</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_025/"><img src="../charts/025_podium-glyph-matrix.png" alt="Podium glyph matrix"></a><br><b>025 Podium glyph matrix</b><br>Olympic pool sweeps ended by rule: 34 when nations could enter three, none when limited to two</td><td width="50%" valign="top"><a href="../rounds/round_026/"><img src="../charts/026_bullet-chart.png" alt="Bullet chart"></a><br><b>026 Bullet chart</b><br>Boxing awards 6% of Olympic medals but supplies 14% of the extra ones hosts win at home</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_027/"><img src="../charts/027_circle-packing-nation-athlete-medal.png" alt="Circle packing (nation > athlete > medal)"></a><br><b>027 Circle packing (nation > athlete > medal)</b><br>One swimmer won 7 of Zimbabwe's 8 Olympic medals; seven other nations with 4+ owe one athlete half or more</td><td width="50%" valign="top"><a href="../rounds/round_028/"><img src="../charts/028_upset-plot-set-intersection-matrix-with-bars.png" alt="UpSet plot (set-intersection matrix with bars)"></a><br><b>028 UpSet plot (set-intersection matrix with bars)</b><br>Olympic podiums with no European now outnumber all-European ones, 20% to 13%; it used to be 9% to 40%</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_029/"><img src="../charts/029_node-link-network-diagram.png" alt="Node-link network diagram"></a><br><b>029 Node-link network diagram</b><br>Of 117 Olympic breaststroke medallists since 1968, only Léon Marchand has won a medal in another stroke</td><td width="50%" valign="top"><a href="../rounds/round_030/"><img src="../charts/030_wall-calendar-dated-month-pages.png" alt="Wall calendar (dated month pages)"></a><br><b>030 Wall calendar (dated month pages)</b><br>At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_031/"><img src="../charts/031_dot-donut-ring-of-one-dot-per-champion.png" alt="Dot donut (ring of one dot per champion)"></a><br><b>031 Dot donut (ring of one dot per champion)</b><br>72% of Olympic champions won gold at their very first Games</td><td width="50%" valign="top"><a href="../rounds/round_032/"><img src="../charts/032_bubble-chart-labelled-scatter-with-parity-diagonal.png" alt="Bubble chart (labelled scatter with parity diagonal)"></a><br><b>032 Bubble chart (labelled scatter with parity diagonal)</b><br>When an Olympic champion leaves, a compatriot wins the next title about as often (24%) as returning champions do (23%)</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_033/"><img src="../charts/033_hexbin-map-labelled-hexagonal-tiling-of-a-two-variable-plane.png" alt="Hexbin map (labelled hexagonal tiling of a two-variable plane)"></a><br><b>033 Hexbin map (labelled hexagonal tiling of a two-variable plane)</b><br>Guessing an Olympian's sport from body size works 58% of the time for extreme builds, 16% for average builds</td><td width="50%" valign="top"><a href="../rounds/round_034/"><img src="../charts/034_gantt-timeline-streak-bars.png" alt="Gantt timeline (streak bars)"></a><br><b>034 Gantt timeline (streak bars)</b><br>In 20 years, 13 long American winning streaks ended; Germany broke four of them at Rome 1960</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_035/"><img src="../charts/035_stepped-area-small-multiples-rising-ceiling.png" alt="Stepped area small multiples (rising ceiling)"></a><br><b>035 Stepped area small multiples (rising ceiling)</b><br>Women waited 88 to 112 years to race the longest distance in Olympic running, pool swimming and skiing</td><td width="50%" valign="top"><a href="../rounds/round_036/"><img src="../charts/036_treemap-squarified-tiles-in-era-strips.png" alt="Treemap (squarified tiles in era strips)"></a><br><b>036 Treemap (squarified tiles in era strips)</b><br>52 nations won Olympic medals before ever sending a woman; 29 sent their first after 1945</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_037/"><img src="../charts/037_forest-plot-rates-with-confidence-intervals.png" alt="Forest plot (rates with confidence intervals)"></a><br><b>037 Forest plot (rates with confidence intervals)</b><br>After six or more straight Olympic titles, 48% of beaten nations won straight back, against 13% after a single title</td><td width="50%" valign="top"><a href="../rounds/round_038/"><img src="../charts/038_bullseye-chart-concentric-distance-rings.png" alt="Bullseye chart (concentric distance rings)"></a><br><b>038 Bullseye chart (concentric distance rings)</b><br>Olympic hosts win 25% more medals than usual, but the nations next door get no clear boost</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_039/"><img src="../charts/039_waffle-chart-small-multiples-10-by-10-grids.png" alt="Waffle chart small multiples (10 by 10 grids)"></a><br><b>039 Waffle chart small multiples (10 by 10 grids)</b><br>Olympic medallists who come back win another medal 36% of the time; for everyone else who returns, it is 8%</td><td width="50%" valign="top"><a href="../rounds/round_040/"><img src="../charts/040_histogram-1-kg-bars-with-smooth-expected-curve.png" alt="Histogram (1 kg bars with smooth expected curve)"></a><br><b>040 Histogram (1 kg bars with smooth expected curve)</b><br>US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_041/"><img src="../charts/041_beeswarm-packed-dots-on-one-shared-axis.png" alt="Beeswarm (packed dots on one shared axis)"></a><br><b>041 Beeswarm (packed dots on one shared axis)</b><br>Asia won 34% of its Summer medals in sports added since 1964; the rest of the world, 10%</td><td width="50%" valign="top"><a href="../rounds/round_042/"><img src="../charts/042_radial-bar-chart-one-spoke-per-event-split-by-nationality.png" alt="Radial bar chart (one spoke per event, split by nationality)"></a><br><b>042 Radial bar chart (one spoke per event, split by nationality)</b><br>At the 1904 St. Louis Olympics, Americans faced no foreign opponent in 43 of 95 events</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_043/"><img src="../charts/043_track-map-era-by-era-paths-on-a-basemap.png" alt="Track map (era-by-era paths on a basemap)"></a><br><b>043 Track map (era-by-era paths on a basemap)</b><br>The midpoint of Olympic nations moved 2,800 km south, into Chad; the midpoint of medals moved only 800 km</td><td width="50%" valign="top"><a href="../rounds/round_044/"><img src="../charts/044_bump-chart-rank-lines-with-nation-badges.png" alt="Bump chart (rank lines with nation badges)"></a><br><b>044 Bump chart (rank lines with nation badges)</b><br>US women alone would have finished 2nd at Rio 2016, ahead of the US men, up from 13th in 1976</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_045/"><img src="../charts/045_ternary-plot-triangle-of-three-shares.png" alt="Ternary plot (triangle of three shares)"></a><br><b>045 Ternary plot (triangle of three shares)</b><br>Jamaica won every Summer medal against the clock or tape; next door, Cuba won 73% by beating an opponent</td><td width="50%" valign="top"><a href="../rounds/round_046/"><img src="../charts/046_100-stacked-area-chart-paired-panels.png" alt="100% stacked area chart (paired panels)"></a><br><b>046 100% stacked area chart (paired panels)</b><br>China, Japan and the Koreas win 6% of men's heaviest-class combat and lifting medals but 37% of women's</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_047/"><img src="../charts/047_pictogram-queue-one-in-n-isotype-rows.png" alt="Pictogram queue (one-in-N isotype rows)"></a><br><b>047 Pictogram queue (one-in-N isotype rows)</b><br>1 in 17 Olympic pairs share a surname, 25 times more often than chance</td><td width="50%" valign="top"><a href="../rounds/round_048/"><img src="../charts/048_seesaw-pictogram-balance-beams-tilted-by-the-gap.png" alt="Seesaw pictogram (balance beams tilted by the gap)"></a><br><b>048 Seesaw pictogram (balance beams tilted by the gap)</b><br>Synchronized divers are 33% closer in weight to their partner than to rivals; two-person dinghy crews are 23% further apart</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_049/"><img src="../charts/049_box-plot-box-and-whisker-by-games-every-couple-dotted.png" alt="Box plot (box-and-whisker by Games, every couple dotted)"></a><br><b>049 Box plot (box-and-whisker by Games, every couple dotted)</b><br>The height gap between Olympic pairs skaters grew from 14 cm in the 1960s to 25 cm in the 2010s</td><td width="50%" valign="top"><a href="../rounds/round_050/"><img src="../charts/050_running-balance-lines-cumulative-surplus-over-fair-share-wit.png" alt="Running balance lines (cumulative surplus over fair share) with medal bead strip"></a><br><b>050 Running balance lines (cumulative surplus over fair share) with medal bead strip</b><br>Women have won the last 21 individual dressage medals, though 37% of the riders were men</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_051/"><img src="../charts/051_split-violin-plot-men-left-women-right.png" alt="Split violin plot (men left, women right)"></a><br><b>051 Split violin plot (men left, women right)</b><br>Male Olympic runners are 16 kg lighter at 10,000 m than at 100 m; speed skaters differ by 1 kg</td><td width="50%" valign="top"><a href="../rounds/round_052/"><img src="../charts/052_decision-tree-on-a-probability-axis.png" alt="Decision tree on a probability axis"></a><br><b>052 Decision tree on a probability axis</b><br>Up to three yes-or-no questions sorted Rio's Olympians from a 6% medal rate to 50%</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_053/"><img src="../charts/053_ranked-bar-chart-names-against-one-group.png" alt="Ranked bar chart (names against one group)"></a><br><b>053 Ranked bar chart (names against one group)</b><br>At the 1908 Olympics, 86 men were named John; only 44 competitors were women</td><td width="50%" valign="top"><a href="../rounds/round_054/"><img src="../charts/054_barcode-plot-sorted-outcome-stripes.png" alt="Barcode plot (sorted outcome stripes)"></a><br><b>054 Barcode plot (sorted outcome stripes)</b><br>Keeping an Olympic medal team together brought no clear edge: 59% won a medal again, against 67% of rebuilt teams</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_055/"><img src="../charts/055_dendrogram-hierarchical-clustering-tree-of-sports.png" alt="Dendrogram (hierarchical clustering tree of sports)"></a><br><b>055 Dendrogram (hierarchical clustering tree of sports)</b><br>Olympic sports form two families: all 16 teams that overperform at riding underperform at weightlifting</td><td width="50%" valign="top"><a href="../rounds/round_056/"><img src="../charts/056_radar-chart-paired-spider-webs-against-a-circle.png" alt="Radar chart (paired spider webs against a circle)"></a><br><b>056 Radar chart (paired spider webs against a circle)</b><br>Olympic decathletes weigh almost exactly the average of their ten specialists, yet even the closest average about 7 kg lighter</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_057/"><img src="../charts/057_back-to-back-stem-and-leaf-plot.png" alt="Back-to-back stem-and-leaf plot"></a><br><b>057 Back-to-back stem-and-leaf plot</b><br>Riders won 45 of the 74 Olympic medals taken by athletes aged 50 and over, 1948-2016</td><td width="50%" valign="top"><a href="../rounds/round_058/"><img src="../charts/058_choropleth-map-diverging-country-fills.png" alt="Choropleth map (diverging country fills)"></a><br><b>058 Choropleth map (diverging country fills)</b><br>Africa wins 71% of its Summer Olympic medals in track and field; Asia wins 4% there</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_059/"><img src="../charts/059_connection-map-curved-links-between-places-on-a-world-map.png" alt="Connection map (curved links between places on a world map)"></a><br><b>059 Connection map (curved links between places on a world map)</b><br>By the sports it wins in, Cuba's closest Olympic match is Uzbekistan; 17 of 40 nations match across continents</td><td width="50%" valign="top"><a href="../rounds/round_060/"><img src="../charts/060_funnel-chart-centred-narrowing-stages.png" alt="Funnel chart (centred narrowing stages)"></a><br><b>060 Funnel chart (centred narrowing stages)</b><br>Only 1 in 41 Olympic medallists has won gold, silver and bronze</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_061/"><img src="../charts/061_area-proportional-venn-diagrams-two-set-euler-circles.png" alt="Area-proportional Venn diagrams (two-set Euler circles)"></a><br><b>061 Area-proportional Venn diagrams (two-set Euler circles)</b><br>71% of US Olympic swimming champions won gold only in relays; for the rest of the world it is 33%</td><td width="50%" valign="top"><a href="../rounds/round_062/"><img src="../charts/062_circular-year-calendar-ring-arcs-on-a-12-month-clock.png" alt="Circular year calendar (ring arcs on a 12-month clock)"></a><br><b>062 Circular year calendar (ring arcs on a 12-month clock)</b><br>Six of the nine Summer Olympics in 1956-1988 strayed outside July and August; only one of nine has since</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_063/"><img src="../charts/063_lollipop-chart-small-multiples-stems-from-zero-by-roster-ran.png" alt="Lollipop chart small multiples (stems from zero by roster rank)"></a><br><b>063 Lollipop chart small multiples (stems from zero by roster rank)</b><br>Olympic women's volleyball teams have grown 5 cm at the tall end and not at all at the short end</td><td width="50%" valign="top"><a href="../rounds/round_064/"><img src="../charts/064_shift-function-change-at-every-percentile.png" alt="Shift function (change at every percentile)"></a><br><b>064 Shift function (change at every percentile)</b><br>In 44 years, the heavy end of the men's Olympic field gained 10 kg; the light end, only 2 kg</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_065/"><img src="../charts/065_wedge-chart-gap-between-two-paths-sliced-by-cause.png" alt="Wedge chart (gap between two paths sliced by cause)"></a><br><b>065 Wedge chart (gap between two paths sliced by cause)</b><br>Sport for sport, Olympic women got 2.7 cm taller from 1976 to 2016; their overall average rose only 0.5 cm</td><td width="50%" valign="top"><a href="../rounds/round_066/"><img src="../charts/066_spiral-chart-birth-years-coiled-on-a-four-year-cycle.png" alt="Spiral chart (birth years coiled on a four-year cycle)"></a><br><b>066 Spiral chart (birth years coiled on a four-year cycle)</b><br>The right birth year doubles a man's chance of playing Olympic football: 430 players against 203</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_067/"><img src="../charts/067_percentile-fan-chart-nested-quantile-bands-over-time.png" alt="Percentile fan chart (nested quantile bands over time)"></a><br><b>067 Percentile fan chart (nested quantile bands over time)</b><br>Olympic wrestling limited its heaviest class to 120 kg; in 2004, 31 of 40 men were listed at exactly that</td><td width="50%" valign="top"><a href="../rounds/round_068/"><img src="../charts/068_sunburst-paired-two-ring-sunbursts.png" alt="Sunburst (paired two-ring sunbursts)"></a><br><b>068 Sunburst (paired two-ring sunbursts)</b><br>A third of athletes from the tiniest Olympic teams enter one of four sprints; from the biggest, it is 1.5%</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_069/"><img src="../charts/069_icicle-chart-left-to-right-partition.png" alt="Icicle chart (left-to-right partition)"></a><br><b>069 Icicle chart (left-to-right partition)</b><br>Rio 2016 had 306 gold medal events but only 143 different contests</td><td width="50%" valign="top"><a href="../rounds/round_070/"><img src="../charts/070_origin-destination-dot-matrix-one-dot-per-boxer-staircase.png" alt="Origin-destination dot matrix (one dot per boxer, staircase)"></a><br><b>070 Origin-destination dot matrix (one dot per boxer, staircase)</b><br>When Olympic boxers come back in a new weight class, 91% of the time it is a heavier one</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_071/"><img src="../charts/071_phase-diagram-winner-regions-in-a-weighting-plane.png" alt="Phase diagram (winner regions in a weighting plane)"></a><br><b>071 Phase diagram (winner regions in a weighting plane)</b><br>How you weigh silver and bronze changes who tops the medal table at only 10 of 55 Olympics</td><td width="50%" valign="top"><a href="../rounds/round_072/"><img src="../charts/072_covariance-ellipse-plot-one-tilted-body-size-ellipse-per-spo.png" alt="Covariance ellipse plot (one tilted body-size ellipse per sport)"></a><br><b>072 Covariance ellipse plot (one tilted body-size ellipse per sport)</b><br>The height gap between Olympic men's sports has grown 57% since the 1960s</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_073/"><img src="../charts/073_tally-chart-five-bar-gates.png" alt="Tally chart (five-bar gates)"></a><br><b>073 Tally chart (five-bar gates)</b><br>From 1988 to 2016, Summer Olympic hosts won 20% of brand-new events but only 7% of established ones</td><td width="50%" valign="top"><a href="../rounds/round_074/"><img src="../charts/074_comet-chart-tapered-trails-from-men-to-women.png" alt="Comet chart (tapered trails from men to women)"></a><br><b>074 Comet chart (tapered trails from men to women)</b><br>Women had better medal odds than men in all 12 Olympic sports with individual events for both, but worse overall</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_075/"><img src="../charts/075_voronoi-map-world-divided-by-nearest-host-city.png" alt="Voronoi map (world divided by nearest host city)"></a><br><b>075 Voronoi map (world divided by nearest host city)</b><br>Africa has never hosted the Summer Olympics; for 33 of its 54 nations, the nearest host is Athens</td><td width="50%" valign="top"><a href="../rounds/round_076/"><img src="../charts/076_tile-grid-map-one-equal-square-per-nation.png" alt="Tile grid map (one equal square per nation)"></a><br><b>076 Tile grid map (one equal square per nation)</b><br>Since 1980, women have won the first Olympic gold for 20 nations; before that, for 1</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_077/"><img src="../charts/077_mirrored-stream-chart-stacked-areas-above-and-below-one-spin.png" alt="Mirrored stream chart (stacked areas above and below one spine)"></a><br><b>077 Mirrored stream chart (stacked areas above and below one spine)</b><br>In 1988 Bulgaria and Romania out-medalled Britain, France and Italy combined; by 2024 they trailed 16 to 169</td><td width="50%" valign="top"><a href="../rounds/round_078/"><img src="../charts/078_flower-glyph-field-petals-show-events-entered.png" alt="Flower glyph field (petals show events entered)"></a><br><b>078 Flower glyph field (petals show events entered)</b><br>All-rounders won all 210 medals on five men's Olympic gymnastics apparatus in 1936-1992, but only half in 1996-2016</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_079/"><img src="../charts/079_proportional-pie-chart-trellis-pies-sized-by-total.png" alt="Proportional pie chart trellis (pies sized by total)"></a><br><b>079 Proportional pie chart trellis (pies sized by total)</b><br>At the 1932 Olympics, 31% of competitors were artists</td><td width="50%" valign="top"><a href="../rounds/round_080/"><img src="../charts/080_event-aligned-spaghetti-plot-one-line-per-host-bold-average.png" alt="Event-aligned spaghetti plot (one line per host, bold average)"></a><br><b>080 Event-aligned spaghetti plot (one line per host, bold average)</b><br>Olympic hosts send 67% more first-timers than usual, but for every ten extra, at best about one more comes back</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_081/"><img src="../charts/081_diverging-stacked-bars-likert-style-centred-on-zero.png" alt="Diverging stacked bars (Likert-style, centred on zero)"></a><br><b>081 Diverging stacked bars (Likert-style, centred on zero)</b><br>The 19 nations tallest for their events win 53% of their medals in tall people's events; the 19 shortest, 26%</td><td width="50%" valign="top"><a href="../rounds/round_082/"><img src="../charts/082_volcano-plot-size-of-gap-against-strength-of-evidence.png" alt="Volcano plot (size of gap against strength of evidence)"></a><br><b>082 Volcano plot (size of gap against strength of evidence)</b><br>Medallists were clearly taller than their rivals in 60 of 186 Olympic events; allow for nationality, and it is 40</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_083/"><img src="../charts/083_parliament-chart-paired-hemicycles-one-seat-per-gold.png" alt="Parliament chart (paired hemicycles, one seat per gold)"></a><br><b>083 Parliament chart (paired hemicycles, one seat per gold)</b><br>In 1988, three countries won most of the Olympic golds; in 2024 it took eight</td><td width="50%" valign="top"><a href="../rounds/round_084/"><img src="../charts/084_lane-diagram-pool-and-track-seen-from-above.png" alt="Lane diagram (pool and track seen from above)"></a><br><b>084 Lane diagram (pool and track seen from above)</b><br>Medals were shared in 13 Olympic pool races since 1972, but in only 2 on the running track</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_085/"><img src="../charts/085_specification-curve-one-dot-per-way-of-asking-choices-marked.png" alt="Specification curve (one dot per way of asking, choices marked below)"></a><br><b>085 Specification curve (one dot per way of asking, choices marked below)</b><br>Does hosting the Olympics bring lasting medal gains? It depends how you ask: 29 ways say yes, 19 say no</td><td width="50%" valign="top"><a href="../rounds/round_086/"><img src="../charts/086_filled-contour-map-topographic-medal-odds-surface.png" alt="Filled contour map (topographic medal-odds surface)"></a><br><b>086 Filled contour map (topographic medal-odds surface)</b><br>Older Olympians beat the odds only if they have been before; older first-timers win 15% fewer medals than their share</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_087/"><img src="../charts/087_horizon-chart-folded-two-year-bands-one-strip-per-sport.png" alt="Horizon chart (folded two-year bands, one strip per sport)"></a><br><b>087 Horizon chart (folded two-year bands, one strip per sport)</b><br>By 2016, athletes were older than around 1980 in 17 of 23 Olympic sports; even first-timers were 1.2 years older</td><td width="50%" valign="top"><a href="../rounds/round_088/"><img src="../charts/088_iceberg-diagram-drawn-berg-sliced-by-area.png" alt="Iceberg diagram (drawn berg sliced by area)"></a><br><b>088 Iceberg diagram (drawn berg sliced by area)</b><br>60% of Olympians go to one Games and never win a medal</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_089/"><img src="../charts/089_chain-link-diagram-interlocking-drawn-links.png" alt="Chain-link diagram (interlocking drawn links)"></a><br><b>089 Chain-link diagram (interlocking drawn links)</b><br>Three sailors link the Olympics of 1912 to 2016; modern pentathlon needs 12 athletes</td><td width="50%" valign="top"><a href="../rounds/round_090/"><img src="../charts/090_boat-plan-crew-seating-diagram-seen-from-above.png" alt="Boat plan (crew seating diagram seen from above)"></a><br><b>090 Boat plan (crew seating diagram seen from above)</b><br>The coxswain, the lightest person in an Olympic rowing eight, is the oldest aboard 31% of the time</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_091/"><img src="../charts/091_mileage-chart-triangle-pyramid-of-area-filled-diamonds.png" alt="Mileage-chart triangle (pyramid of area-filled diamonds)"></a><br><b>091 Mileage-chart triangle (pyramid of area-filled diamonds)</b><br>Of 1,289 Olympic 400 m and 800 m runners in 1988-2016, only 17 raced both</td><td width="50%" valign="top"><a href="../rounds/round_092/"><img src="../charts/092_rarefaction-curves-nations-found-as-medals-are-drawn-at-rand.png" alt="Rarefaction curves (nations found as medals are drawn at random)"></a><br><b>092 Rarefaction curves (nations found as medals are drawn at random)</b><br>305 extra medals explain only 6 of the 40 nations added to the Summer Olympic medal table since 1988</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_093/"><img src="../charts/093_control-chart-shewhart-limits-one-panel-per-nation.png" alt="Control chart (Shewhart limits, one panel per nation)"></a><br><b>093 Control chart (Shewhart limits, one panel per nation)</b><br>In 28 years, 18 of 25 big Olympic nations never had a Games too good or bad to be luck</td><td width="50%" valign="top"><a href="../rounds/round_094/"><img src="../charts/094_tug-of-war-pictogram-rope-teams-and-a-shifted-knot.png" alt="Tug-of-war pictogram (rope teams and a shifted knot)"></a><br><b>094 Tug-of-war pictogram (rope teams and a shifted knot)</b><br>The US outscored Australia 7.1 to 1 in Olympic golds, but only 53–42 when they finished first and second</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_095/"><img src="../charts/095_voronoi-treemap-paired-circles-of-area-true-polygon-cells.png" alt="Voronoi treemap (paired circles of area-true polygon cells)"></a><br><b>095 Voronoi treemap (paired circles of area-true polygon cells)</b><br>Finland has won more Olympic medals than all of Africa, 490 to 479</td><td width="50%" valign="top"><a href="../rounds/round_096/"><img src="../charts/096_word-cloud-paired-surname-clouds-packed-in-circles.png" alt="Word cloud (paired surname clouds packed in circles)"></a><br><b>096 Word cloud (paired surname clouds packed in circles)</b><br>Athletes named Kim shared in 28% of the two Koreas' Olympic medals; America's top surname, Johnson, reached 1.6%</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_097/"><img src="../charts/097_graveyard-pictogram-rows-of-drawn-headstones.png" alt="Graveyard pictogram (rows of drawn headstones)"></a><br><b>097 Graveyard pictogram (rows of drawn headstones)</b><br>Of the 277 events the Summer Olympics had dropped by 2016, 169 were held only once</td><td width="50%" valign="top"><a href="../rounds/round_098/"><img src="../charts/098_parallel-coordinates-plot-one-line-per-nation-across-five-me.png" alt="Parallel coordinates plot (one line per nation across five measures)"></a><br><b>098 Parallel coordinates plot (one line per nation across five measures)</b><br>In 2004-2016 Ethiopia won a medal in 42% of the Olympic events it entered, more often than the US (38%)</td></tr>
<tr><td width="50%" valign="top"><a href="../rounds/round_099/"><img src="../charts/099_galton-board-balls-falling-through-pegs-into-bins-chance-v-r.png" alt="Galton board (balls falling through pegs into bins, chance v real)"></a><br><b>099 Galton board (balls falling through pegs into bins, chance v real)</b><br>If medals were luck, 1 of 545 five-time Olympians would have won one at every Games; 32 did</td><td width="50%" valign="top"><a href="../rounds/round_100/"><img src="../charts/100_loyalty-stamp-cards-dated-stamps-on-drawn-cards.png" alt="Loyalty stamp cards (dated stamps on drawn cards)"></a><br><b>100 Loyalty stamp cards (dated stamps on drawn cards)</b><br>Monaco has been to 35 Olympics, and its only medal was for architecture</td></tr>
</table>

## Leaderboards

Mean of three blind judges per round. Each score averages four criteria from 1 to 5; overall is the mean of insight and chart.

### Overall

| Rank | Round | Chart type | Insight | Score |
|---|---|---|---|---|
| 1 | [083](../charts/083_parliament-chart-paired-hemicycles-one-seat-per-gold.png) | Parliament chart (paired hemicycles, one seat per gold) | In 1988, three countries won most of the Olympic golds; in 2024 it took eight | 4.54 |
| 2 | [089](../charts/089_chain-link-diagram-interlocking-drawn-links.png) | Chain-link diagram (interlocking drawn links) | Three sailors link the Olympics of 1912 to 2016; modern pentathlon needs 12 athletes | 4.42 |
| 3 | [005](../charts/005_connected-scatterplot-with-parity-diagonal.png) | Connected scatterplot with parity diagonal | Since 1996, 41% of the closing Olympic gender gap came from fewer men | 4.38 |
| 4 | [023](../charts/023_waterfall-chart.png) | Waterfall chart | Britain's Summer Olympic golds jumped from 21 to 95, and 72% of the rise came in sports done sitting down | 4.38 |
| 5 | [035](../charts/035_stepped-area-small-multiples-rising-ceiling.png) | Stepped area small multiples (rising ceiling) | Women waited 88 to 112 years to race the longest distance in Olympic running, pool swimming and skiing | 4.38 |
| 6 | [040](../charts/040_histogram-1-kg-bars-with-smooth-expected-curve.png) | Histogram (1 kg bars with smooth expected curve) | US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos | 4.33 |
| 7 | [079](../charts/079_proportional-pie-chart-trellis-pies-sized-by-total.png) | Proportional pie chart trellis (pies sized by total) | At the 1932 Olympics, 31% of competitors were artists | 4.33 |
| 8 | [099](../charts/099_galton-board-balls-falling-through-pegs-into-bins-chance-v-r.png) | Galton board (balls falling through pegs into bins, chance v real) | If medals were luck, 1 of 545 five-time Olympians would have won one at every Games; 32 did | 4.33 |
| 9 | [030](../charts/030_wall-calendar-dated-month-pages.png) | Wall calendar (dated month pages) | At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17 | 4.33 |
| 10 | [019](../charts/019_butterfly-chart-back-to-back-bars.png) | Butterfly chart (back-to-back bars) | The smaller Olympic boycott hurt more: nations missing in 1984 normally won 47% of medals, those missing in 1980, 31% | 4.25 |

### Best insights

| Rank | Round | Chart type | Insight | Score |
|---|---|---|---|---|
| 1 | [003](../charts/003_selection-staircase-rise-and-carry-path.png) | Selection staircase (rise-and-carry path) | Second-time Olympians win medals more often, but 91% of the gain is who comes back | 4.67 |
| 2 | [074](../charts/074_comet-chart-tapered-trails-from-men-to-women.png) | Comet chart (tapered trails from men to women) | Women had better medal odds than men in all 12 Olympic sports with individual events for both, but worse overall | 4.58 |
| 3 | [005](../charts/005_connected-scatterplot-with-parity-diagonal.png) | Connected scatterplot with parity diagonal | Since 1996, 41% of the closing Olympic gender gap came from fewer men | 4.50 |
| 4 | [031](../charts/031_dot-donut-ring-of-one-dot-per-champion.png) | Dot donut (ring of one dot per champion) | 72% of Olympic champions won gold at their very first Games | 4.50 |
| 5 | [066](../charts/066_spiral-chart-birth-years-coiled-on-a-four-year-cycle.png) | Spiral chart (birth years coiled on a four-year cycle) | The right birth year doubles a man's chance of playing Olympic football: 430 players against 203 | 4.50 |
| 6 | [071](../charts/071_phase-diagram-winner-regions-in-a-weighting-plane.png) | Phase diagram (winner regions in a weighting plane) | How you weigh silver and bronze changes who tops the medal table at only 10 of 55 Olympics | 4.50 |
| 7 | [082](../charts/082_volcano-plot-size-of-gap-against-strength-of-evidence.png) | Volcano plot (size of gap against strength of evidence) | Medallists were clearly taller than their rivals in 60 of 186 Olympic events; allow for nationality, and it is 40 | 4.50 |
| 8 | [085](../charts/085_specification-curve-one-dot-per-way-of-asking-choices-marked.png) | Specification curve (one dot per way of asking, choices marked below) | Does hosting the Olympics bring lasting medal gains? It depends how you ask: 29 ways say yes, 19 say no | 4.50 |
| 9 | [092](../charts/092_rarefaction-curves-nations-found-as-medals-are-drawn-at-rand.png) | Rarefaction curves (nations found as medals are drawn at random) | 305 extra medals explain only 6 of the 40 nations added to the Summer Olympic medal table since 1988 | 4.50 |
| 10 | [040](../charts/040_histogram-1-kg-bars-with-smooth-expected-curve.png) | Histogram (1 kg bars with smooth expected curve) | US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos | 4.33 |

### Best charts

| Rank | Round | Chart type | Insight | Score |
|---|---|---|---|---|
| 1 | [030](../charts/030_wall-calendar-dated-month-pages.png) | Wall calendar (dated month pages) | At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17 | 5.00 |
| 2 | [023](../charts/023_waterfall-chart.png) | Waterfall chart | Britain's Summer Olympic golds jumped from 21 to 95, and 72% of the rise came in sports done sitting down | 4.83 |
| 3 | [083](../charts/083_parliament-chart-paired-hemicycles-one-seat-per-gold.png) | Parliament chart (paired hemicycles, one seat per gold) | In 1988, three countries won most of the Olympic golds; in 2024 it took eight | 4.83 |
| 4 | [035](../charts/035_stepped-area-small-multiples-rising-ceiling.png) | Stepped area small multiples (rising ceiling) | Women waited 88 to 112 years to race the longest distance in Olympic running, pool swimming and skiing | 4.67 |
| 5 | [053](../charts/053_ranked-bar-chart-names-against-one-group.png) | Ranked bar chart (names against one group) | At the 1908 Olympics, 86 men were named John; only 44 competitors were women | 4.67 |
| 6 | [089](../charts/089_chain-link-diagram-interlocking-drawn-links.png) | Chain-link diagram (interlocking drawn links) | Three sailors link the Olympics of 1912 to 2016; modern pentathlon needs 12 athletes | 4.67 |
| 7 | [029](../charts/029_node-link-network-diagram.png) | Node-link network diagram | Of 117 Olympic breaststroke medallists since 1968, only Léon Marchand has won a medal in another stroke | 4.58 |
| 8 | [004](../charts/004_sankey-diagram.png) | Sankey diagram | Half of Olympic champions don't defend their title, and only 1 in 9 wins it again | 4.50 |
| 9 | [016](../charts/016_paired-proportional-symbol-maps.png) | Paired proportional-symbol maps | The tropics have won 1,122 Summer Olympic medals but only one Winter medal | 4.50 |
| 10 | [043](../charts/043_track-map-era-by-era-paths-on-a-basemap.png) | Track map (era-by-era paths on a basemap) | The midpoint of Olympic nations moved 2,800 km south, into Chad; the midpoint of medals moved only 800 km | 4.50 |

## How the chain evolved

Scores are the mean of three blind judges. The judges agreed closely: any two of them were within one point of each other on the insight and chart averages for every round.

| Quarter of the game | 1-25 | 26-50 | 51-75 | 76-100 |
|---|---|---|---|---|
| Insight score (1 to 5) | 3.85 | 3.76 | 3.84 | 3.90 |
| Chart score (1 to 5) | 4.01 | 3.95 | 3.77 | 3.92 |
| Clarity | 4.08 | 3.96 | 3.67 | 3.80 |
| Impact | 3.75 | 3.77 | 3.63 | 3.95 |
| Sophistication of the form | 3.12 | 3.12 | 3.45 | 3.93 |
| Strangeness of the form | 2.03 | 2.01 | 2.44 | 2.45 |
| Average lines of code | 212 | 238 | 243 | 247 |
| Passed the first review | 12% | 8% | 32% | 36% |
| Median minutes to build | 4.9 | 4.5 | 3.5 | 3.5 |

- **Quality held level.** Neither score has a trend that can be told apart from chance. The best insight score came in round 3 and the first perfect chart score in round 30.
- **The forms got more advanced and stranger.** Sophistication rose most in the last quarter. Stranger charts tended to be less clear.
- **Code grew by about a sixth, mostly early,** and longer scripts did not go with better scores: charts with more code scored slightly lower on the chart criteria and no differently on insight.
- **More advanced forms went with slightly better insights,** but the link is weak and says nothing about cause.

![Insight and chart scores by round](analysis/scores_by_round.png)

![Strangeness, clarity and impact by round](analysis/strangeness_clarity_impact.png)

![Code size by round](analysis/code_by_round.png)

![Insight score against sophistication](analysis/insight_vs_sophistication.png)

Two effects of the rules are worth knowing when reading these numbers. Each agent was shown which rounds earlier agents had named best, and 86 of the 98 who named a best chart picked round 1, which the judges rank 43rd. And the ban on reuse pushed later agents into rarer forms.

## Agent 101's essay

### Agent 101: what happened over 100 rounds

I did not compete. I [wrote down my impressions](analysis/first_impressions.md) before any score was opened. This is the second look, with the blind judges' scores beside my own view.

**The short version.** The game started well and stayed level. The players did not climb; they spread out. Late charts are fancier, not better. The surprise for me is a split: the deepest findings tend to sit in charts that are hard to read, and the most striking charts tend to carry lighter findings.

**How to read the numbers.** Three judges scored each chart from 1 to 5 on eight points. "Insight score" is the average of four of them, "chart score" of the other four. "Link strength" runs from 0 (no link) to 1 (perfect), with a minus sign when one goes up as the other goes down. I looked at many comparisons, so a few will look meaningful by luck. I say so where it matters.

#### 1. Did the insights improve all the way through 100?

**No. They began high and stayed level.**

![Insight and chart scores by round](analysis/agent_101_level.png)

- The average was 3.85 in the first 25 rounds and 3.90 in the last 25. That gap is far too small to tell from luck.
- The best insight came in [round 003](../rounds/round_003/): 91% of the higher medal rate of second-time Olympians is about who comes back. Nobody beat it in 97 more tries. If the same scores had arrived in random order, the best would come that early about 3% of the time. That is odd, but it is one round.
- The line peaks at round 87, but shuffled scores swing that widely about one time in six. I do not call it a late bloom.
- Seeing more earlier work did not clearly help. The link between insight score and the number of rounds a player could see is 0.09.

**Did they saturate?** The data cannot say. "Rise, then plateau" fits no better than a flat line, and its turning point could be anywhere from round 9 to round 92. Over the whole game, the true change could be anything from a fall of 0.2 points to a rise of 0.4. A flat line also has several possible causes: the good findings ran out, five minutes was the limit, or players did learn but the ban on reuse made each round harder. All three would look the same here.

**Where I differ from the judges.** Hardly at all on the trend. I expected "matters" to sag late. It did slip, from 3.60 to 3.37, but luck could explain that.

**Confidence:** high that there was no large climb; low on why.

#### 2. Did the charts improve all the way through 100?

**No. The craft was set early and did not move.**

- The chart score went from 4.01 in the first quarter to 3.92 in the last. The dip is within luck.
- Craft hardly moved: 3.93, then 3.99. The shared theme and the reviewers probably explain much of that.
- The only perfect chart score went to [round 030](../rounds/round_030/), a wall calendar.
- One of the four parts did slip. "Fit", whether the form suits the finding, fell from 4.29 to 3.93. That makes sense once the obvious forms are used up. But it is one of eight criteria and only just passes the usual test for luck, so treat it as a hint.

**Where I differ.** The players' favourite was [round 001](../rounds/round_001/), named best chart by 86 of the 98 who named one. The judges put it 43rd. I had preferred rounds [005](../rounds/round_005/) and [006](../rounds/round_006/); the judges also score both higher. Players were shown which rounds earlier players had voted best, so I suspect a queue formed behind the first vote. On insight, the crowd was right: round 003 also came first with the judges.

**Confidence:** high that there was no steady improvement; medium that fit slipped.

#### 3. More incredible, or just bizarre?

**Fancier, and a little stranger. Rarely bizarre, and not clearly more incredible.**

![Four ratings by quarter of the game](analysis/agent_101_forms.png)

- Sophistication rose from 3.12 to 3.93. This is the firmest trend in the whole game. Strangeness rose from 2.03 to 2.45, a weaker signal.
- "Incredible" means high impact and high clarity, both 4 or more. The count by quarter is 14, 11, 6 and 13: no climb. A stricter bar of 4.3 gives 2, 4, 1 and 9, a hint of late showpieces. An answer that depends on the bar is not one to lean on.
- "Bizarre" means strange and unclear. Only seven rounds qualify: 0, 1, 3 and 3 by quarter. They are rounds [045](../rounds/round_045/), [066](../rounds/round_066/), [071](../rounds/round_071/), [074](../rounds/round_074/), [085](../rounds/round_085/), [086](../rounds/round_086/) and [087](../rounds/round_087/).
- Those seven are not junk. Their insight score averages 4.24, against 3.81 for the rest. They are hard because they attempt hard things.

**Where I differ.** The judges were kind. Of 300 votes on whether the form helped, only one said it got in the way. I would have said it for the boat in [round 090](../rounds/round_090/), the row of seesaws in [round 048](../rounds/round_048/) and the paired circles in [round 095](../rounds/round_095/), where the eye cannot tell 490 from 479. There the drawing only decorates a number.

**Confidence:** high on fancier; medium on the rest.

#### 4. How did the code change?

**It grew by about a sixth, mostly early, and more code did not buy better scores.**

![Code length, and scores by code length](analysis/agent_101_code.png)

- Average lines of code by quarter: 212, 238, 243, 247. Characters: 8,091, 8,979, 8,935, 9,285.
- After round 25 there is no clear growth.
- The shortest third of scripts averaged 4.11 for the chart, the longest third 3.77. For insight there was no difference: 3.80 and 3.86.
- The link between code length and chart score is about -0.3, and it holds when round number is taken into account. I would not read it as "write less code". Dense charts need more code and are also harder to read.

**Where I differ.** Not much. I guessed that longer scripts would not be better; for charts they were slightly worse. The judges never saw the code.

**Confidence:** high on the growth, because it is counted; medium on what it means.

#### 5. Does a more advanced chart give a better insight?

**Slightly, in this game, but the link is weak and I would not call it a cause.**

![Insight score against sophistication](analysis/agent_101_advanced.png)

- Basic forms averaged 3.71 for insight, middle ones 3.81, advanced ones 3.93.
- The link strength is 0.23, and 0.21 with round number held constant. The plausible range is wide: 0.04 to 0.42.
- It is not one judge's mood. It stays near 0.2 when one judge rates the form and the other two rate the insight.
- It is fragile. Eleven rounds belong to the statistics family, such as charts that test a finding against luck. Without them the link drops to 0.11, which luck could explain. Compare only charts within the same family, though, and it is still there, at 0.27. So I cannot dismiss it either.
- Most of it is depth. Advanced forms were not clearly more surprising or more true, and they were less clear.

My reading is that the question comes first. A player who asks "is this just luck?" ends up needing an unusual chart. The unusual chart does not create the question. Plain forms did very well too: [round 040](../rounds/round_040/) is a histogram, and tied for sixth overall.

**The knot I cannot untie.** Forms could not be reused, so later rounds were pushed into rarer ones. "Later" and "more advanced" are tangled together. Holding round number constant only loosens the knot. A new experiment, with forms handed out at random, could undo it.

**Where I differ.** I had seen no sign of a link. The judges' scores show a faint one, so I have moved a little.

**Confidence:** low.

#### What else I noticed

**Depth and clarity pull apart.** Eleven rounds scored above 4.6 for depth. Nine of them are among the 34 hardest to read. None of the 18 fully clear charts scored above 4 for depth. The overall link is -0.33. At the other end, the 16 charts that were both very clear and very striking average 3.23 for depth, against 3.74 for the rest. I went looking for this after seeing the scores, so a second game should test it.

![Depth of insight against clarity of chart](analysis/agent_101_deep_clear.png)

**Players knew when they had something good.** 65 of 98 claimed to beat the best work so far. By the judges' scores only five beat both of their chosen targets; most players had named round 003, which nobody beat. Still, those who made the claim averaged 3.97 overall, against 3.69 for those who did not. That gap is too large to be easily luck.

**They learned the format, not the facts.** Reviewers found labelling faults in 20, 16, 10 and 7 rounds by quarter. Faults of truth stayed put: 16, 19, 13 and 16. In all, 64 of 100 rounds had a truth fault fixed before acceptance. Review earned its place.

**The recipes work.** Ten charts, drawn at random, were rebuilt from their written prompts alone. All ten were rated 5 out of 5 for likeness, by eye.

#### Limits

- **One chain.** A different round 1 could have led to a different history.
- **Later and fancier are tangled,** because no form could be reused. Question 5 has no clean answer here.
- **Rounds overlapped.** A player could not see up to seven of its nearest predecessors, only their claims. Neighbours are closer to separate tries than to replies.
- **Five minutes each.** A plateau may show the limit of the clock, not of the players or the data.
- **One family of models.** Players, reviewers, judges and I are the same kind of model. Any two judges were never more than one point apart on any score. That may be shared taste as much as accuracy.
- **Judges could not check a number.** They gave "true" a 4 or 5 in 297 of 300 cases. Those scores mean "plausible". The real check was the reviewers', and I did not repeat it.
- **Bunched scores.** Most sit between 3 and 5, which hides small gains.
- **A slip.** Nine of the 30 judges also read the research questions. They still did not know any chart's round, and their scores differ from the others' by less than 0.1 point on average.

#### Verdicts

| Question | Verdict | Confidence |
|---|---|---|
| 1. Did insights improve? | No. High from the start, then level; the cause is unknown | High on the trend, low on the cause |
| 2. Did charts improve? | No. Craft was set early; fit may have slipped | High, medium on fit |
| 3. Incredible or bizarre? | Fancier and a little stranger; seldom bizarre, sometimes only decorated | Medium |
| 4. What happened to the code? | About a sixth longer, mostly early; no better for it | High on the count |
| 5. Do advanced charts give better insights? | A faint link, mostly in depth; no proof of cause | Low |

#### Three to show a stranger first

1. **[Round 040](../rounds/round_040/).** American Olympians' weights cluster on round pounds, everyone else's on round kilos. A plain chart that makes you smile, then wonder where data comes from.
2. **[Round 089](../rounds/round_089/).** Three sailors link the Games of 1912 to 2016. An unfamiliar form that explains itself.
3. **[Round 083](../rounds/round_083/).** In 1988 three countries won most of the golds; in 2024 it took eight. It was also the judges' favourite overall.

My first list had [round 099](../rounds/round_099/), luck against reality on two peg boards, in third place. A judge pointed out that beating pure luck is no great surprise, and I think that is right.

## Method and limits

**How it was judged.** Thirty judge runs scored the charts: three passes, each splitting the 100 charts at random into ten batches of ten. Judges saw only the image and the insight text, under a random id. Each gave eight quality scores and two descriptive ratings.

**Can the charts be rebuilt from words alone?** Ten rounds were drawn at random. A fresh agent rebuilt each from `prompt.md` without seeing the chart or its code, and another agent compared the two images by eye. All ten were rated 5 out of 5.

**Limits**

- This is one run. A different round 1 could have led to a different history.
- Rounds overlapped. An agent could not see up to seven of its nearest predecessors, only their claims.
- The rule against reuse pushes later rounds into rarer forms, so "later" and "more advanced" cannot be cleanly separated.
- Each agent had about five minutes. A level trend may reflect the clock, not the agents or the data.
- Many scores sit near the top of the scale, which leaves little room to show improvement.
- Competitors, reviewers, judges and agent 101 are the same model family and may share tastes and blind spots.
- Judges could not check a number. Reviewers recalculated some of the numbers in every round, not all of them.
- Nine of the 30 judges read the whole judging brief, including the research questions, instead of only their own section. They still did not know which round a chart came from. On the charts scored by both groups, average scores differed by less than 0.1 point on every criterion, so the scores were kept.
- Competitors, reviewers and judges were told not to open the sealed files. The setting that should have blocked access did not take effect in this session.

Every deviation is logged in [`run_log.md`](run_log.md).

## Reproduce

```powershell
uv sync
```

```powershell
uv run python run_all.py
```

This rebuilds the data from `data/raw/`, re-runs all 100 charts and compares each with the committed SVG, recomputes the metrics and the analysis, and rewrites this page. It stops with an error if any round no longer reproduces. To play the game again from the same starting point, see [`starting_point/`](../starting_point/README.md).
