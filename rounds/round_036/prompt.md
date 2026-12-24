Build a treemap of the medals that nations won before they first sent a woman to the Olympics. Use the `olympics` and `medal_table` tables, `reference/noc.csv` for names, and the Slipstream theme.

**Athlete data.** From `olympics`, drop the sports Art Competitions, Alpinism and Aeronautics and rows with no noc. Map codes to one nation: URS, EUN, ROC and AIN to RUS; UAR to EGY; ANZ to AUS; LBN to LIB. Put the Games in time order, with Winter before Summer when both fall in one year. For each nation find the first Games with any female athlete, Summer or Winter, 1906 included, and its year. Also find the first year the nation competed at all.

**Medal data.** From `medal_table`, keep years from 1900 except 1906, and drop the codes MIX and WIF. For Summer rows subtract the Art Competitions medals of the same original code and year, counted as distinct combinations of year, noc, event, medal and team among Art Competitions medal rows in `olympics`. Drop rows with nothing left, apply the same code mapping, and sum by nation and Games. This leaves 151 medal-winning nations.

**Selection.** For each nation sum the medals from Games strictly before the Games of its first woman. Keep nations with at least one: 52 nations, 347 medals. Of these, 29 have a first woman after 1945, and 19 of the 29 first competed after 1945. For Egypt and Pakistan count distinct male athletes and distinct Games over the same span, 1906 included: Egypt 428 and 14 (its last all-male Games is Winter 1984), Pakistan 267 and 11. Names come from `noc.csv`, except "Russia/USSR", "Trinidad & Tobago" and "UAE".

**Layout.** Four vertical strips, left to right, by year of first woman: 1906-1912 (9 nations, 96 medals), 1920-1936 (14, 136), 1952-1976 (16, 69), 1980-2012 (13, 46). Every strip is 860 px tall. Strip widths share 1,290 px in proportion to medals, with 14 px gaps added between strips. Inside each strip draw a squarified treemap, tile area proportional to medals, sorted by medals descending, then by length of name, then by name. To suit the labels, squarify after dividing x by a stretch factor, then multiply back. Try factors from 0.60 to 3.55 in steps of 0.05 and keep the first that maximises the smallest value, over tiles, of the lesser of width / (7.2 x name length + 10) and height / 38. In the squarify step, rows are laid along the shorter side, starting from the left when the stretched area is at least as wide as tall and from the top otherwise.

**Colour.** Rect marks with a 2 px white stroke. First two strips `slate` at 22% opacity, third strip `blue` at 30%, fourth strip `blue` at full strength. Tile text is `ink`, but `white` in the fourth strip.

**Tile labels.** Top left of each tile, left aligned. Nations with five or more medals: name in bold 16 px (13 px if it would not fit, as for Trinidad & Tobago) and below it, 13 px, "17 medals, 1984", meaning medals then year of first woman. Smaller nations: name in bold 12 px and below it, 12 px, "2 medals, 2012" when the tile is wider than 98 px, otherwise just "2, 1988".

**Strip headings.** Above each strip, left aligned with it, four lines: "First woman sent in" (13 px, `slate`), the years, such as "1980-2012" (bold 20 px, `ink` for the first two strips and `blue` for the last two), "13 nations" (14 px, `ink`), "46 medals" (14 px, `slate`).

**Annotation.** Below the tiles, right aligned with the right edge: "Egypt sent 428 men to 14 Games, counting 1906, before its first woman competed, in 1984" in bold 15 px `ink`; under it "Pakistan sent 267 men to 11 Games before its first, in 1996. Qatar and Saudi Arabia were last, in 2012." in 14 px `slate`.

**Canvas.** Plot 1,332 px wide and 1,026 px tall: 88 px for headings, 860 for tiles, 78 for the annotation. No axes, grid or legend.

**Title.** "52 nations won Olympic medals before ever sending a woman; 29 sent their first after 1945"

**Subtitle, two lines.** "Tile area shows the medals a nation won, Summer and Winter, before the first Games with a woman on its team. Tiles give medals, then the year of that first Games." / "Strips group nations by that year. Of the 29 after 1945, 19 had not competed at any Games before then. Medals count from 1900, the first Games open to women, one per event."

**Footnotes, three lines, then the standard source line.** "The 52 are 34% of the 151 nations with a medal since 1900. Art Competitions, alpinism and aeronautics are left out, as are medals of mixed-nation teams and the 1906 Games." / "Joined as one nation: Russia, the Soviet Union and their later teams; Egypt and the United Arab Republic (with Syria, 1960); Australia and Australasia." / "The West Indies Federation, which sent only men to its one Games (1960) and won two medals, is not counted. Some early teams were one or two athletes."
