# Recreation prompt

Build a pair of 100% stacked area charts, men on the left and women on the right, in Altair with the Slipstream theme.

**Data.** Read `data/olympics.parquet` and drop exact duplicate rows. Keep the sports Boxing, Judo, Taekwondo, Weightlifting and Wrestling, years 2000 to 2024, and remove the event "Judo Team, Mixed".

**Class weight.** Every class (sport, year, sex, event) gets one weight in kg. If the event name holds an official limit in brackets (2020-2024 names), use it: the upper limit when written as "≤N" or "A-N", and N x 1.1 when written as ">N". Otherwise use the median of the recorded `weight` of all entrants in that class. Group classes, upper edge included. Men: up to 55, 55-62, 62-70, 70-80, 80-95, over 95. Women: up to 50, 50-55, 55-60, 60-66, 66-76, over 76.

**Nation groups.** "Four" is CHN, JPN, KOR and PRK. "Rest of Asia" is every other nation with continent Asia in `data/reference/noc.csv`. "Europe" is continent Europe. Everything else is "Americas, Africa, Oceania". That includes two 2024 bronzes with no continent in the file: EOR (Refugee Olympic Team, women's boxing, 66-76 kg group) and AIN (Individual Neutral Athletes, men's weightlifting, over 95 kg group). Keep them there; the totals below include them.

**Measure.** Count rows with a medal by sex, weight group and nation group; divide by the total for that sex and weight group. Stack from the bottom in this order: four, rest of Asia, Europe, Americas/Africa/Oceania. Totals by group: men 87, 190, 182, 163, 221, 233; women 102, 85, 111, 76, 168, 83.

**Form.** Two panels, each 600 wide and 520 tall, 80 apart. x is the group position 0 to 5, domain exactly 0 to 5 so the areas touch both sides, no grid, no title. Its labels have two lines, for example "Up to 55 kg" over "87 medals", "55-62 kg" over "190 medals", "Over 95 kg" over "233 medals"; size 12.5, ink, 12 px below the plot. y is share, domain 0 to 1, ticks at 0%, 25%, 50%, 75% and 100%, size 13, mist gridlines, no title. Areas join the groups with straight lines. A 2 px white line runs along the top edge of the lower three layers.

**Colours.** Four: blue for men, pine for women, solid. Rest of Asia: slate at 50% opacity. Europe: slate at 24%. Americas, Africa, Oceania: mist at 75%.

**Labels in the plot.** The share of the four, as a whole percent, is printed in bold white size 15, 18 px below the top edge of its area at groups 0 to 4 (centred; left-aligned with an 8 px inset at group 0). Men: 15%, 24%, 17%, 13%, 12%. Women: 29%, 36%, 25%, 28%, 22%. At group 5 it stands outside the plot, 10 px to the right of the edge at the height of the area's top, bold size 28 in the panel's main colour: 6% for men, 37% for women. Near the bottom left of each main area (x 0.07, y 0.035), bold white size 15: "China, Japan, North and South Korea". The other names are bold ink size 15, centred in their layers: for men, "Rest of Asia", "Europe" and "Americas, Africa, Oceania", all at group 3; for women, "Rest of Asia" at group 2, "Europe" at group 3, "Americas, Africa, Oceania" at x 4.05, y 0.93.

**Panel headings.** Left-aligned to the plot, bold size 19 in the panel's main colour, with two slate lines of size 14 beneath.
- Men: "Men: the four fade as the classes get heavier" / "Counting only judo and weightlifting, the two sports with women's" / "classes over 76 kg, their share over 95 kg is 11%"
- Women: "Women: the four stay strong to the top" / "In 2000-2016, 55% of their entries over 76 kg won a medal. For their men" / "over 95 kg in the same two sports, judo and weightlifting, it was 20%"

The 11% is 11 of 101 medals. The 55% (23 of 42) and 20% (7 of 35) are medal rows divided by all judo and weightlifting rows of the four nations in the heaviest group, 2000 to 2016.

**Title** (two lines): "In Olympic lifting and combat sports, China, Japan and the Koreas" / "win 6% of men's heaviest-class medals but 37% of women's"

**Subtitle** (two lines): "Share of Olympic medals by weight class, lightest to heaviest, in boxing, judo, taekwondo, weightlifting and wrestling." / "Summer Games 2000-2024."

**Footer notes** (four lines, then the standard source line from `slipstream.finish`):
- "The heaviest women's classes are judo and weightlifting only. There, China, Japan and the two Koreas won 11 of 101 men's medals over 95 kg (11%) and 31 of 83 women's over 76 kg (37%)."
- "Classes are grouped by the median recorded weight of their entrants in 2000-2016 and by their official limit in 2020-2024. Lines between groups only connect them."
- "Boxing, judo, taekwondo and wrestling mostly award two bronzes per class. Judo's mixed team event is left out. Turkey, Israel and the Caucasus count as Europe, as in the Olympic associations."
- "The Americas, Africa, Oceania layer also holds two 2024 bronzes that belong to no continent: the Refugee Olympic Team's in women's boxing (66-76 kg) and a neutral athlete's in men's weightlifting (over 95 kg)."
