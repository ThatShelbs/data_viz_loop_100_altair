# 100 agents, one dataset, 100 charts

One hundred Claude agents each built one Altair chart from the same Olympic dataset (1896 to 2026). Each had to beat every chart accepted before it, with a chart type and an insight nobody had used. Blind judges then scored all 100, and agent 101 reviewed how the game evolved.

- **All 100 charts:** [`charts/`](charts/)
- **Results, leaderboards and gallery:** [`results/RESULTS.md`](results/RESULTS.md)
- **Agent 101's review:** [`results/AGENT_101.md`](results/AGENT_101.md)
- **Play the same game yourself:** [`starting_point/`](starting_point/README.md)

## Quick start

Needs [uv](https://docs.astral.sh/uv/). Windows, PowerShell.

```powershell
uv sync
```

```powershell
uv run python run_all.py
```

This rebuilds the data, all 100 charts, the metrics, the analysis and the results from `data/raw/`, and stops if any chart no longer reproduces. To run one chart:

```powershell
uv run python -m rounds.round_042.chart
```

## Layout

| Path | What it holds |
|---|---|
| `charts/` | Every final chart as a flat image folder |
| `rounds/round_NNN/` | One round: `chart.py`, `chart.png`, `chart.svg`, `insight.md`, `prompt.md`, `facts.json`, `meta.json` |
| `rounds/_rejected/` | Attempts that failed review |
| `data/` | Raw files, prepared tables, reference geography and the data card |
| `src/` | Data preparation and the Slipstream theme |
| `tools/` | The game's machinery: worker pool, claims, checks, review, status |
| `results/` | Ledger, registry, contact sheets, blind scores, analysis and write-ups |
| `analysis/` | Scripts behind the results |
| `judging/`, `sealed/` | The judging brief, the blind pack and the key |
| `starting_point/` | Frozen spec and kit for replaying the game |
| `docs/GAME_SPEC.md` | The full rules |

## All rounds

Overall is the mean of the insight and chart scores from three blind judges, 1 to 5.

| # | Chart | Insight | Family | Overall |
|---|---|---|---|---|
| [001](rounds/round_001/) | [Diverging unit grid](charts/001_diverging-unit-grid.png) | On average, Olympic hosts add 59 events they skipped last time and medal in just 3 | unit and pictorial | 3.92 |
| [002](rounds/round_002/) | [Crossing share lines with confidence bands](charts/002_crossing-share-lines-with-confidence-bands.png) | In the same weight class, the tallest third won 50% of taekwondo medals but 29% of weightlifting medals | uncertainty and statistics | 3.58 |
| [003](rounds/round_003/) | [Selection staircase (rise-and-carry path)](charts/003_selection-staircase-rise-and-carry-path.png) | Second-time Olympians win medals more often, but 91% of the gain is who comes back | change over time | 4.17 |
| [004](rounds/round_004/) | [Sankey diagram](charts/004_sankey-diagram.png) | Half of Olympic champions don't defend their title, and only 1 in 9 wins it again | flow and network | 3.96 |
| [005](rounds/round_005/) | [Connected scatterplot with parity diagonal](charts/005_connected-scatterplot-with-parity-diagonal.png) | Since 1996, 41% of the closing Olympic gender gap came from fewer men | relationship | 4.38 |
| [006](rounds/round_006/) | [Stacked name columns (typographic tile histogram)](charts/006_stacked-name-columns-typographic-tile-histogram.png) | Track and field or boxing gave 45 of 82 newcomers their first Olympic medal; swimming gave 2 | unit and pictorial | 4.17 |
| [007](rounds/round_007/) | [Vector fan from a common origin](charts/007_vector-fan-from-a-common-origin.png) | Since the 1960s, Olympic high jumpers have grown 6 cm without gaining weight, while shot putters have gained 14 kg | relationship | 4.12 |
| [008](rounds/round_008/) | [Funnel plot (chance limits narrowing with sample size)](charts/008_funnel-plot-chance-limits-narrowing-with-sample-size.png) | Only 5 of 88 nations turn Olympic medals into gold more often than chance predicts | uncertainty and statistics | 4.17 |
| [009](rounds/round_009/) | [Nested proportional circles (ring and disc matrix)](charts/009_nested-proportional-circles-ring-and-disc-matrix.png) | Europe sent 47% smaller teams than usual to Melbourne in 1956, but full-size teams to Sydney in 2000 | comparison | 3.71 |
| [010](rounds/round_010/) | [Concentration curves (Lorenz plot)](charts/010_concentration-curves-lorenz-plot.png) | Half of Summer Olympic teams brought ten athletes or fewer, and together they won 25 of 4,743 medals | distribution | 3.54 |
| [011](rounds/round_011/) | [Paired stacked columns](charts/011_paired-stacked-columns.png) | The Soviet Union broke up and kept its medal haul; Germany united and lost 70% of its | comparison | 4.04 |
| [012](rounds/round_012/) | [Marimekko (variable-width mosaic)](charts/012_marimekko-variable-width-mosaic.png) | Women won 59% of China's Olympic medals, though only 43% of medals were in women's events | part-to-whole | 3.79 |
| [013](rounds/round_013/) | [Heatmap (sport by age-band matrix)](charts/013_heatmap-sport-by-age-band-matrix.png) | In 15 Olympic sports, ages 30-34 clearly won medals more often than ages 20-24; the reverse held in 5 | table and matrix | 3.46 |
| [014](rounds/round_014/) | [Ridgeline plot](charts/014_ridgeline-plot.png) | Women's Olympic gymnastics got five years younger from 1964 to 1980, and by 2024 was five years older again | distribution | 4.00 |
| [015](rounds/round_015/) | [Chord diagram](charts/015_chord-diagram.png) | About 3 in 4 Olympic flag changes happened because the country changed, not the athlete | flow and network | 3.75 |
| [016](rounds/round_016/) | [Paired proportional-symbol maps](charts/016_paired-proportional-symbol-maps.png) | The tropics have won 1,122 Summer Olympic medals but only one Winter medal | geospatial | 3.83 |
| [017](rounds/round_017/) | [Arc diagram (two-sided, one line per athlete)](charts/017_arc-diagram-two-sided-one-line-per-athlete.png) | Of the 100 Olympians who did both Summer and Winter Games in 1948-2016, 43 paired track and field with bobsleigh | flow and network | 3.83 |
| [018](rounds/round_018/) | [Survival curves (Kaplan-Meier step plot)](charts/018_survival-curves-kaplan-meier-step-plot.png) | Half of new Olympic nations wait 40 years or more for a first medal; big first teams wait 8 | uncertainty and statistics | 4.04 |
| [019](rounds/round_019/) | [Butterfly chart (back-to-back bars)](charts/019_butterfly-chart-back-to-back-bars.png) | The smaller Olympic boycott hurt more: nations missing in 1984 normally won 47% of medals, those missing in 1980, 31% | comparison | 4.25 |
| [020](rounds/round_020/) | [Height lineup (human figures drawn to scale)](charts/020_height-lineup-human-figures-drawn-to-scale.png) | The average woman in Olympic basketball is taller than 55% of Olympic men | unit and pictorial | 3.96 |
| [021](rounds/round_021/) | [Lexis diagram (age-by-year life lines)](charts/021_lexis-diagram-age-by-year-life-lines.png) | Olympians of 1936 lost two Games to war, yet 6.9% were back in 1948, over double their era's peacetime rate | change over time | 3.71 |
| [022](rounds/round_022/) | [Slopegraph](charts/022_slopegraph.png) | The age gap between men and women narrowed in 12 of 15 Olympic sports, almost vanishing in track and field | change over time | 3.42 |
| [023](rounds/round_023/) | [Waterfall chart](charts/023_waterfall-chart.png) | Britain's Summer Olympic golds jumped from 21 to 95, and 72% of the rise came in sports done sitting down | change over time | 4.38 |
| [024](rounds/round_024/) | [Dumbbell plot (ranked rows with directional heads)](charts/024_dumbbell-plot-ranked-rows-with-directional-heads.png) | Count every medal handed to an athlete, and Serbia jumps from 31st to 11th in the Rio table | ranking | 3.96 |
| [025](rounds/round_025/) | [Podium glyph matrix](charts/025_podium-glyph-matrix.png) | Olympic pool sweeps ended by rule: 34 when nations could enter three, none when limited to two | unit and pictorial | 4.21 |
| [026](rounds/round_026/) | [Bullet chart](charts/026_bullet-chart.png) | Boxing awards 6% of Olympic medals but supplies 14% of the extra ones hosts win at home | comparison | 3.54 |
| [027](rounds/round_027/) | [Circle packing (nation > athlete > medal)](charts/027_circle-packing-nation-athlete-medal.png) | One swimmer won 7 of Zimbabwe's 8 Olympic medals; seven other nations with 4+ owe one athlete half or more | hierarchy | 3.67 |
| [028](rounds/round_028/) | [UpSet plot (set-intersection matrix with bars)](charts/028_upset-plot-set-intersection-matrix-with-bars.png) | Olympic podiums with no European now outnumber all-European ones, 20% to 13%; it used to be 9% to 40% | part-to-whole | 3.58 |
| [029](rounds/round_029/) | [Node-link network diagram](charts/029_node-link-network-diagram.png) | Of 117 Olympic breaststroke medallists since 1968, only Léon Marchand has won a medal in another stroke | flow and network | 4.25 |
| [030](rounds/round_030/) | [Wall calendar (dated month pages)](charts/030_wall-calendar-dated-month-pages.png) | At the pace of 1932, the Paris 2024 Olympics would have lasted 45 days, not 17 | table and matrix | 4.33 |
| [031](rounds/round_031/) | [Dot donut (ring of one dot per champion)](charts/031_dot-donut-ring-of-one-dot-per-champion.png) | 72% of Olympic champions won gold at their very first Games | part-to-whole | 4.17 |
| [032](rounds/round_032/) | [Bubble chart (labelled scatter with parity diagonal)](charts/032_bubble-chart-labelled-scatter-with-parity-diagonal.png) | When an Olympic champion leaves, a compatriot wins the next title about as often (24%) as returning champions do (23%) | relationship | 3.79 |
| [033](rounds/round_033/) | [Hexbin map (labelled hexagonal tiling of a two-variable plane)](charts/033_hexbin-map-labelled-hexagonal-tiling-of-a-two-variable-plane.png) | Guessing an Olympian's sport from body size works 58% of the time for extreme builds, 16% for average builds | distribution | 3.88 |
| [034](rounds/round_034/) | [Gantt timeline (streak bars)](charts/034_gantt-timeline-streak-bars.png) | In 20 years, 13 long American winning streaks ended; Germany broke four of them at Rome 1960 | change over time | 3.83 |
| [035](rounds/round_035/) | [Stepped area small multiples (rising ceiling)](charts/035_stepped-area-small-multiples-rising-ceiling.png) | Women waited 88 to 112 years to race the longest distance in Olympic running, pool swimming and skiing | change over time | 4.38 |
| [036](rounds/round_036/) | [Treemap (squarified tiles in era strips)](charts/036_treemap-squarified-tiles-in-era-strips.png) | 52 nations won Olympic medals before ever sending a woman; 29 sent their first after 1945 | hierarchy | 3.38 |
| [037](rounds/round_037/) | [Forest plot (rates with confidence intervals)](charts/037_forest-plot-rates-with-confidence-intervals.png) | After six or more straight Olympic titles, 48% of beaten nations won straight back, against 13% after a single title | uncertainty and statistics | 3.62 |
| [038](rounds/round_038/) | [Bullseye chart (concentric distance rings)](charts/038_bullseye-chart-concentric-distance-rings.png) | Olympic hosts win 25% more medals than usual, but the nations next door get no clear boost | geospatial | 3.62 |
| [039](rounds/round_039/) | [Waffle chart small multiples (10 by 10 grids)](charts/039_waffle-chart-small-multiples-10-by-10-grids.png) | Olympic medallists who come back win another medal 36% of the time; for everyone else who returns, it is 8% | unit and pictorial | 3.75 |
| [040](rounds/round_040/) | [Histogram (1 kg bars with smooth expected curve)](charts/040_histogram-1-kg-bars-with-smooth-expected-curve.png) | US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos | distribution | 4.33 |
| [041](rounds/round_041/) | [Beeswarm (packed dots on one shared axis)](charts/041_beeswarm-packed-dots-on-one-shared-axis.png) | Asia won 34% of its Summer medals in sports added since 1964; the rest of the world, 10% | distribution | 3.58 |
| [042](rounds/round_042/) | [Radial bar chart (one spoke per event, split by nationality)](charts/042_radial-bar-chart-one-spoke-per-event-split-by-nationality.png) | At the 1904 St. Louis Olympics, Americans faced no foreign opponent in 43 of 95 events | part-to-whole | 3.62 |
| [043](rounds/round_043/) | [Track map (era-by-era paths on a basemap)](charts/043_track-map-era-by-era-paths-on-a-basemap.png) | The midpoint of Olympic nations moved 2,800 km south, into Chad; the midpoint of medals moved only 800 km | geospatial | 4.17 |
| [044](rounds/round_044/) | [Bump chart (rank lines with nation badges)](charts/044_bump-chart-rank-lines-with-nation-badges.png) | US women alone would have finished 2nd at Rio 2016, ahead of the US men, up from 13th in 1976 | ranking | 4.17 |
| [045](rounds/round_045/) | [Ternary plot (triangle of three shares)](charts/045_ternary-plot-triangle-of-three-shares.png) | Jamaica won every Summer medal against the clock or tape; next door, Cuba won 73% by beating an opponent | part-to-whole | 3.54 |
| [046](rounds/round_046/) | [100% stacked area chart (paired panels)](charts/046_100-stacked-area-chart-paired-panels.png) | China, Japan and the Koreas win 6% of men's heaviest-class combat and lifting medals but 37% of women's | part-to-whole | 3.75 |
| [047](rounds/round_047/) | [Pictogram queue (one-in-N isotype rows)](charts/047_pictogram-queue-one-in-n-isotype-rows.png) | 1 in 17 Olympic pairs share a surname, 25 times more often than chance | unit and pictorial | 4.12 |
| [048](rounds/round_048/) | [Seesaw pictogram (balance beams tilted by the gap)](charts/048_seesaw-pictogram-balance-beams-tilted-by-the-gap.png) | Synchronized divers are 33% closer in weight to their partner than to rivals; two-person dinghy crews are 23% further apart | unit and pictorial | 3.67 |
| [049](rounds/round_049/) | [Box plot (box-and-whisker by Games, every couple dotted)](charts/049_box-plot-box-and-whisker-by-games-every-couple-dotted.png) | The height gap between Olympic pairs skaters grew from 14 cm in the 1960s to 25 cm in the 2010s | distribution | 3.75 |
| [050](rounds/round_050/) | [Running balance lines (cumulative surplus over fair share) with medal bead strip](charts/050_running-balance-lines-cumulative-surplus-over-fair-share-wit.png) | Women have won the last 21 individual dressage medals, though 37% of the riders were men | change over time | 3.88 |
| [051](rounds/round_051/) | [Split violin plot (men left, women right)](charts/051_split-violin-plot-men-left-women-right.png) | Male Olympic runners are 16 kg lighter at 10,000 m than at 100 m; speed skaters differ by 1 kg | distribution | 3.75 |
| [052](rounds/round_052/) | [Decision tree on a probability axis](charts/052_decision-tree-on-a-probability-axis.png) | Up to three yes-or-no questions sorted Rio's Olympians from a 6% medal rate to 50% | hierarchy | 4.08 |
| [053](rounds/round_053/) | [Ranked bar chart (names against one group)](charts/053_ranked-bar-chart-names-against-one-group.png) | At the 1908 Olympics, 86 men were named John; only 44 competitors were women | ranking | 4.21 |
| [054](rounds/round_054/) | [Barcode plot (sorted outcome stripes)](charts/054_barcode-plot-sorted-outcome-stripes.png) | Keeping an Olympic medal team together brought no clear edge: 59% won a medal again, against 67% of rebuilt teams | uncertainty and statistics | 3.67 |
| [055](rounds/round_055/) | [Dendrogram (hierarchical clustering tree of sports)](charts/055_dendrogram-hierarchical-clustering-tree-of-sports.png) | Olympic sports form two families: all 16 teams that overperform at riding underperform at weightlifting | hierarchy | 3.62 |
| [056](rounds/round_056/) | [Radar chart (paired spider webs against a circle)](charts/056_radar-chart-paired-spider-webs-against-a-circle.png) | Olympic decathletes weigh almost exactly the average of their ten specialists, yet even the closest average about 7 kg lighter | comparison | 3.88 |
| [057](rounds/round_057/) | [Back-to-back stem-and-leaf plot](charts/057_back-to-back-stem-and-leaf-plot.png) | Riders won 45 of the 74 Olympic medals taken by athletes aged 50 and over, 1948-2016 | distribution | 3.46 |
| [058](rounds/round_058/) | [Choropleth map (diverging country fills)](charts/058_choropleth-map-diverging-country-fills.png) | Africa wins 71% of its Summer Olympic medals in track and field; Asia wins 4% there | geospatial | 3.33 |
| [059](rounds/round_059/) | [Connection map (curved links between places on a world map)](charts/059_connection-map-curved-links-between-places-on-a-world-map.png) | By the sports it wins in, Cuba's closest Olympic match is Uzbekistan; 17 of 40 nations match across continents | geospatial | 3.46 |
| [060](rounds/round_060/) | [Funnel chart (centred narrowing stages)](charts/060_funnel-chart-centred-narrowing-stages.png) | Only 1 in 41 Olympic medallists has won gold, silver and bronze | part-to-whole | 3.62 |
| [061](rounds/round_061/) | [Area-proportional Venn diagrams (two-set Euler circles)](charts/061_area-proportional-venn-diagrams-two-set-euler-circles.png) | 71% of US Olympic swimming champions won gold only in relays; for the rest of the world it is 33% | part-to-whole | 3.92 |
| [062](rounds/round_062/) | [Circular year calendar (ring arcs on a 12-month clock)](charts/062_circular-year-calendar-ring-arcs-on-a-12-month-clock.png) | Six of the nine Summer Olympics in 1956-1988 strayed outside July and August; only one of nine has since | change over time | 3.42 |
| [063](rounds/round_063/) | [Lollipop chart small multiples (stems from zero by roster rank)](charts/063_lollipop-chart-small-multiples-stems-from-zero-by-roster-ran.png) | Olympic women's volleyball teams have grown 5 cm at the tall end and not at all at the short end | comparison | 4.08 |
| [064](rounds/round_064/) | [Shift function (change at every percentile)](charts/064_shift-function-change-at-every-percentile.png) | In 44 years, the heavy end of the men's Olympic field gained 10 kg; the light end, only 2 kg | distribution | 4.00 |
| [065](rounds/round_065/) | [Wedge chart (gap between two paths sliced by cause)](charts/065_wedge-chart-gap-between-two-paths-sliced-by-cause.png) | Sport for sport, Olympic women got 2.7 cm taller from 1976 to 2016; their overall average rose only 0.5 cm | change over time | 3.96 |
| [066](rounds/round_066/) | [Spiral chart (birth years coiled on a four-year cycle)](charts/066_spiral-chart-birth-years-coiled-on-a-four-year-cycle.png) | The right birth year doubles a man's chance of playing Olympic football: 430 players against 203 | change over time | 4.21 |
| [067](rounds/round_067/) | [Percentile fan chart (nested quantile bands over time)](charts/067_percentile-fan-chart-nested-quantile-bands-over-time.png) | Olympic wrestling limited its heaviest class to 120 kg; in 2004, 31 of 40 men were listed at exactly that | change over time | 3.42 |
| [068](rounds/round_068/) | [Sunburst (paired two-ring sunbursts)](charts/068_sunburst-paired-two-ring-sunbursts.png) | A third of athletes from the tiniest Olympic teams enter one of four sprints; from the biggest, it is 1.5% | hierarchy | 3.92 |
| [069](rounds/round_069/) | [Icicle chart (left-to-right partition)](charts/069_icicle-chart-left-to-right-partition.png) | Rio 2016 had 306 gold medal events but only 143 different contests | hierarchy | 3.42 |
| [070](rounds/round_070/) | [Origin-destination dot matrix (one dot per boxer, staircase)](charts/070_origin-destination-dot-matrix-one-dot-per-boxer-staircase.png) | When Olympic boxers come back in a new weight class, 91% of the time it is a heavier one | table and matrix | 3.79 |
| [071](rounds/round_071/) | [Phase diagram (winner regions in a weighting plane)](charts/071_phase-diagram-winner-regions-in-a-weighting-plane.png) | How you weigh silver and bronze changes who tops the medal table at only 10 of 55 Olympics | uncertainty and statistics | 4.25 |
| [072](rounds/round_072/) | [Covariance ellipse plot (one tilted body-size ellipse per sport)](charts/072_covariance-ellipse-plot-one-tilted-body-size-ellipse-per-spo.png) | The height gap between Olympic men's sports has grown 57% since the 1960s | distribution | 3.75 |
| [073](rounds/round_073/) | [Tally chart (five-bar gates)](charts/073_tally-chart-five-bar-gates.png) | From 1988 to 2016, Summer Olympic hosts won 20% of brand-new events but only 7% of established ones | unit and pictorial | 3.83 |
| [074](rounds/round_074/) | [Comet chart (tapered trails from men to women)](charts/074_comet-chart-tapered-trails-from-men-to-women.png) | Women had better medal odds than men in all 12 Olympic sports with individual events for both, but worse overall | comparison | 3.88 |
| [075](rounds/round_075/) | [Voronoi map (world divided by nearest host city)](charts/075_voronoi-map-world-divided-by-nearest-host-city.png) | Africa has never hosted the Summer Olympics; for 33 of its 54 nations, the nearest host is Athens | geospatial | 4.25 |
| [076](rounds/round_076/) | [Tile grid map (one equal square per nation)](charts/076_tile-grid-map-one-equal-square-per-nation.png) | Since 1980, women have won the first Olympic gold for 20 nations; before that, for 1 | geospatial | 3.58 |
| [077](rounds/round_077/) | [Mirrored stream chart (stacked areas above and below one spine)](charts/077_mirrored-stream-chart-stacked-areas-above-and-below-one-spin.png) | In 1988 Bulgaria and Romania out-medalled Britain, France and Italy combined; by 2024 they trailed 16 to 169 | change over time | 3.96 |
| [078](rounds/round_078/) | [Flower glyph field (petals show events entered)](charts/078_flower-glyph-field-petals-show-events-entered.png) | All-rounders won all 210 medals on five men's Olympic gymnastics apparatus in 1936-1992, but only half in 1996-2016 | unit and pictorial | 4.17 |
| [079](rounds/round_079/) | [Proportional pie chart trellis (pies sized by total)](charts/079_proportional-pie-chart-trellis-pies-sized-by-total.png) | At the 1932 Olympics, 31% of competitors were artists | part-to-whole | 4.33 |
| [080](rounds/round_080/) | [Event-aligned spaghetti plot (one line per host, bold average)](charts/080_event-aligned-spaghetti-plot-one-line-per-host-bold-average.png) | Olympic hosts send 67% more first-timers than usual, but for every ten extra, at best about one more comes back | change over time | 3.83 |
| [081](rounds/round_081/) | [Diverging stacked bars (Likert-style, centred on zero)](charts/081_diverging-stacked-bars-likert-style-centred-on-zero.png) | The 19 nations tallest for their events win 53% of their medals in tall people's events; the 19 shortest, 26% | part-to-whole | 3.54 |
| [082](rounds/round_082/) | [Volcano plot (size of gap against strength of evidence)](charts/082_volcano-plot-size-of-gap-against-strength-of-evidence.png) | Medallists were clearly taller than their rivals in 60 of 186 Olympic events; allow for nationality, and it is 40 | uncertainty and statistics | 4.00 |
| [083](rounds/round_083/) | [Parliament chart (paired hemicycles, one seat per gold)](charts/083_parliament-chart-paired-hemicycles-one-seat-per-gold.png) | In 1988, three countries won most of the Olympic golds; in 2024 it took eight | part-to-whole | 4.54 |
| [084](rounds/round_084/) | [Lane diagram (pool and track seen from above)](charts/084_lane-diagram-pool-and-track-seen-from-above.png) | Medals were shared in 13 Olympic pool races since 1972, but in only 2 on the running track | unit and pictorial | 4.00 |
| [085](rounds/round_085/) | [Specification curve (one dot per way of asking, choices marked below)](charts/085_specification-curve-one-dot-per-way-of-asking-choices-marked.png) | Does hosting the Olympics bring lasting medal gains? It depends how you ask: 29 ways say yes, 19 say no | uncertainty and statistics | 4.12 |
| [086](rounds/round_086/) | [Filled contour map (topographic medal-odds surface)](charts/086_filled-contour-map-topographic-medal-odds-surface.png) | Older Olympians beat the odds only if they have been before; older first-timers win 15% fewer medals than their share | relationship | 3.71 |
| [087](rounds/round_087/) | [Horizon chart (folded two-year bands, one strip per sport)](charts/087_horizon-chart-folded-two-year-bands-one-strip-per-sport.png) | By 2016, athletes were older than around 1980 in 17 of 23 Olympic sports; even first-timers were 1.2 years older | change over time | 3.50 |
| [088](rounds/round_088/) | [Iceberg diagram (drawn berg sliced by area)](charts/088_iceberg-diagram-drawn-berg-sliced-by-area.png) | 60% of Olympians go to one Games and never win a medal | part-to-whole | 3.92 |
| [089](rounds/round_089/) | [Chain-link diagram (interlocking drawn links)](charts/089_chain-link-diagram-interlocking-drawn-links.png) | Three sailors link the Olympics of 1912 to 2016; modern pentathlon needs 12 athletes | unit and pictorial | 4.42 |
| [090](rounds/round_090/) | [Boat plan (crew seating diagram seen from above)](charts/090_boat-plan-crew-seating-diagram-seen-from-above.png) | The coxswain, the lightest person in an Olympic rowing eight, is the oldest aboard 31% of the time | unit and pictorial | 3.75 |
| [091](rounds/round_091/) | [Mileage-chart triangle (pyramid of area-filled diamonds)](charts/091_mileage-chart-triangle-pyramid-of-area-filled-diamonds.png) | Of 1,289 Olympic 400 m and 800 m runners in 1988-2016, only 17 raced both | table and matrix | 3.88 |
| [092](rounds/round_092/) | [Rarefaction curves (nations found as medals are drawn at random)](charts/092_rarefaction-curves-nations-found-as-medals-are-drawn-at-rand.png) | 305 extra medals explain only 6 of the 40 nations added to the Summer Olympic medal table since 1988 | uncertainty and statistics | 4.12 |
| [093](rounds/round_093/) | [Control chart (Shewhart limits, one panel per nation)](charts/093_control-chart-shewhart-limits-one-panel-per-nation.png) | In 28 years, 18 of 25 big Olympic nations never had a Games too good or bad to be luck | uncertainty and statistics | 3.88 |
| [094](rounds/round_094/) | [Tug-of-war pictogram (rope teams and a shifted knot)](charts/094_tug-of-war-pictogram-rope-teams-and-a-shifted-knot.png) | The US outscored Australia 7.1 to 1 in Olympic golds, but only 53–42 when they finished first and second | unit and pictorial | 3.54 |
| [095](rounds/round_095/) | [Voronoi treemap (paired circles of area-true polygon cells)](charts/095_voronoi-treemap-paired-circles-of-area-true-polygon-cells.png) | Finland has won more Olympic medals than all of Africa, 490 to 479 | hierarchy | 3.83 |
| [096](rounds/round_096/) | [Word cloud (paired surname clouds packed in circles)](charts/096_word-cloud-paired-surname-clouds-packed-in-circles.png) | Athletes named Kim shared in 28% of the two Koreas' Olympic medals; America's top surname, Johnson, reached 1.6% | unit and pictorial | 3.58 |
| [097](rounds/round_097/) | [Graveyard pictogram (rows of drawn headstones)](charts/097_graveyard-pictogram-rows-of-drawn-headstones.png) | Of the 277 events the Summer Olympics had dropped by 2016, 169 were held only once | unit and pictorial | 4.08 |
| [098](rounds/round_098/) | [Parallel coordinates plot (one line per nation across five measures)](charts/098_parallel-coordinates-plot-one-line-per-nation-across-five-me.png) | In 2004-2016 Ethiopia won a medal in 42% of the Olympic events it entered, more often than the US (38%) | relationship | 3.25 |
| [099](rounds/round_099/) | [Galton board (balls falling through pegs into bins, chance v real)](charts/099_galton-board-balls-falling-through-pegs-into-bins-chance-v-r.png) | If medals were luck, 1 of 545 five-time Olympians would have won one at every Games; 32 did | uncertainty and statistics | 4.33 |
| [100](rounds/round_100/) | [Loyalty stamp cards (dated stamps on drawn cards)](charts/100_loyalty-stamp-cards-dated-stamps-on-drawn-cards.png) | Monaco has been to 35 Olympics, and its only medal was for architecture | unit and pictorial | 3.79 |

## Rendering notes

- Charts are Altair 6.3.0, exported with `vl-convert-python` at twice the logical size. No browser is needed.
- Fonts are Segoe UI, then Arial, then DejaVu Sans. On a machine without Segoe UI the text will look slightly different.
- Colours come from `palette-day.png` through `src/slipstream.py`.

## Data and licence

Data: [olympicAthletes](https://github.com/moderndive/olympicAthletes) by Chester Ismay, CC BY 4.0, extending the rgriff23 Olympic history data with Olympedia. Basemap: Natural Earth. Details and caveats: [`data/DATA_CARD.md`](data/DATA_CARD.md).
