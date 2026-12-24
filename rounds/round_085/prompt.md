Recreate a specification curve: 48 ways of asking whether Olympic hosts win a bigger share of medals after their home Games than before, sorted by result, over an aligned matrix of dots showing the choices behind each way. Use Altair with the Slipstream theme and only colour tokens from `src/slipstream.py`.

**Data.** Use `medal_table`, `editions` and, for art contests only, `olympics`. Drop 1906 from the medal table. From `olympics`, take medal rows with sport "Art Competitions", de-duplicate on year, season, noc, event and medal, count all medals and golds per year, season and noc, and subtract them from `total` and `gold` in the medal table. For each season separately, list the years in the medal table in order. Hosts are the `editions` rows from 1948 on whose year is in that list; drop hosts URS, RUS, YUG and SWE.

For each host and each position k from -2 to +2 in the season's list of Games (0 = its home Games), the share is 100 times the host's medals divided by all medals at that Games, once for `total` and once for `gold`; a host with no row has 0. Leave a share missing if the Games do not exist yet, if it is a Summer Games of 1980 or 1984, or if the host is FRG and the year is 1964.

**The 48 ways.** Cross five choices, in this order: season (Summer, Winter, Both), medal (total, gold), gap g (1, 2), average (mean, median), hosts since (1948, 1988). For each combination keep the matching hosts that have shares at 0, +g and -g. "After" is the mean or median over hosts of share(+g) minus share(-g). "Home" is the same average of share(0) minus share(-g). Round to six decimals. Sort by "after" ascending with a stable sort; x is the position 1 to 48. "Yes" means after is above 0. Expect 29 yes and 19 not, one of them exactly 0; home is positive in all 48.

**Layout.** Two panels stacked with a 6 px gap, both 1,240 px wide, no axes, sharing a linear x scale from -10.5 to 55.5. Upper panel 390 px tall, y from -3.3 to 6.9. Lower panel 360 px tall.

**Upper panel.**
- Horizontal rules from x 0 to 49 at -2, 2, 4 and 6 in `mist`; at 0 in `ink`, 1.5 px. Labels right-aligned at x -0.4 in `slate`: "−2", "No change", "+2", "+4", "+6".
- Home: `sky` points, size 60, opacity 0.75.
- After: a 3 px stem from 0 at opacity 0.35 and a solid point of size 120, `blue` if yes, otherwise `ink`.
- A dashed `slate` vertical rule (4 on, 4 off) at x 19.5, from y -3.3 to 6, continued through the full height of the lower panel.
- Text, left-aligned unless stated: at (-10.3, 5.5) in `slate`, three lines, "Change in the host's / share of medals, / percentage points"; at (1, 6.5) bold 14 px `slate`, "At the home Games themselves (pale dots): a gain all 48 ways"; at (1, 1.15) bold 18 px `ink`, "19 ways: no lasting gain"; right-aligned at (48.5, -1.0) bold 18 px `blue`, "29 ways: yes, a bigger share afterwards".

**Lower panel.** One row per option, 1 unit apart, with an extra 0.55 after each group; the first row is at y 0 and y runs downward from -1.5 to 0.4 above the final running total (13.35). Group headings bold 13 px `ink` at x -10.3 on the group's first row; option names 13 px `slate`, right-aligned at x -0.4:
- "Which Games": "Summer", "Winter", "Both together"
- "Which medals": "All medals", "Gold only"
- "Time gap": "One Games each side", "Two Games each side"
- "Typical host": "Mean", "Median"
- "Hosts since": "1948", "1988"

In every row draw a dot at each x: size 36 in `mist` if that way did not use the option; size 80 if it did, `blue` for yes ways and `ink` for the others. At x 50 print the number of yes ways, 13 px `slate`: 13 of 16, 6 of 16, 10 of 16, 17 of 24, 12 of 24, 15 of 24, 14 of 24, 13 of 24, 16 of 24. The last two rows, "8 of 24" and "21 of 24", are bold 16 px `blue`, and a `cloud` band spans the full width behind those two rows. Above the rows, at y -1, bold 13 px `ink`: "The choices behind each dot above" at x 1 and "Ways saying yes" at x 50.

**Title block and footer**, through `slipstream.finish`.
- Title, two lines: "Does hosting the Olympics bring lasting medal gains?" / "It depends how you ask: 29 ways say yes, 19 say no"
- Subtitle, two lines: "Each column is one of 48 ways to compare a host's share of medals before and after its home Games, sorted from biggest loss to biggest gain." / "The starting year sways the answer most: counting hosts since 1988, 21 of 24 ways say yes; counting hosts since 1948, only 8 of 24."
- Note, three lines: "Hosts of 1948-2024 whose later Games have been held: 6 to 33 per dot. The 48 ways reuse the same hosts, so they are not separate tests. An exact zero counts as no." / "Left out: the boycotted Summer Games of 1980 and 1984 (also as a before or after); the Soviet Union, Russia and Yugoslavia; Stockholm's 1956 riding events; Germany's joint 1964 team." / "Medals are counted once per event; art contests are excluded. Pale dots compare the home Games with the same earlier Games."
- The standard source line follows.
