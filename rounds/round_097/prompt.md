Draw a graveyard pictogram in Altair with the Slipstream theme: one drawn headstone per event that the Summer Olympics had dropped by 2016.

**Data.** Use the olympics table. Keep season Summer, year 2016 or earlier, sport other than Art Competitions, and year other than 1906. Build an event key: replace " Mixed " with " Men's " in the event name, but if both original names occur at the same Games for any year, keep the original names for that key. For each key take the first year, last year and number of distinct years (n). There are 583 keys. An event is dropped if its last year is before 2016: 277 keys. Split them into held once (n = 1, 169 events) and held more than once (n > 1, 108 events). Sort each group by last year, then key.

**Side figures.** Work out, within each of two eras, the chance that an event was never held again by 2016 after a staging. The era is that of the staging itself: 1896-1920 or 1924-2012. Stagings at Rio 2016 are left out, since nothing could follow them.
- First stagings, 1896-1920: keys whose first year is 1920 or earlier = 315; 161 of them have n = 1; 161 / 315 = 51%.
- Later stagings, 1896-1920: over all keys, the number of distinct years up to 1920, summed, minus those 315 first stagings = 277; keys with n > 1 whose last year is 1920 or earlier = 27; 27 / 277 = 9.7%.
- First stagings, 1924-2012: keys whose first year is 1924 to 2012 = 263; 8 of them have n = 1 and are dropped; 8 / 263 = 3.0%.
- Later stagings, 1924-2012: the sum over all keys of (n minus 1), minus the number of keys with n > 1 whose last year is 2016, minus the 277 above = 3,926; keys with n > 1 whose last year is 1924 to 2012 = 81; 81 / 3,926 = 2.1%.

For the footnote: 11 of the 169 keys also occur in 1906, and "Rowing Coxless Fours, Women" first appears after 2016 in 2020.

**Canvas.** One layered view, 1,450 wide by 850 tall, in pixel coordinates with y running down and no axes. White background.

**Small stones.** Custom point shape: a rectangle with a semicircular top, 32 px wide and 40 px tall, no stroke. Fill each plot left to right, then down, with 38 px between stone centres and 51 px between rows; the first row's centre is at y = 96 and the first stone's centre is 19 px in from the plot's left edge.
- Left plot: left edge x = 0, 17 stones per row, held-once events, solid ink, year in white.
- Right plot: left edge x = 694, 11 stones per row, held-more-than-once events, slate at 28% opacity, year in ink.
- The year on each stone is the event's last year, 11.5 px, semibold, centred, 2 px below the stone's centre.
- Under each row, a mint strip 4 px high runs from the plot's left edge to the end of that row's last stone cell, touching the base of the stones.

**Large stones.** Seven ink stones in one row, centres evenly spaced across the full width (1,450 / 7 apart), centre y = 750, 156 px tall and about 184 px wide, no stroke. The lower 105 px has straight vertical sides; the top 51 px is the upper half of an ellipse as wide as the stone (horizontal radius 92 px, vertical radius 51 px), meeting the sides without a step. So each stone spans y = 672 to 828 and its curve ends at about y = 723. A mint strip 5 px high runs the full width under them, from y = 828. On each: the year in bold white 26 px (top at y = 700), then two lines of white 15 px text (tops at y = 744 and 765), all centred:
1. 1896 / 12-hour / cycling race
2. 1896 / 100 m freestyle / for sailors
3. 1900 / 200 m swimming / obstacle course
4. 1900 / Long jump / on horseback
5. 1904 / Plunge / for distance
6. 1912 / Javelin throw, / both hands
7. 1912 / Duelling pistol, / 30 metres

**Text in the view** (left-aligned; y is the top of the text; slate 13 px unless stated).
- x = 0: "Held once: 169 events" (y 0, bold ink 22 px); "Year carved on the stone: the only Games that staged it" (y 34).
- x = 694: "Held more than once: 108 events" (y 0, bold ink 22 px); "Year carved on the stone: the last Games that staged it" (y 34).
- x = 1,158: "In 1896-1920, the first Games" (y 0, bold ink 16 px) and "was the test" (y 21, bold ink 16 px); "Chance that an event never came back" (y 50); "51%" (y 78, bold blue 48 px); "after its first Games (161 of 315)" (y 136); "9.7%" (y 172, bold ink 48 px); "after each later Games (27 of 277)" (y 230); "In 1924-2012, few failed it" (y 300, bold ink 16 px); "The same chance, almost level:" (y 330); "3.0% after a first Games (8 of 263)" (y 358); "2.1% after each later one (81 of 3,926)" (y 380).
- x = 0: "Seven of the events held once" (y 628, bold ink 16 px).

**Title** (two lines): "Of the 277 events the Summer Olympics had dropped by 2016," / "169 were held only once".

**Subtitle:** "Each headstone is one event held at some Summer Games from 1896 on, but no longer on the programme at Rio 2016."

**Note** (four lines, above the standard source line that the finish helper adds):
1. "Events as named in the data: a new distance or weight class counts as a new event, so some stones mark a change of format, not the end of a contest."
2. "Open (mixed) and men's versions of an event count as one unless both were held at the same Games. Art Competitions are left out."
3. "The 1906 Games are not counted; 11 of the 169 were also held there."
4. "Stops at 2016 because events are named differently in the data after that. Some have returned since: women's coxless fours, held only in 1992 by then, came back in 2020."

Use the finish helper for the title block and footer, and the save helper for the files.
