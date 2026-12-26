Rebuild this chart in Altair with the olympics table and src/slipstream.py (theme, colour tokens, finish and save helpers).

**Rows.** Drop exact duplicate rows. For each id, note the first year it appears at a Summer Games. Keep sport Rowing, years 1960 to 2016, events whose name contains "Coxed Eights" (men's and women's). A crew is one sex, year and team. Keep crews with exactly nine rows, all with age and weight. Sort each crew by weight, then height, then id, all ascending: position 0 is the coxswain, positions 1 to 8 are the rowers from lightest to heaviest. Drop crews where position 1 is less than 5 kg heavier than position 0. The chart uses 1988 to 2016: 110 of the 133 crews entered (50 women's, 60 men's).

**Measures.** In each crew, the people whose age equals the crew's highest age share a score of 1 equally; everyone else gets 0. For each sex and position, take the mean score (share of crews in which that person is the oldest), mean age and mean weight. Over both sexes the coxswain's mean score is 31%. A person is returning if the Games year is later than that id's first Summer year, otherwise a first-timer. Compare coxswains with rowers of the same status, over both sexes, taking the mean score per person: first-timers 13% (62 coxswains) against 3% (575 rowers); returning 55% (48 coxswains) against 19% (305 rowers). Mean of each coxswain id's own average score: 25%.

**Form.** Two rowing boats seen from above, women over men, on a drawing area 1,290 px wide and 756 px tall, both positions in pixels with y running down, no axes, no gridlines, no legend. All positions below are for the women's boat; the men's boat is the same drawing 325 px lower. All text is vertically centred on its y.

- Heading at x = 0, y = 14: "Women's eight" (pine) or "Men's eight" (blue), bold 20 px, followed at x = 154 (men 124) and y = 15 by "50 crews" or "60 crews" in slate 14 px.
- Hull: one filled area in mist at 75% opacity, centred on y = 128, from x = 150 to x = 1,290. With t running 0 to 1 along it, the half-width is 55 x (1 - |2t - 1|^5)^0.8 px, giving a long body with pointed ends.
- Nine circles on the centre line at x = 235 for the coxswain, then 355, 462, 569, 676, 783, 890, 997 and 1,104 for the rowers from lightest to heaviest. Circle area in square pixels = 64 x mean weight in kg. The coxswain is solid pine (women) or blue (men); rowers are white.
- In each circle, the share as a whole percentage: white bold 22 px for the coxswain, ink 17 px for rowers. Women: 34%, 12%, 10%, 9%, 6%, 4%, 8%, 8%, 10%. Men: 29%, 11%, 5%, 9%, 8%, 9%, 9%, 4%, 17%.
- Oars, for rowers only, in slate at 45% opacity, alternating sides and starting with the upper side for the lightest rower. The shaft is a 2.5 px rule from 40 px off the centre line at the rower's x to 76 px off it, 17 px to the left. The blade is a 9 px thick rule from there to 88 px off the centre line, 26 px to the left.
- Three rows of 14 px text centred under each circle at y = 238, 261 and 284: name, mean age with one decimal, mean weight as a whole number with "kg". Names: "Coxswain", "Lightest rower", "2nd", "3rd", "4th", "5th", "6th", "7th", "Heaviest rower". The coxswain's column is bold in the boat's colour, the others ink.
- At x = 0 in slate 14 px: row labels "Crew member", "Average age", "Average weight", and beside the hull in bold on three lines at y = 110, 128 and 146: "How often this" / "person is the" / "oldest aboard".

**Bottom strip.** A 1 px mist rule across the full width at y = 664. Below it three text blocks at x = 0, 440 and 880: a bold ink 16 px heading at y = 698, then two slate 14 px lines at y = 724 and 744.

- "By chance it would be 11%" / "With nine people aboard, each would be the" / "oldest in one crew out of nine."
- "Oldest more often, new or returning" / "At a first Games: coxswain 13%, each rower 3%." / "Back for another: coxswain 55%, each rower 19%."
- "Aged 56 at Rio 2016" / "Lesley Thompson-Willie steered Canada's women." / "Her eight rowers averaged 25."

**Title**, two lines: "The coxswain, the lightest person in an Olympic rowing eight," / "is the oldest aboard 31% of the time"

**Subtitle**, two lines: "Eight rowers and the coxswain who steers them, Summer Games 1988-2016. Bigger circle = heavier person." / "Rowers are lined up from lightest to heaviest, not in their real seats, which the data does not record."

**Note**, two lines above the standard source line: "110 of the 133 crews entered: those with exactly nine people listed, all with age and weight. The coxswain is taken to be the lightest, by at least 5 kg." / "When two or more people share the highest age in whole years, the crew is split equally between them. Counting each of the 78 coxswains once, at their average, gives 25%."
