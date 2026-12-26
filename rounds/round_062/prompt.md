Build a circular year calendar with Altair and `src/slipstream.py`, showing when in the year each Olympic Games was held.

**Data.** Use `data/editions.parquet`. Keep rows with year 1924 or later and a known opening ceremony, and drop `edition_id` 48 (the 1956 Stockholm equestrian events). That leaves 24 Summer and 25 Winter Games. For each, the start share is (day of year of the opening ceremony minus 1) divided by 365, or 366 in a leap year, using the actual date (Tokyo 2020 was held in 2021). The end share is the same formula for the day after the closing ceremony. A Summer Games is "outside" if its opening ceremony was before July or its closing ceremony after August. Count outside Games in 1924-1952 (0 of 6), 1956-1988 (6 of 9) and 1992-2024 (1 of 9).

**Canvas.** One layered chart, 1,300 by 900 px, hidden axes, x domain -450 to 850, y domain 450 (bottom) to -450 (top), so one unit is one pixel and the dial centre is at (0, 0). Position on the dial: x = r sin(2 pi share), y = -r cos(2 pi share), so 1 January is at 12 o'clock and time runs clockwise. Radius r = 80 + 3.2 times (year minus 1924), with the coded year (2020 for Tokyo).

**Dial background.** A filled wedge from 1 July to 1 September, from radius 66 to 416, in mist at opacity 0.75. Four mist circles 1 px wide at the radii of 1924, 1956, 1992 and 2024. Twelve mist spokes 1 px wide at the first of each month, from radius 66 to 416. Three-letter month names centred on each month at radius 432, slate 13 px, except Jul and Aug in bold ink 14 px. The years 1924, 1956, 1992 and 2024 in slate 11 px with a white 5 px halo, on their circles at share 0.353 (early May).

**Arcs.** One thick curved line per Games from start share to end share at its radius, 40 points each, butt ends. Winter Games: sky, 5 px. Summer Games within July and August: blue at opacity 0.38, 9 px. Summer Games outside: solid blue, 9 px. Tokyo 1964 (outside, so one of the 6 of 9) and Tokyo 2020 (within): ink, 9 px, drawn on top.

**Arc labels**, ink 12 px. To the left of their arcs, right-aligned: "Melbourne 1956", "Mexico City 1968", "Munich 1972". "Sydney 2000" is right-aligned just above the late end of its arc. To the right of their arcs, left-aligned: "Rome 1960", "Seoul 1988", and in bold 13 px "Tokyo 1964". A thin ink leader runs from the early end of the Tokyo 2020 arc outward 56 px to "Tokyo 2020", bold 13 px, right-aligned, outside the wedge.

**Right column**, left edge at x = 500. At y = -385 and -364, bold ink 15 px: "Summer Games whose opening or closing" / "ceremony was outside July and August". Then three rows 78 px apart starting at y = -315. Each has a bold 28 px count, and 98 px to its right a bold ink 14 px period with slate 12.5 px text beneath:
- "0 of 6" (slate), "1924-1952", "Opening and closing ceremonies" / "both in July or August"
- "6 of 9" (blue), "1956-1988", "Melbourne, Rome, Tokyo, Mexico City," / "Munich, Seoul"
- "1 of 9" (slate), "1992-2024", "Sydney"

Three text blocks follow, with bold ink 15 px headings and slate 13 px lines 18 px apart:
- y = -40: "Tokyo: 11 weeks earlier"; "Its first Games opened on 10 October." / "Its second opened on 23 July," / "in the middle of summer."
- y = 75: "Down south, July and August are winter"; "Melbourne and Sydney both opened in spring." / "Rio de Janeiro, in the tropics, held its" / "2016 Games in August."
- y = 190: "The Winter Games barely moved"; "All 25 opened and closed between" / "24 January and 28 February."

A key starts at y = 310, rows 24 px apart, each with a 26 px line swatch in the arc's own style and slate 13 px text: "Summer Games, outside July and August", "Summer Games, within July and August", "Tokyo's Summer Games: 1964 outside, 2020 within", "Winter Games".

**Title** (two lines): "Six of the nine Summer Olympics in 1956-1988 strayed outside July and August;" / "only one of nine has since"

**Subtitle** (two lines): "The circle is one year, read clockwise from January at the top. Each arc is one Games, from opening to closing ceremony." / "The earliest Games, in 1924, are nearest the centre; the latest are at the rim. The shaded wedge is July and August."

**Note** (three lines, above the standard source line): "Starts in 1924, the first year with both Summer and Winter Games. Some earlier Games have no opening or closing date in the data. The three periods were chosen after seeing the dates." / "Tokyo 2020 was held in 2021. The 1956 equestrian events, held in Stockholm in June, are left out. The data does not say why dates were chosen." / "Counts use ceremony dates only: some Games, especially early ones, held events well before the opening ceremony."

Use `slipstream.finish` for title, subtitle and note, and `slipstream.save` to write the files.
