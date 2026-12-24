Recreate a fan of arrows from one shared origin, showing how the average body in each men's athletics event changed between two eras. Use Altair, `src/slipstream.py` for theme, colours, title block, footer and saving, and only `data/olympics.parquet`.

**Data.** Drop exact duplicate rows. Keep season Summer, sport Athletics, sex M. Drop events whose name contains "Relay". Keep one row per athlete, Games and event. Two eras: 1960, 1964, 1968 and 2008, 2012, 2016. Use rows with both height and weight known. For each event and era take mean height, mean weight, n and the variance of weight. Keep events with n of at least 30 in both eras: 22 events. dh = later mean height minus earlier; dw = the same for weight. The 95% margin of dw is 1.96 times the square root of the sum of (weight variance / n) over the two eras. Coverage is the share of entries with both measures, per event and era. Repeat for sex F, margins included, for the women's high jump and shot put figures in the footnote.

**Frame.** Plot area 1,080 by 690 px. x is dh, domain -3 to 8, ticks every 2 from -2 to +8, no vertical gridlines, title "Change in average height (cm)". y is dw, domain -5 to 16, ticks every 4 from -4 to +16, mist gridlines, title "Change in average weight (kg)". Tick labels carry a plus or a true minus sign, and 0 is plain; labels and titles 13 px. Slate rules at 55% opacity mark x = 0 and y = 0 across the whole plot.

**Reference curve.** Dashed slate line (6 on, 5 off, 1.5 px) from dh = -2.6 to 7.6: dw = W x ((1 + dh / H) squared - 1), where H and W are the unweighted averages of the 22 events' 1960s mean height and weight (about 179.8 cm and 75.4 kg).

**Arrows.** One straight rule per event from (0, 0) to (dh, dw), ending in a filled triangle rotated to the arrow's angle in pixels, with its centre pulled back 5 px (8 px for the highlighted events) so that the tip sits on the value. Draw in this order:
- Other events: slate, 1.6 px at 50% opacity, solid slate head of size 80, 13 px regular slate label.
- Shot put, Discus, Hammer, Javelin: blue, 3.5 px, head size 230, 16 px bold blue label.
- High jump: ink, 5 px, head size 300, 18 px bold ink label.

**Event labels.** Offsets are pixels from the arrow tip at (dh, dw): x positive to the right, y positive downwards. All text is vertically centred on its anchor.
- Left-aligned, 11 px right of the tip: Shot put, Discus, Hammer, Javelin, High jump and Decathlon at y 0; Pole vault y -3; 200 m y -6; 400 m y +4; Steeplechase y -4; 50 km walk y +7; 20 km walk y +6.
- Right-aligned, 11 px left of the tip: 10,000 m y 0; 5,000 m y +13; 1,500 m y +16.
- Long jump: left-aligned, x +4, y -20.
- Triple jump: left-aligned, x +2, y +22, just below the dashed line. It sits on the +4 gridline, so draw the same text behind it first with a 6 px white outline.
- 100 m: centred, x +37, y -39, in the gap between the Hammer and Discus arrows, further along the 100 m arrow's own direction.
- 800 m and Marathon share one label, "800 m, marathon" (see the notes below).
- 110 m hurdles and 400 m hurdles have no label. The footnote names them.

**Notes in the plot.** Each position is in data units (dh, dw) and marks the top of the text block. Left-aligned, regular weight, 14 px and 19 px line height unless stated. The slash marks a line break.
- At (2.11, 14.00), under the Shot put label (its tip plus 0.11 cm, minus 0.45 kg), slate: "2 cm taller, / 14 kg heavier".
- At (6.34, -2.23), under the High jump label (its tip plus 0.11 cm, minus 0.5 kg), slate: "6 cm taller, / 2 kg lighter".
- At (6.5, 9.6), ink: "Above the dashed line: / heavier for their height".
- At (6.5, 5.25), slate: "On it: same build, / just scaled up".
- At (6.5, 3.6), ink: "Below it: lighter / for their height".
- At (1.98, 0.75), slate, 13 px, one line: "800 m, marathon".
- At (-0.12, 0.95), ink, bold, 13 px, right-aligned so the text ends there, one line: "1960s average".

**Title**, two lines: "Since the 1960s, Olympic high jumpers have grown 6 cm without / gaining weight, while shot putters have gained 14 kg".

**Subtitle**, two lines: "Change in the average height and weight of entrants in 22 men's athletics events, from the 1960-1968 Games to the 2008-2016 Games. / Each arrow is one event. It starts at that event's own 1960s average."

**Footnote**, six lines before the standard source line:
1. "Two arrows have no label: the upper one is 110 m hurdles (+3.1 cm, +4.8 kg) and the lower one is 400 m hurdles (+3.3 cm, +3.2 kg)."
2. "95% margin on the men's weight change: high jump ±1.7 kg, shot put ±4.1 kg."
3. "Women (not drawn): high jump +6 cm with no clear weight change (−1.7 ±1.8 kg), shot put +5 cm and +16 kg (±4.5 kg)."
4. "Men's entries with height and weight recorded: 2,558 in 1960-1968 and 3,146 in 2008-2016, at least 91% of each event. Relays are left out."
5. "The comparison stops at 2016 because few body sizes are recorded after that."
6. "Dashed line: the weight change that keeps weight divided by height squared at its 1960s level, for the average of these events."

There is no legend.
