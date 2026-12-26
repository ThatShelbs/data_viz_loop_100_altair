# Recreation prompt

Make a static Altair chart from `data/olympics.parquet` using the theme, `finish` and `save` helpers in `src/slipstream.py`. It is a pair of radar charts side by side: decathlon (left, men) and heptathlon (right, women). In each, a coloured circle shows the combined-event athletes and a black web shows the specialists in each component event.

## Data

1. Keep sport Athletics, season Summer, years 1984 to 2016. Sort by year, then id.
2. Decathlon events, in competition order, with display names: 100 metres (100 m), Long Jump (Long jump), Shot Put (Shot put), High Jump (High jump), 400 metres (400 m), 110 metres Hurdles (110 m hurdles), Discus Throw (Discus), Pole Vault (Pole vault), Javelin Throw (Javelin), 1,500 metres (1,500 m). Event strings start with "Athletics Men's ".
3. Heptathlon events, in competition order: 100 metres Hurdles (100 m hurdles), High Jump (High jump), Shot Put (Shot put), 200 metres (200 m), Long Jump (Long jump), Javelin Throw (Javelin), 800 metres (800 m). Event strings start with "Athletics Women's ".
4. Combined athletes: everyone in the Decathlon (or Heptathlon) event. Specialists: everyone in a component event, except an athlete who also entered the combined event at the same Games.
5. Within each event, drop rows without a weight, keep each athlete id once (first row), and take the mean weight. The specialists' average is the plain mean of the ten (or seven) event means. Gap = event mean minus combined-athlete mean.
6. Expected values, event mean and gap in kg. Decathletes 85.6 (218 men), ten specialists 85.2: 100 m 73 (-12), long jump 75 (-10), shot put 123 (+37), high jump 76 (-10), 400 m 72 (-13), 110 m hurdles 79 (-7), discus 116 (+31), pole vault 78 (-7), javelin 95 (+10), 1,500 m 65 (-21). Heptathletes 64.4 (194 women), seven specialists 65.6: 100 m hurdles 60 (-4), high jump 61 (-4), shot put 93 (+29), 200 m 58 (-6), long jump 60 (-5), javelin 72 (+8), 800 m 55 (-9).
7. For the footnote: weight coverage is athletes with a weight over all athletes, summed over all events (97%). Repeat step 5 within each Games; the largest absolute difference between decathletes and the ten-event average is 2.1 kg. Also find, within each Games, the smallest absolute gap between decathletes and any one event mean: it is below the pooled 7.05 kg at 6 of the 9 Games, and smallest in 2016 (3.3 kg, 110 m hurdles).

## Layout

Plot area 1,310 by 690 px with hidden pixel axes, y running downward. Both radars use the same scale, 2.35 px per kg from 0 at the centre. Centres: decathlon at x 345, heptathlon at x 990, both at y 252. Spokes are evenly spaced, the first event at 12 o'clock, then clockwise.

## Marks, back to front, for each radar

- Rings at 50 kg and 100 kg: thin `mist` lines, 1.3 px.
- A white halo (8 px white stroke) of every label, above the rings only, so no ring runs through text.
- The combined athletes' circle: radius = their mean weight, fill at 12% opacity, outline 4 px. `blue` for decathlon, `pine` for heptathlon.
- Spokes from the centre to each event's point: thin `slate` at 30% opacity.
- The web: a closed `ink` line, 2.2 px, joining the event means, with an `ink` dot (size 75) at each.
- Ring labels "50 kg" and "100 kg" in 11 px `slate`, halfway between the first two spokes, the 50 just inside its ring and the 100 just outside. A small "0" sits 22 px right of the centre.
- Event labels just outside the point or the circle, whichever is further out: name in bold 14 px `ink`, and below it in 13 px `slate` the rounded mean and gap, such as "123 kg (+37)", with a true minus sign for negatives. Centre-aligned at top and bottom, left-aligned on the right half, right-aligned on the left half.

## Under each radar

Starting 255 px left of the centre, at y 555: a short line in the circle's colour, then "Decathletes" (right radar: "Heptathletes") in bold 15 px of that colour. 270 px further right: a short `ink` line with a dot, then "Specialists in each event" (both radars) in bold 15 px `ink`. 36 px below, in bold 32 px and the matching colours: "85.6 kg" and "85.2 kg" (right: "64.4 kg" and "65.6 kg"). Beside each big number, starting 120 px right of its left edge, a two-line caption in 13 px `slate`, 29 and 46 px below the key: "average of" / "218 men" and "average of the ten" / "event averages" (right: "average of" / "194 women" and "average of the seven" / "event averages"). Then two lines in 14 px `slate`, 78 and 98 px below the key:

- Left: "The three throwers are 10 to 37 kg heavier than decathletes." / "The seven runners and jumpers are 7 to 21 kg lighter. The gaps cancel out."
- Right: "The two throwers are 8 to 29 kg heavier than heptathletes." / "The five runners and jumpers are 4 to 9 kg lighter."

## Title block and notes (verbatim, one line each)

Title:
- "Decathletes weigh 85.6 kg, almost exactly the average of ten specialists (85.2 kg),"
- "yet even the closest specialists average about 7 kg lighter"

Subtitle:
- "Average body weight of Olympic track and field athletes, 1984-2016. Distance from the centre is weight in kilograms."
- "Circle: athletes who do every event. Black web: specialists in each single event, clockwise in the order of competition. In brackets: gap to the circle."

Notes, above the standard source line:
- "Decathlon: 218 men. Heptathlon: 194 women. Each specialist average rests on 155 to 571 athletes. Weight is known for 97% of athletes."
- "Each athlete counts once per event, and each event counts equally in the average. Anyone also entered in the decathlon or heptathlon at that Games is not a specialist."
- "The decathlon match held within 2.1 kg at every Games. The 7 kg gap to the closest event is for all Games pooled; it was smaller at 6 of the 9 Games, down to 3.3 kg in 2016."
- "Starts in 1984, the first Olympic heptathlon. Stops at 2016 because few weights are recorded after that."
