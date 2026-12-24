Build a chain-link diagram in Altair with the Slipstream theme: literal chains of interlocking oval links, one chain per sport, where each link is one athlete's Olympic career.

## Data

Use `data/olympics.parquet`. Keep Summer rows up to 2016, without the 1906 Games and without Art Competitions. Take the sports present in both 1912 and 2016. For each athlete (`id`) in each sport, list the distinct years they competed in that sport.

For each sport find the shortest chain of athletes such that the first competed in 1912, the last competed in 2016, and each neighbouring pair competed in that sport at the same Games. Treat it as a breadth-first search over Games: starting from 1912, one step moves from a reached Games to any other Games attended by an athlete who competed at the reached one. Only athletes with at least two Games matter. An athlete may follow another only if both their first and their last Games are later than the previous athlete's. Among equally short routes to a Games keep the one with the largest total number of Games attended by its athletes, then the one with the lowest ids in order. The forward-only rule does not lengthen any chain. Tennis has no possible chain and is left out, which leaves 14 sports.

Also compute, per sport, the number of athletes whose last Games is 20 or more years after their first, divided by all distinct athletes in that sport in these rows, times 1,000 (one decimal).

Sort sports by number of links ascending, then by that rate descending. Expected result, top to bottom, with the first and last Games of each link in chain order:

- Sailing: 3 athletes, rate 14.1; careers 1908-1948, 1948-1988, 1988-2016.
- Equestrian: 4 athletes, rate 40.1; careers 1912-1928, 1924-1960, 1960-1992, 1988-2016.
- Shooting: 4 athletes, rate 22.9; careers 1900-1924, 1924-1960, 1960-1980, 1980-2016.
- Fencing: 5 athletes, rate 11.5; careers 1908-1948, 1948-1968, 1964-1988, 1980-2000, 1996-2016.
- Rowing: 6 athletes, rate 2.3; careers 1912-1920, 1920-1936, 1936-1956, 1956-1968, 1968-1992, 1984-2016.
- Track and field: 6 athletes, rate 0.9; careers 1908-1924, 1920-1936, 1936-1956, 1956-1976, 1976-1996, 1992-2016.
- Water polo: 7 athletes, rate 2.3; careers 1908-1928, 1928-1948, 1948-1964, 1960-1972, 1968-1984, 1980-2000, 2000-2016.
- Gymnastics: 8 athletes, rate 1.3; careers 1912-1928, 1928-1952, 1948-1964, 1964-1972, 1972-1980, 1976-1984, 1984-1992, 1992-2016.
- Swimming: 8 athletes, rate 0.7; careers 1912-1928, 1924-1936, 1936-1952, 1952-1960, 1960-1972, 1972-1984, 1984-2008, 1996-2016.
- Wrestling: 8 athletes, rate 0.4; careers 1908-1928, 1924-1936, 1932-1952, 1952-1968, 1964-1980, 1980-1996, 1988-2004, 2004-2016.
- Cycling: 9 athletes, rate 1.4; careers 1912-1924, 1924-1928, 1928-1936, 1936-1948, 1948-1964, 1964-1976, 1972-1984, 1984-2008, 1996-2016.
- Diving: 9 athletes, rate 1.4; careers 1912-1928, 1928-1936, 1936-1948, 1948-1960, 1960-1968, 1964-1980, 1972-1992, 1992-2008, 2000-2016.
- Football: 10 athletes, rate 0.2; careers 1912-1924, 1920-1928, 1928-1936, 1936-1948, 1948-1956, 1956-1968, 1964-1976, 1976-1988, 1988-1996, 1996-2016.
- Modern pentathlon: 12 athletes, rate 0.0; careers 1912-1920, 1920-1924, 1924-1932, 1928-1936, 1936-1948, 1948-1956, 1952-1964, 1960-1976, 1976-1984, 1984-1996, 1996-2008, 2008-2016.

## Canvas and scales

One layered chart, 1,132 px wide (9.4 px per year) and 822 px tall; labels sit outside it to the left and right. Horizontal position is the year, domain 1898 to 2018.5, axis hidden. Vertical position is in pixels from the top, axis hidden. The sailing chain is centred at y = 92; the other 13 chains are centred at 252 and then every 45 px.

## Links

Each link is an unfilled oval with straight top and bottom and semicircular ends, drawn as a closed line. It runs from the athlete's first Games to their last, extended at each end by 1.4 years (2.4 years for sailing) so that neighbours can hook. Links alternate in size along the chain: first, third, fifth and so on are tall, the others are low. Half-heights are 36 px and 21 px for sailing, 15 px and 8.5 px for all other sports. Line width is 9 px for sailing and 4 px for the others. Colour is `blue` for sailing, `ink` for modern pentathlon and `slate` for the rest.

Weave the links so they look hooked. Draw the tall links, then the low links over them with a white casing under each low link (casing width 15 px for sailing, 7 px for others). Then, wherever a low link passes through the rounded end of a tall one, redraw the piece of the tall link's end around the upper crossing on top, again with a white casing beneath it. The result: the tall link passes over at the upper crossing and under at the lower crossing.

On the sailing chain put an `ink` dot (size 46) on the centre line at every Games each sailor competed in: Konow 1908, 1912, 1920, 1928, 1936, 1948; Elvstrøm 1948, 1952, 1956, 1960, 1968, 1972, 1984, 1988; Lange 1988, 1996, 2000, 2004, 2008, 2016.

## Year guide

Behind the 13 lower chains, thin vertical `mist` rules at 1912, 1936, 1948, 1964, 1988 and 2016, from y = 212 to 6 px above the bottom. The year is printed above each rule at y = 200, 12 px `slate`, centred. There are no other axes.

## Text

Above each sailing link, centred on the middle of the career: name at y = 18 in bold 15 px `ink`, and years and ages at y = 38 in 13 px `slate`:

- "Magnus Konow, Norway" / "1908 to 1948, aged 20 to 60"
- "Paul Elvstrøm, Denmark" / "1948 to 1988, aged 20 to 60"
- "Santiago Lange, Argentina" / "1988 to 2016, aged 26 to 54"

Below the two joints, centred on 1948 and 1988: "London 1948" and "Seoul 1988" at y = 146 in bold 13 px `blue`, each with "both sailed here" at y = 163 in 12 px `slate`.

Sport names are left-aligned 15.5 years left of the plot, on each chain's centre line: "Sailing" bold 20 px `blue`, "Modern pentathlon" bold 14 px `ink`, the others 14 px `ink`. Spell Athletics as "Track and field" and Equestrianism as "Equestrian".

To the right, two centred columns. The first, 5 years right of the plot, is headed "Athletes needed" (two lines, bold 12 px `ink`) and gives the number of links: bold 18 px `ink`, except sailing's "3", bold 40 px `blue`. The second, 17 years right of the plot, is headed "Careers of 20+ years, per 1,000 athletes" (three lines, 12 px `slate`) and gives the rate with one decimal in 14 px `slate`. The headers start at y = 2.

Title, two lines: "Three sailors link the Olympics of 1912 to 2016;" / "modern pentathlon needs 12 athletes"

Subtitle, three lines:

- "Each link is one athlete's Olympic career, from first Games to last. Two links hook together where both athletes competed at the same Games."
- "Each chain uses the fewest athletes who can join 1912 to 2016 in that sport. Dots mark the Games each sailor competed in."
- "Chains are short where long careers are common: the four shortest are in the four sports where careers of 20 years or more are most common."

Note above the standard footer, three lines:

- "Sports on the programme in both 1912 and 2016. Tennis is left out: it was dropped from 1928 to 1984, too long for any career to bridge."
- "Links are drawn slightly past the first and last Games so they can hook. Where several shortest chains exist, the one with the most Games attended is shown."
- "Careers of 20+ years: first to last Games in that sport, all Summer athletes 1896-2016. The 1906 Games are excluded."

Use `slipstream.finish` for the title block and footer and `slipstream.save` to write the files.
