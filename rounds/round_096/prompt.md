Build a pair of word clouds of Olympic medallists' surnames with Altair and the Slipstream helpers.

**Data.** Read `data/olympics.parquet`. Keep rows with a medal, year 2016 or earlier, not 1906, and sport other than Art Competitions. Drop exact duplicate rows. Make two groups: the Koreas (noc KOR or PRK) and the United States (noc USA).

**Surname.** For the Koreas, take the first word of the name, except when the first word is "Viktor" or "Yu-Na"; then take the last word. For the United States, remove anything in round brackets and anything in double quotes, turn commas into spaces, drop the suffixes Jr, Sr, II, III, IV and V (with or without a full stop), and take the last word. If the word just before it is one of van, von, de, la, der, du, del or st. (any case), keep that in front, repeating while it applies but always leaving at least one given name.

**Measures.** A medal is a distinct combination of year, event, noc and medal colour. Country medals = number of distinct medals in the group (372 and 2,791). For each surname, medals = number of distinct medals with at least one medallist of that surname. Share = medals divided by country medals. Sort by medals descending, then surname alphabetically. Expected: Kim 106 of 372 (28%, 38 gold, 114 athletes), then Lee 66, Park 42, Jeong 23, Jang 22; Johnson 46 of 2,791 (1.6%), then Smith 41, Williams 38, Davis 34, Jones 30. Also find how many top American surnames it takes for their combined distinct medals to reach at least Kim's share. Many surnames tie on 7 medals at the cut-off, so repeat the count over 300 random orders of tied names (seeded) and round the median to the nearest ten (about 80). Also find Kenya's total in `data/medal_table.parquet` to 2016 without 1906 (103).

**Canvas.** One layered chart, 1280 wide by 750 tall, in plain pixel coordinates with y running down, no axes, white background.

**Clouds.** Text marks, bold, centred, alphabetic baseline. Font size in pixels = 310 times the square root of the share, the same for both clouds, so Kim is about 165 px and Johnson about 40 px. Draw all 90 Korean surnames. Draw only American surnames whose size is 13 px or more, which means 5 or more medals (190 of 2,740). Pack each cloud greedily: take names from largest to smallest and place each at the free position nearest the cloud's centre, on a 2 px grid reaching 300 px from the centre each way; equal distances are taken in order of angle. A name's box is its estimated bold text width by its height from the baseline to the capitals (0.74 of the font size), plus 0.22 of the font size below the baseline if it has g, j, p, q or y, plus a margin of 1.5 px and 3% of the font size on every side. Boxes may not overlap. The Korean cloud is centred at x 300, y 366; the American at x 970, y 366. Colour: Kim and Johnson in `blue`, every other name in `slate`. No rotation.

**Text above and below each cloud,** centred on x 300 and x 970, middle baseline:
- y 12, 20 px bold `ink`: "South and North Korea" and "United States".
- y 36, 13 px `slate`: "372 medals, 1948-2016" and "2,791 medals, 1896-2016" (first and last year with a medal).
- y 698, 17 px bold `blue`: "Kim: 106 medals (28%), 38 gold" and "Johnson: 46 medals (1.6%)".
- y 723, 13 px `slate`: "More than Kenya had won by 2016 (103), shared by 114 athletes named Kim" and "It takes about 80 of the most successful American names together to match Kim's share".

**Title,** two lines: "Athletes named Kim shared in 28% of the two Koreas' Olympic medals;" and "America's top surname, Johnson, reached 1.6%".

**Subtitle,** two lines: "Surnames of Olympic medallists, Summer and Winter Games to 2016. The bigger the letters, the larger the share of the country's medals" and "won by an athlete or a team with that name in it. Both clouds use the same scale."

**Note,** three lines above the standard source line: "A medal counts once per name, however many teammates share it, so a team medal can count for several names. Letter area is proportional to share; long names look bigger." / "Korea: all 90 surnames, spelled as in the data (Lee, Li and Ri are kept apart). United States: the 190 of 2,740 surnames with 5 or more medals; the rest are too small to print." / "Leaves out the 1906 Games and Art Competitions. Kenya's total is its official medal count to 2016."

Use the theme's `enable`, `finish` for title, subtitle and note, and `save` for the PNG and SVG.
