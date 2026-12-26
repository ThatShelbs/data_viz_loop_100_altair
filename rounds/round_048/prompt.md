Recreate a grid of twelve drawn seesaws showing how far apart in weight two Olympic partners are, compared with two rivals.

**Data.** Use `olympics.parquet`, years up to 2016, exact duplicate rows dropped. A team is one combination of year, season, event, noc and team. Group these events (all years available):
- Synchronized diving: Diving events with "Synchronized" in the name
- Artistic swimming duet: Synchronized Swimming Women's Duet
- Rowing pairs and doubles: men's and women's Coxless Pairs and Double Sculls (no lightweight events)
- Canoe and kayak doubles: all Canoeing events containing "Doubles", slalom included
- Tennis, Badminton and Table tennis doubles: the men's and the women's doubles of each
- Beach volleyball: both events
- Two-person bobsleigh: Men's Two and Women's Two
- Two-person keelboat: Sailing Men's and Mixed Two Person Keelboat
- Luge doubles: Luge Mixed (Men)'s Doubles
- Two-person dinghy: all four Sailing events: Men's, Women's and Mixed Two Person Dinghy, and Mixed Two Person Heavyweight Dinghy ("Mixed" means open; the same-sex rule below still applies)

Keep teams with exactly two distinct athletes of the same sex and both weights known. Drop an event at a Games if fewer than three such teams remain. For each team compute the partner gap (heavier minus lighter weight) and the rival gap: the mean absolute weight difference between its two athletes and every athlete of the other kept teams in the same event and Games (average over the other teams, all four cross pairs each). For each sport average both over teams. Gap index = 100 x mean partner gap / mean rival gap. Difference = index minus 100, rounded. A 95% interval comes from 4,000 resamples of whole Games within the sport (seed 48, sports processed in the order listed above, with keelboat before luge). Also average the heavier and the lighter partner's weights. Order sports by gap index, lowest first.

**Canvas.** One layered chart, 1,280 x 1,015 px, both axes hidden, x from 0 to 1,280 and y from 0 at the top to 1,015. Four columns 325 px wide and three rows 350 px tall, filled left to right, then down.

**Row headings**, bold 15 px `slate`, left aligned at x 0 at the top of each row, with a `mist` line 1.5 px thick across the full width 16 px below: "Partners who move in time", "Partners who share a court", "Partners who share a sled or a sailing boat".

**Text in each cell**, left aligned at the cell's left edge, measured from the cell top: at 40 px the sport name, bold 14 px `ink`; at 65 px the result, bold 23 px in the cell colour, "33% closer", "23% further apart" or "No different"; at 89 px, 13 px `slate`, "5.2 kg apart; rivals 7.7 kg" with that sport's values to one decimal.

**Cell colour.** `blue` if the interval is wholly below 100, `ink` if wholly above, `slate` if it includes 100 (only bobsleigh).

**Seesaw in each cell.** Pivot point 140 px from the cell's left and 206 px from its top.
- Ground: `mist` line 2 px thick, 224 px wide, 93 px below the pivot point.
- Support: filled `slate` triangle at 35% opacity, apex 3 px below the pivot point, base 44 px wide, 92 px below it.
- Dashed beam (`slate`, 2 px, dash 5-4): 224 px wide in horizontal extent, centred on the pivot, left end low, right end high, total drop 130 px in every cell. This is index 100, the rivals.
- Solid beam (cell colour, 6 px, round ends): same horizontal extent, total drop 130 px x index / 100, so a level beam would mean identical partners.
- Wedges: the two triangles between the solid and dashed beams, filled in the cell colour at 22% opacity, behind both beams.
- Discs in the cell colour resting on the solid beam, 92 px left and right of the pivot. Radius in px = square root of (5.9 x kg), so area shows weight. Heavier partner's mean on the left, lighter on the right. The rounded kg is printed inside in bold 15 px `white`.

**Labels in the first cell only**, 12 px `slate`: "Rivals" just right of the upper end of the dashed beam; "Heavier partner" and "Lighter partner" centred under the two discs, 14 px below the ground line.

**Title** (two lines): "Synchronized divers are 33% closer in weight to their partner than to rivals;" / "two-person dinghy crews are 23% further apart"

**Subtitle** (three lines): "Average weight gap between two Olympic partners of the same sex, against the gap between athletes on rival teams in the same event." / "The steeper the solid beam, the bigger the gap between partners. Dashed beam: the gap between rivals, drawn at the same tilt for every sport." / "Discs show the average weight of the heavier and the lighter partner, in kilograms."

**Note** (three lines, above the standard footer): "4,835 pairs, 1908-2016: 82% of same-sex pairs in these events; the rest lack a recorded weight or had too few rivals. A pair counts once per event and Games. Years vary by sport." / "Every difference except bobsleigh's is larger than chance would explain (95% intervals, resampling whole Games). Lightweight rowing and mixed-sex pairs are excluded." / "Keelboat and dinghy include open events when both sailors are the same sex. Two-person skiffs and multihulls are not shown."

Use the Slipstream theme with its `finish` and `save` helpers.
