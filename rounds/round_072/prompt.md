# Recreation prompt

Build one Altair chart with the Slipstream theme: two side-by-side panels of tilted body-size ellipses, one ellipse per men's sport, 1960-1968 on the left and 2008-2016 on the right.

## Data

1. Read `data/olympics.parquet`. Keep Summer rows, sex M, years 1960 to 1968 (period one) and 2008 to 2016 (period two).
2. Drop Art Competitions, Boxing, Weightlifting, Wrestling, Judo and Taekwondo. Drop events whose name contains "Rhythmic Gymnastics" or "Trampolining", and Rowing events containing "Lightweight".
3. Keep one row per id, games and sport. These are the entrants. Measured entrants have both height and weight.
4. Keep sports with at least 8 measured men at every one of the six Games. This leaves 16: Athletics, Basketball, Canoeing, Cycling, Diving, Equestrianism, Fencing, Football, Gymnastics, Hockey, Modern Pentathlon, Rowing, Sailing, Shooting, Swimming, Water Polo.
5. Per period and sport, pool the measured entrants and compute mean height, mean weight, the sample standard deviations and the 2 by 2 sample covariance of weight and height.
6. The centre of a period is the plain average of the 16 sport means. Subtract it from each sport's mean to get the sport's dot.
7. Ellipse outline: dot plus r times L times (cos t, sin t), with L the lower Cholesky factor of the covariance (weight first, height second), r = square root of (2 ln 2), about 1.177, and t at 91 even steps from 0 to 2 pi.
8. Average gap: the mean absolute difference of sport means over all 120 pairs of sports, for height and for weight. Typical spread: the plain average of the 16 standard deviations. Growth: later gap over earlier gap, minus 1.
9. Repeat steps 1 to 8 for women (7 sports remain) for the note only. Repeat for men without the event exclusions of step 2 for the 51% in the note.

## Panels

Each panel is 600 wide by 520 tall, 40 px apart. Both use the same linear scales with no rounding: x = weight difference from -30 to 45 kg, y = height difference from -30 to 35 cm. Ticks every 10, signed (+10, −10), with plain 0. Theme gridlines on both axes. x title in both panels: "Weight compared with the average sport (kg)". y title in the left panel only: "Height compared with the average sport (cm)".

Layers, bottom to top:

1. A `slate` rule at x = 0 and one at y = 0, opacity 0.5.
2. The 12 other sports: ellipse outlines in `slate`, width 1, opacity 0.4, no fill, plus centre dots in `slate`, size 36, opacity 0.8.
3. Four key sports: Basketball and Water Polo in `blue`, Gymnastics and Diving in `ink`. Fill opacity 0.13, outline width 2.5, centre dot size 110. No legend.
4. Two 1 px straight leader lines in each panel, each ending on its sport's dot: `ink` for Diving, `slate` for Rowing. Starting points (kg, cm): left panel, Diving (-4.7, -15.7), Rowing (4.2, 17.7); right panel, Diving (-8.5, -17.3), Rowing (5.5, 16.8). They sit above the fills and outlines and below the key dots.
5. Bold 15 px labels in the sport's colour ("Rowing" in `slate`; its ellipse and dot stay styled like the other grey sports), at these (kg, cm) positions. Left panel: "Basketball" (13, 25.5) left-aligned; "Water polo" (22, 7) left-aligned; "Gymnastics" (-19, -14) right-aligned; "Diving" (-7, -17) left-aligned; "Rowing" (1.2, 19) left-aligned. Right panel: "Basketball" (17, 32) right-aligned; "Water polo" (32, 9) left-aligned; "Gymnastics" (-19, -23) right-aligned; "Diving" (-8, -18) left-aligned; "Rowing" (1.2, 18) left-aligned. No label touches the zero lines.

Panel headings, left-aligned to the plot area, bold 18 px, with two 14 px `ink` lines beneath (line height 20):

- "Rome 1960 to Mexico City 1968" / "Average gap between two sports: 5.6 cm and 6.3 kg" / "Typical spread inside a sport: 6.7 cm and 8.2 kg"
- "Beijing 2008 to Rio 2016" / "Average gap between two sports: 8.8 cm and 10.8 kg" / "Typical spread inside a sport: 6.9 cm and 9.3 kg"

## Title block and note (use `slipstream.finish`)

- Title: "The height gap between Olympic men's sports has grown 57% since the 1960s"
- Subtitle line 1: "Body size of men in 16 Summer sports without weight classes. Each ellipse is one sport: the dot marks its average man, the outline holds about half its men."
- Subtitle line 2: "The average basketball player stood 21 cm above the average gymnast in the 1960s, and 33 cm above him in 2008-2016."
- Note line 1: "Grey: athletics, canoeing, cycling, equestrianism, fencing, football, hockey, modern pentathlon, rowing, sailing, shooting, swimming."
- Note line 2: "Left out because they were added after the 1960s: trampolining and lightweight rowing (with them, the growth is 51%) and, for women, rhythmic gymnastics."
- Note line 3: "Zero is the average of the 16 sport averages in that period. Average gap: mean difference over all pairs of sports. Spread: mean standard deviation of the sports."
- Note line 4: "Sports with at least 8 measured men at all six Games. Height and weight known for 96% and 98% of entrants. Women, 7 sports: the height gap went from 4.3 to 7.1 cm."
- The standard source footer follows. Save with `slipstream.save`.
