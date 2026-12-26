# Recreate this chart

Draw a bullet chart in Altair with the Slipstream theme: one horizontal bar per sport with a vertical target tick.

**Data.** Use `olympics.parquet`: Summer Games, years 1948 to 2016, without the sport Art Competitions and without rows whose city is Stockholm. Keep rows with a medal and keep one row per year, noc, event and medal.

**Hosts.** 1952 FIN, 1956 AUS, 1960 ITA, 1964 JPN, 1968 MEX, 1972 FRG, 1976 CAN, 1988 KOR, 1992 ESP, 1996 USA, 2000 AUS, 2004 GRE, 2008 CHN, 2012 GBR, 2016 BRA.

**Calculation.** For each host and sport with medals both at the home Games and four years earlier: T = all medals in that sport at the home Games; home = medals won by the host. Before-share = host's share of the sport's medals four years earlier; after-share = the same four years later, skipped for 1976 and 2016 and when the sport was not held. Normal = the mean of the available shares times T. Sum T, home and normal by sport over the hosts. Extra = home minus normal. Share of all medals = sport's T over the total T (10,586). Share of extra medals = sport's extra over the total extra (128.7).

**Rows.** The 12 sports with the most extra medals, in descending order (Boxing, Track and field, Canoeing, Swimming, Rowing, Gymnastics, Wrestling, Sailing, Archery, Equestrianism, Field hockey, Judo), then "19 other sports" summed. Athletics is shown as Track and field and Hockey as Field hockey.

**Plot.** Plot area 900 wide, 13 rows of 42 px each. X axis at the bottom: 0 to 30%, labels every 5%, title "Share of total", mist gridlines. No y axis.

- Bar: from 0 to the share of extra medals, 60% of the row height. If the bar passes its tick it is blue, otherwise slate. The part up to the smaller of the two shares has 0.3 opacity. The part of a blue bar past its tick is solid for Boxing and 0.65 opacity for the others.
- Tick: ink vertical rule, 3.5 px thick, 84% of the row height, at the sport's share of all medals.

**Text beside the plot.** 14 px throughout. Sport names in ink, right-aligned 16 px left of the plot. Three right-aligned columns at 130, 250 and 350 px right of the plot edge, in slate: normal to one decimal, an arrow, then home (for example "22.5 → 41"); share of all medals as a whole percent; share of extra medals as a whole percent. The Boxing row is bold and ink. Column headings are 13 px slate on two lines, starting 42 px above the plot: "Medals won: / normal → home", "Share of / all medals", "Share of / extra medals".

**Key above the Boxing bar.** Two-line labels at the same height: "Tick: share of / all medals" in ink, centred on the Boxing tick; "Bar: share of hosts' / extra medals" in bold blue, centred on the end of the Boxing bar.

**Notes.** A white panel hides the gridlines behind both notes, from just left of x = 19% to 10 px inside the right edge, covering the top five rows. Both notes start at x = 19%, left-aligned, body text 14 px slate with 20 px lines.

- 8 px from the top, bold blue 17 px: "More boxers, winning more often". Below it: "Hosts entered 142 boxers at home, up from / 102 four years earlier. 29% won a medal, / against 18% at the Games before / and 25% at the Games after." (Boxers are distinct id, year and event rows in Boxing for each host at the home Games, four years earlier and four years later, pooled over hosts: 41 of 142, 18 of 102 and 24 of 97 won a medal. The Games after has no rows for Canada 1976 or Brazil 2016.)
- Beside the Swimming row, 3.3 rows from the top, bold ink 15 px: "The two biggest sports lag". Below it: "Track and field and swimming award / 29% of medals but supply 23% of the extra."

**Title block and footer** (with `slipstream.finish`).

- Title: "Boxing awards 6% of Olympic medals but supplies 14% of the extra ones hosts win at home"
- Subtitle line 1: "Extra medals won by 15 Summer hosts at their home Games, 1952-2016, by sport. Blue sports supply more than their share of all medals."
- Subtitle line 2: "Extra means above normal: the share of each sport's medals the same nation won at the Games before and after."
- Note line 1: "A team medal counts once. Normal uses only the Games before for Canada 1976, which boycotted in 1980, and Brazil 2016, and for sports not held at the Games after."
- Note line 2: "1980 and 1984 are left out as host Games because of the boycotts, but 1984 still serves as the Games before for South Korea 1988."
- Note line 3: "Also left out: sports not held at the Games before, Art Competitions and the 1956 equestrian events in Stockholm."
- Note line 4: "Fifteen hosts is a small sample: the 95% interval for boxing's 18.5 extra medals is 6 to 31. Its 6% share of all medals would give about 8, which is inside that range,"
- Note line 5: "so the gap between 6% and 14% is borderline. Boxing's lead over track and field could also be chance."
- The figure of about 8 is boxing's share of all medals (6.4%) times the total extra (128.7), or 8.2. The interval is the 2.5th to 97.5th percentile of boxing's summed extra over 10,000 resamples of the 15 hosts with replacement (numpy default_rng, seed 26).
- The standard source line follows.
