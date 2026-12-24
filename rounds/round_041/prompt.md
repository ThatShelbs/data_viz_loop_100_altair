# Recreation prompt

Build a beeswarm in Altair with the Slipstream theme (`src/slipstream.py`): one dot per nation, packed without overlap in two bands (Asia above, the rest of the world below) on one shared percent axis.

## Data

1. From `data/olympics.parquet` keep season Summer and drop Art Competitions. The older sports are those with any row in 1960. Every other sport is an added sport.
2. Keep years 1964 to 2016 with a medal, and drop exact duplicate rows.
3. An event in a given year is a team event if any one nation has more than one gold medallist (distinct id) in it. Count one medal per distinct year, event, medal, noc and unit, where unit is `team` in team events and `id` in solo events. This gives 10,708 medals.
4. Join `name` and `continent` from `data/reference/noc.csv` on noc. Asia is continent Asia; everything else is the rest.
5. Per noc: medals = count, added = count in added sports, share = 100 x added / medals. Draw only nations with at least 10 medals (75 nations: 13 in Asia, 62 elsewhere).
6. Pooled share per band, from all medals including the 64 undrawn nations: Asia 527 of 1,550 (34%), rest 909 of 9,158 (10%, 9.9 before rounding).

## Layout

- Plot area 1,200 x 780 px. x is share, linear, domain -6 to 80, not niced; the part below 0 is only room for dots and names. y is a pixel position from 0 at the top to 780, with no axis.
- x axis at the bottom: ticks every 10 from 0 to 80 with a percent sign, vertical `mist` gridlines, 13 px labels, not flushed at the ends, title "Share of the nation's Summer medals won in sports added since 1964".
- Drawn dot radius in px = 1.4 x square root of medals (in Vega a circle's size is the square of its diameter, so size = 4 x radius squared).
- Named nations: every nation in Asia, and elsewhere those with 50 or more medals or a share of 25% or more. Other dots stay blank, unless the name fits inside.
- Dots and names are placed together, separately per band, from most medals to fewest (ties by name). x is exact. Try heights 1 px apart, starting from the band's top plus the dot's radius, and take the free one closest to the band's centre line (the upper one on a tie). Free means at least 1.5 px from every placed dot, 2 px from every placed name box, and, if the nation is named and its name does not fit inside, room for the name in one of the spots below. Bands (centre, top, bottom): Asia 105, 26, 185; rest 505, 222, 780.
- A name fits inside if each of its lines, at the height of its own far edge, leaves at least 3 px to the dot's edge on both sides. Use real Segoe UI letter widths, 13 px between lines. Try 12 px type, then 11 px (used for East Germany and Poland).
- Spots for a name outside, in order: right of the dot, left of it, centred 10 px above its edge, centred 10 px below, then above or below shifted sideways so that the name lines up with one side of the dot. The gap at the sides is 4 px. Dots at 0% use only the left spot. The name's box is its width plus 2 px on each side and 16 px high. It must stay in the band, 2 px clear of all dots, clear of other names, and 3 px clear of the band's pooled line.

## Marks

- Dots: Asia `blue` at full opacity; rest `slate` at 35% opacity over an identical white dot, so nothing shows through. All have a 1 px `white` outline.
- Pooled lines: vertical `ink` rules 2 px wide, behind the dots, at the unrounded pooled shares. Asia from y 26 to 185, rest from y 222 to 780.
- Line headings, bold 20 px, centred on each line: "Asia: 34%" in `blue` at y 12, and "Rest of the world: 10%" in `ink` at y 206.
- Names inside dots: centred, bold `white` in Asia, `ink` elsewhere. Use the short forms USA, Britain, Soviet Union, East Germany and South Korea inside dots, with two-word names on two lines. Names outside dots: full name, 12 px `ink`.
- White backing: a plain `white` rectangle behind every name that sits outside a dot (the name's box) and behind the two line headings (120 x 26 px for Asia, 244 x 26 px for the rest), above the gridlines and below the dots, so no gridline runs through text.

## Annotations

In the empty right side of the lower band, left-aligned at x = 48%, over a plain `white` rectangle (47% to 79.8%, y 380 to 625) that hides the gridlines. Headings are bold 15 px `ink`; body text is 14 px `slate` with a 20 px line height.

- y 400, heading: "Asia is strong in what was added". Body from y 425, three lines: "Asia won 87% of badminton medals, 85% in table" / "tennis, 48% in archery and 32% in judo." / "In sports already there in 1960, it won 11%."
- y 530, heading: "Not just South Korea and Japan". Body from y 555, three lines: "South Korea won 149 of its 258 medals in added" / "sports. Without it and Japan, Asia's share is" / "still 27%."

## Text (use `slipstream.finish`)

- Title, two lines: "Asia won 34% of its Summer Olympic medals in sports added since 1964;" / "for the rest of the world it is 10%"
- Subtitle, two lines: "Each dot is a nation with at least 10 medals at the Summer Games of 1964-2016. Dot area shows its number of medals. Lines: all medals in the group combined." / "Added sports are those not on the 1960 programme, such as judo, volleyball, table tennis, badminton and taekwondo."
- Note, three lines: "Also added: archery, baseball, golf, handball, rugby sevens, softball, synchronized swimming, tennis and triathlon. Archery, golf, handball and tennis had been Olympic sports before and came back." / "The gap holds in both halves: Asia 24% and the rest 6% in 1964-1988, 37% and 13% in 1992-2016. The lines include 64 nations with fewer than 10 medals, not drawn." / "Outside Asia, names go to nations with 50 or more medals or a share of 25% or more. Former states are separate dots. A team medal counts once. Stops at 2016 because later team medals are missing from the athlete records."
- The standard source line follows from the helper.
