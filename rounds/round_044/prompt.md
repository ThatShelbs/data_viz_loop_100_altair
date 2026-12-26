# Recreation prompt

Build a bump chart in Altair with `src/slipstream.py` (call `enable`, then `finish`, then `save`). It ranks nations in the Summer Olympic medal table from 1952 to 2016, with the United States split into two teams, US women and US men.

## Data

1. US teams, from the `olympics` table. Keep Summer rows, years 1952 to 2016, with a medal. For each year, event, NOC and medal colour count distinct athlete ids. Within each year and event take the lower median of those counts (sort them; with an even number of counts take the smaller of the two middle ones, never their average). If it is above 1 it is a team event and each such row counts as 1 medal; otherwise the row counts as its number of athletes, so two Americans tied for gold count as two golds (Swimming Women's 100 metres Freestyle 1984, Men's 50 metres Freestyle 2000). An event whose name contains "Women's" belongs to US women, one containing "Men's" to US men, anything else is mixed and is given to neither. Sum gold, silver and bronze by year for NOC USA.
2. Other nations, from `medal_table`: Summer, 1952 to 2016, all NOCs but USA, summing gold, silver and bronze by year and NOC (this joins the two 1956 editions).
3. Stack both, and within each year sort by gold, silver, bronze (all descending), then team code ascending. Rank = position, 1 upwards. Keep ranks 1 to 14. There is no US team in 1980.
4. Share of golds: with the counting from step 1 for all nations, US golds in women's events divided by all golds in women's events, per year; the same for men. Do not round it here: each printed percentage is rounded once, from the raw value (US men 1988 is 24 of 155, so 15%).

## Layout

Three stacked panels, each 1,200 px wide, 6 px apart, sharing an x scale that gives the 17 Games equal steps (positions 0 to 16, domain -0.5 to 16.5). No axes are drawn; labels are text marks. No gridlines.

**Top strip, 38 px high.** Two-line centred labels. Over 1980: "US-led" / "boycott". Over 1984: "Soviet-led" / "boycott". Both slate, 12 px. Over 2012: "US women pass US" / "men for the first time", pine, bold, 13 px.

**Main panel, 658 px high.** y is rank, 1 at the top, domain 0.4 to 14.6 reversed. Drawing order from back to front:

- Straight slate lines, 2 px, 28% opacity, joining a nation's positions at consecutive Games when it is in the top 14 at both.
- Dotted lines (3 px, dash 3 on 5 off) joining 1976 to 1984 for each US team, in the team's colour.
- Solid 8 px straight lines for US men (blue) and US women (pine), women in front, broken between 1976 and 1984.
- For every other nation a mist circle, area 900, with its three-letter code in slate, 11 px, centred.
- For the US teams a larger circle, area 1,250, in the team's colour, with its rank as an ordinal ("2nd") in white, bold, 13 px.

At the far left, right-aligned slate 12 px labels "1st" to "14th". At the right of 2016, left-aligned labels in the form "name, N golds" for each of the 14 teams, using the display name from `reference/noc.csv`: slate 13 px, but "US women, 27 golds" in pine bold 16 px and "US men, 18 golds" in blue bold 16 px.

**Bottom strip, 140 px high.** Under each column the year (ink, bold, 13 px) and beneath it the host city in English (slate, 11 px): Helsinki, Melbourne, Rome, Tokyo, Mexico City, Munich, Montreal, Moscow, Los Angeles, Seoul, Barcelona, Atlanta, Sydney, Athens, Beijing, London, Rio. Then, left-aligned at the left edge, ink bold 14 px: "Why, 1976 to 2016: US women's share of women's golds rose from 6% to 20% as those golds grew from 49 to 137; US men's share fell from 21% to 11%". Below it two rows of whole-number percentages aligned to the columns, bold 14 px, with an en dash for 1980: US women's share in pine, ending with the label "of women's golds"; US men's share in blue, ending with "of men's golds".

## Text

Title, two lines: "As a country of their own, US women would have finished 2nd at Rio 2016," / "ahead of China and the US men, up from a low of 13th in 1976"

Subtitle, two lines: "Rank in the Summer Olympic medal table, 1952-2016, if American women and American men had been two separate teams." / "Ranked by golds, then silvers, then bronzes. Top 14 shown; grey circles carry each nation's Olympic code."

Notes, four lines above the standard source line:

- "Every other nation keeps all its medals, women's, men's and mixed. The 92 US medals from mixed or open events are given to neither American team."
- "Medals are counted once per event. The US split comes from athlete records and matches the official table except in 2008 (two bronzes short)"
- "and 2012 (two golds and two bronzes short, two silvers over). With one of those two golds the US women's 3rd place in 2012 would be 2nd. Finland and New Zealand tied for 13th in 1964."
- "Codes are not merged: URS Soviet Union, EUN 1992 Unified Team, RUS Russia; GDR East Germany, FRG West Germany. Stops at 2016: later athlete records lack many team medals."
