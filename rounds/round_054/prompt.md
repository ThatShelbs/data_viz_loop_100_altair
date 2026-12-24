Build one Altair chart with the Slipstream theme from `data/olympics.parquet`. It is a pair of stacked barcodes: thin full-height stripes, one per national team, sorted by how much of the roster was kept, filled if the team won a medal.

**Data.** Keep years 1948 to 2016 and the sports Basketball, Handball, Hockey, Ice Hockey, Volleyball and Water Polo. Drop events whose name contains "Beach". Drop duplicates on id, games and event. Group by sport, event, noc and year: the roster is the set of ids, and medal is true if any member has a medal. For each team, find the team with the same event and noc at the previous year in which that event was held. Drop teams with no such predecessor. Kept = number of ids in both rosters; share = kept / current roster size. This leaves 1,043 teams, 1952-2016. For the note, also count the medal teams whose event was held again by 2016 (426) and those with no team of the same noc in the event's next Games (67); these 67 have no next result, so nothing is plotted for it. Football is not used because men's football has had an age limit since 1992.

**Groups.** Rebuilt: share under one third. Mixed: one third to one half, both included. Mostly kept: more than one half. Split the teams by whether the predecessor won a medal: 359 did, 684 did not.

**Order.** Within each of the two sets, group rows by sport, event, noc, year order first, then sort by share ascending; break ties with uniform random numbers drawn once per set from numpy default_rng with seed 54.

**Canvas.** One layered plot 1120 wide by 560 tall in pixel coordinates, y running downwards from 0, no visible axes. In each set the stripe step is (1120 - 44) / number of teams, each stripe is 0.8 of a step wide, and a 22 px gap is added before the second group and again before the third.

**Barcodes.** Top barcode: previous medallists, y 106 to 246. Bottom barcode: the others, y 384 to 474. Stripes for teams that won a medal at the current Games are solid `blue`; the rest are `slate` at 22% opacity.

**Text and rules.** Default text colour is `ink`.
- Column heads centred over the three groups of the top barcode, bold 16 px at y 10: "Rebuilt", "Mixed", "Mostly kept". Beneath at y 31, 13 px `slate`: "under a third of players kept", "a third to a half kept", "more than half kept".
- 28 px above each barcode, left-aligned at x 0, bold 17 px: "Teams that won a medal at the previous Games" and "Teams that did not". On the same lines, right-aligned at x 1120, 13 px `slate`: "359 teams, one stripe each" and "684 teams, one stripe each".
- 10 px below each barcode, a `slate` horizontal rule 1.5 px thick spans each group.
- Centred under each rule, 34 px below the barcode, bold 26 px `blue`: 67%, 55%, 59% (top) and 20%, 17%, 24% (bottom). At 58 px below, 13 px `slate`: "60 of 89 teams won a medal", "91 of 165 teams won a medal", "62 of 105 teams won a medal"; then "33 of 169 teams won a medal", "60 of 343 teams won a medal", "41 of 172 teams won a medal".

**Title block and footer**, through `slipstream.finish`.
- Title, two lines: "Keeping an Olympic medal team together brought no clear edge:" / "59% won a medal again, against 67% of rebuilt teams"
- Subtitle, two lines: "Each stripe is one national team in basketball, handball, field hockey, ice hockey, volleyball or water polo, 1952-2016. Blue: it won a medal." / "Stripes run from the fewest players kept since the previous Games (left) to the most (right). If keeping a team together helped, blue would gather on the right."
- Note, four lines: "Players kept: share of the roster that also played for the same country in the same event at the previous Games. Teams with equal shares are in random order." / "Among previous medallists, mostly kept minus rebuilt is -8 points (95% interval -23 to +6), so the gap could be chance. Without US men's basketball it is -3 points. Teams chose their rosters, so this is not proof of cause." / "Teams absent from the previous Games, or then under a different country code, are left out. 67 of 426 medal teams did not return at the next Games under the same code and are not counted." / "Men's football has had an age limit since 1992, so football is left out. Stops at 2016 because many later team entries have no country."

The interval is the difference in medal rates plus or minus 1.96 standard errors, with the standard error clustered by noc: sum each team's deviation from its group rate divided by group size (sign reversed for rebuilt teams) within each noc, square, add up, take the root.
