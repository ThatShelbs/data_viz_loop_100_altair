# Recreation prompt

Build one Altair chart with the Slipstream theme: a large lollipop panel, a small aligned table under it, and a row of four small lollipop panels.

## Data

Use `data/olympics.parquet`. Keep Summer Games from 1984 to 2016 and the sports Volleyball, Basketball, Handball, Hockey and Water Polo. Drop every event whose name contains "Beach" (beach volleyball is filed under Volleyball). Keep one row per id, year and sport.

A team is one year and noc within a sport and sex. Era is "before" for years below 2000 and "after" otherwise. Keep teams with at least 10 recorded heights. Sort a team's heights ascending and linearly interpolate them to 12 evenly spaced positions from the minimum to the maximum, so position 1 is the shortest player and position 12 the tallest. Average each position across teams within an era. Change = after mean minus before mean at that position. Skip a sport and sex with no "before" teams (women's water polo).

Stretch = change at position 12 minus change at position 1. For 95% intervals, resample teams with replacement within each era 4,000 times (seed 63, one generator used in the sport order above, women then men, "after" drawn first) and take the 2.5 and 97.5 percentiles.

## Layout

Everything stacks vertically: main panel (1240 by 340), table (1240 by 78, 4 px below), then 34 px lower the row of four panels (each 280 by 190, 40 px apart). No axes, gridlines or legend in any chart panel. In every panel x is position 1 to 12 on a linear scale with domain 0.4 to 12.6. Changes are written with one decimal, a plus sign or a true minus sign.

**Main panel, women's volleyball.** y is change in cm, domain -1.4 to 6. A thin slate rule at zero spans the panel. Each position has a pine stem 9 px wide from zero to its value and a pine filled circle of area 620 at the value. Each value is printed in bold 17 px pine, 26 px above the circle, or 26 px below it when negative. Panel title, 17 px bold pine, left: "Women's volleyball: change in height at each place in the team, cm".

Text in the main panel, all left-aligned:

- At x 0.4, y 5.3, bold 17 px ink: "What changed in 2000: the libero"
- At x 0.4, 14 px slate, three lines at y 4.8, 4.37 and 3.94: "Sydney was the first Olympics with this role, a back-court" / "defender who may not attack at the net, so reach counts" / "for less than it does for an attacker."
- At x 1.45, y -0.62, 14 px slate: "No clear change: 95% interval −2.9 to +2.1 cm" (the interval for the shortest player)

**Table.** Three text rows on the same x scale, 14 px, centred. Row 1, bold ink: Shortest, 2nd, 3rd, 4th, 5th, 6th, 7th, 8th, 9th, 10th, 11th, Tallest. Row 2, slate, labelled "1984-1996, cm" at the left: the before means with one decimal. Row 3, slate, labelled "2000-2016, cm": the after means. Row labels are 13 px.

**Small panels.** Row title, bold 17 px ink: "The same comparison in other teams, cm", with a 13 px slate line under it: "These four panels share one scale, smaller than the scale above." Left to right:

- "Men's volleyball" (blue title and marks), sub-line "Stretched too, but less"
- "Women's basketball", sub-line "No clear stretch"
- "Women's handball", sub-line "No clear stretch"
- "Women's hockey", sub-line "No clear stretch"

Panel titles are bold 15 px, sub-lines 13 px slate. The last three have ink titles and slate marks. y domain is -1.8 to 4.4, with a slate zero rule. Stems are 4 px wide at 55% opacity, heads are solid circles of area 110. At y -1.45 write in bold 14 px, in the mark colour, "Shortest" plus its change at the left edge (x 0.5, left-aligned) and "Tallest" plus its change at the right edge (x 12.5, right-aligned): +0.7 and +3.7, +0.3 and −0.5, +0.6 and +2.2, +1.3 and +2.2.

## Title, subtitle, footer

Use `slipstream.finish`.

Title, two lines: "Olympic women's volleyball teams have grown 5 cm at the tall end" / "and not at all at the short end"

Subtitle, two lines: "Teammates lined up from shortest to tallest, then averaged across teams. Each stem is the change in average height" / "at that place in the line, from the Summer Games of 1984-1996 to those of 2000-2016."

Note, three lines before the standard source line:

- "Teams with at least 10 recorded heights: 28 of 36 women's volleyball teams in 1984-1996 and 59 of 60 in 2000-2016. Beach volleyball is left out. Rosters larger or smaller than 12 are scaled to 12 places."
- "Stretch = change at the tall end minus change at the short end: +5.6 cm in women's volleyball (95% interval +2.7 to +8.2), +3.0 in men's. Men's basketball, handball, hockey and water polo: −1.5 to +0.8, none clear."
- "The timing fits the libero rule but does not prove it is the cause. Stops at 2016 because too few heights are recorded after that."

Save with `slipstream.save`.
