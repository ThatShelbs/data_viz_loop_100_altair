Build one Altair chart, an iceberg diagram, from `data/olympics.parquet`, using the theme, `finish` and `save` helpers and colour tokens in `src/slipstream.py`.

**Data.** Drop rows where sport is "Art Competitions", where year is 1906, and where year is after 2016. Keep both seasons. Make one row per athlete `id`: debut = earliest year; games = number of distinct `games`; events = number of distinct `event` names; medal = whether any row has a medal; gold = whether any row has a Gold; country = the `noc` of the athlete's earliest row (sort by id, then year, stable). Keep athletes whose debut is 1948 to 2000 inclusive: 80,921.

Put each athlete in one slab, in this order from top to bottom:
1. won gold (5,945, 7.3%)
2. won silver or bronze, never gold (9,971, 12.3%)
3. no medal, two or more Games (16,134, 19.9%)
4. no medal, one Games, two or more events (10,626, 13.1%)
5. no medal, one Games, one event (38,245, 47.3%)

Slabs 4 and 5 together are "one Games, no medal": 48,871, 60.4%. Also compute that combined share for: countries with 100 or fewer athletes in this cohort (76.9%), countries with more than 2,000 (54.6%), the Soviet Union, code URS (34.0%), debuts to 1964 (63.5%), debuts 1965-1984 (62.6%), debuts from 1985 (56.4%).

**Canvas.** One layered view, 1,240 wide by 850 tall, in pixel coordinates with y running down from 0 at the top. Both axes hidden.

**Iceberg.** The outline is a polygon with straight sides. Its corner points, as height: left edge, right edge, are 0: 452, 470; 34: 424, 492; 62: 372, 508; 96: 352, 566; 128: 306, 584; 170: 288, 634; 205: 240, 650; 262: 214, 716; 300: 140, 772; 372: 104, 800; 440: 122, 812; 510: 96, 776; 585: 158, 762; 650: 196, 690; 715: 282, 668; 770: 332, 596; 820: 428, 520. Cut it with horizontal lines so that the area of each slab, as a share of the whole outline, equals its share of athletes (integrate the width downwards and find the heights where the running area reaches the cumulative shares). Draw each slab as a filled closed line mark without an outline. Fills from the top: ink, slate, sky, blue, blue. Draw a white rule, 2.5 thick, across the berg at each of the four cuts.

**Sea.** The waterline is the cut between slabs 2 and 3 (at about 268). Behind the berg, a cloud rectangle fills the full width from the waterline to the bottom, with a sky rule 2 thick along its top edge.

**Text inside the berg**, centred at x = 455, in the vertical middle of each slab, the number bold above its description:
- slab 2: "12%" (24 px) and "won silver or bronze, never gold" (14 px), white
- slab 3: "20%" (26 px) and "came back at least once, no medal" (15 px), ink
- slab 4: "13%" (26 px) and "one Games, several events, no medal" (15 px), white
- slab 5: "47%" (64 px, 50 above the middle) and "one Games, one event, no medal" (19 px bold, 4 below the middle), white

**Text outside.** For slab 1, a thin slate leader at height 52 from x = 500 to 560, then "7% won gold", bold 16 px ink, starting at x = 568. At the far left (x = 8), bold 13 px slate: "Won a medal" 16 above the waterline and "Never did" 18 below it. At x = 880, left-aligned: "20%" (34 px bold ink) 60 above the waterline and "ever won an Olympic medal" (15 px slate) 28 above it.

A blue bracket, 2 thick, stands at x = 850, with 10 px ticks pointing left, from the top of slab 4 to the bottom of the berg. To its right at x = 880, measured down from the top of slab 4: "60%" (58 px bold blue) at 32, "went to one Games" at 76 and "and won no medal" at 100 (18 px bold ink), "48,871 of 80,921 athletes" (14 px slate) at 124.

Below that, from 172 down with rows 25 apart (8 extra before the second heading), a small table in 14 px. Headings bold ink, row labels slate, values bold ink right-aligned at x = 1,210. "That share by country": "Countries with 100 athletes or fewer" 77%, "Countries with more than 2,000" 55%, "Soviet Union" 34%. "That share by first Games": "1948-1964" 64%, "1968-1984" 63%, "1988-2000" 56%.

**Title:** "Six in ten Olympians go to one Games and never win a medal"

**Subtitle, two lines:** "Best result of a whole Olympic career, for all 80,921 athletes who first competed at the Summer or Winter Games of 1948-2000." and "The area of each slab is its share of athletes."

**Note, two lines above the standard footer:** "Careers are followed to 2016. A team medal counts for every member. Art Competitions are left out, and so are athletes who first competed before 1948." and "Countries are grouped by how many of these athletes they sent; an athlete counts for the first country represented. Shares are rounded, so they may not add up exactly."
