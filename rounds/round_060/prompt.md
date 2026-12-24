# Recreation prompt

Build a funnel chart with an aligned table to its right, using the Slipstream theme (`slipstream.enable`, `finish`, `save`).

**Data.** Read `data/olympics.parquet` and drop exact duplicate rows. Keep rows with a medal, year up to 2016, year not 1906, sport not Art Competitions; both seasons. For each athlete `id`, count gold, silver and bronze medals. n is their sum.

**Four nested stages** (athletes): n at least 1 (27,821); n at least 2 (6,903); n at least 3 (2,333); at least one medal of every colour (672). Pass-through rates: 25%, 34%, 29%. One in 41 is 27,821 / 672 rounded. Equal-odds yardstick: over athletes with n at least 3, the mean of 1 - 3(2/3)^n + 3(1/3)^n, which is 37%.

**Canvas.** One layered plot 1,360 wide by 610 tall in pixel coordinates, y running down from 0, no axes, no gridlines, no legend.

**Funnel.** Centre line at x = 495. Each stage is a rectangle 74 high, centred on that line, width = 620 x athletes / 27,821. Tops at y = 10, 176, 342 and 508, leaving 92 between bars. The first three bars are `blue`, the last is `ink`. Each gap holds a trapezoid joining the bar above to the bar below, `blue` at 16% opacity.

**Stage labels**, left-aligned at x = 0, two lines centred on each bar: a bold 15 px `ink` name ("Won a medal", "Won two or more", "Won three or more", "Won all three colours") 14 px above the bar's middle, and 12 px below it the bold count with thousands separator, 26 px `blue` for the first three and 32 px `ink` for the last.

**Rate labels**, bold 15 px `ink`, at the middle height of each trapezoid: "25% won another medal" centred inside the first; "34% of those won a third" and "29% of those have gold, silver and bronze" left-aligned 22 px outside the right edge of the second and third.

**Right column**, left edge x = 880, right edge x = 1,360.
- y = 22, bold 17 px `ink`: "Most serial winners never complete the set". Below, from y = 50, 22 px apart, 14 px `slate`: "29% of athletes with three or more medals have all three" / "colours. If every medal were equally likely to be gold," / "silver or bronze, 37% would. Winners tend to repeat a colour."
- y = 200, bold 17 px `ink`: "Great careers, one colour missing". At y = 238, 13 px `slate` column heads "Gold", "Silver", "Bronze", right-aligned at x = 1,235, 1,295 and 1,360.
- Six rows from y = 276, 40 px apart, each with a `mist` rule 20 px above it. Names 15 px `ink`, medal counts right-aligned 15 px `slate`, and every 0 in bold 20 px `ink`. Rows in order (gold, silver, bronze): "Paavo Nurmi, Finland" 9, 3, 0; "Carl Lewis, United States" 9, 1, 0; "Birgit Fischer, Germany" 8, 4, 0; "Věra Čáslavská, Czechoslovakia" 7, 4, 0; "Franziska van Almsick, Germany" 0, 4, 6; "Merlene Ottey, Jamaica" 0, 3, 6. Their ids are 87390, 69210, 35550, 18826, 124146 and 90007.

**Title** (two lines): "Only 1 in 41 Olympic medallists has won gold, silver and bronze." / "Carl Lewis and Paavo Nurmi never did"

**Subtitle** (two lines): "Athletes who won a medal at the Summer or Winter Games, 1896-2016, and how many got further." / "The width of each bar shows the number of athletes."

**Note** (three lines, above the standard source line): "Medals from all events and all of an athlete's Games count, team medals included. The 1906 Games and Art Competitions are left out." / "Stops at 2016 because many athletes have a new identity number in later data, which would split their medals. Later medals may have completed some sets." / "Birgit Fischer's medals include those won for East Germany."
