Build a percentile fan chart in Altair with the Slipstream theme (enable it, then use its finish and save helpers).

**Data.** From the olympics table keep Summer Games, 1972 to 2016. Wrestling panel: events "Wrestling Men's Super-Heavyweight, Freestyle" and "Wrestling Men's Super-Heavyweight, Greco-Roman", pooled. Weightlifting panel: event "Weightlifting Men's Super-Heavyweight". In each sport keep one row per athlete id and year. For each sport and year, compute the 10th, 25th, 50th, 75th and 90th percentiles of recorded weight (linear interpolation, missing weights ignored), the number entered, the number with a weight, the number at exactly 120 kg and the number above 120 kg. Band width = 90th minus 10th percentile, rounded to a whole number with halves up.

**Layout.** Two panels side by side, wrestling left and weightlifting right, 56 px apart, each 560 wide and 470 high. Fourteen px beneath each is a row 24 px high with one number per Games.

**Scales.** x is year, linear, 1970 to 2018, labels at every Games 1972, 1976 ... 2016, no gridlines, no title. y is weight, linear, 0 to 175, with gridlines and labels at 0, 25, 50, 75, 100, 125 and 150, written "0 kg", "25 kg" and so on, no title.

**Marks in each panel, back to front.** An area from the 10th to the 90th percentile at opacity 0.22; an area from the 25th to the 75th at opacity 0.45; a median line 3.5 px wide. Straight segments between Games. Wrestling is blue, weightlifting is slate.

**Limit lines, wrestling only.** Horizontal ink rules 5.5 px thick: at 130 kg from x 1986.6 to 2001.4, and at 120 kg from x 2002.6 to 2013.4. They sit in front of both areas and behind the 3.5 px median line, so where the median runs along a limit it shows as a blue line with a thin ink edge above and below.

**Panel headings,** left-aligned above each panel, 17 px bold in the panel colour, with a 13 px slate line beneath. Left: "Wrestling: a limit arrives" / "Super-heavyweight, freestyle and Greco-Roman together". Right: "Weightlifting: no limit" / "Super-heavyweight".

**Text in the wrestling panel** (x year, y kg). Bold 13 px ink: "No limit" left-aligned at 1972, 157; "Limit 130 kg" centred at 1994, 137; "Limit 120 kg" centred at 2008, 137. At 2004, 84, centred, 28 px bold blue: "31 of 40". Below it at 2004, 68, centred, 13 px ink, two lines: "wrestlers in Athens were listed" / "at exactly 120 kg". A thin 1 px slate vertical rule at 2004 from 94 to 112 kg joins this note to the band. Left-aligned at 1973, 68, 13 px slate, three lines: "Line: the middle athlete" / "Dark band: middle half" / "Pale band: middle 80%".

**Text in the weightlifting panel.** Bold 13 px ink, left-aligned at 1972, 168: "No limit, 1972-2016". At 2004, 84, centred, 28 px bold slate: "13 of 17". At 2004, 68, centred, 13 px ink, two lines: "lifters in Athens were listed" / "at more than 120 kg".

**Rows beneath.** Heading, 12 px slate, left-aligned: "Weight gap in kg between the edges of the pale band". Then the band width for each Games, 14 px bold in the panel colour, centred under its year. Wrestling: 46, 42, 46, 30, 25, 26, 11, 31, 5, 11, 16, 14. Weightlifting: 42, 42, 33, 32, 36, 51, 37, 47, 50, 26, 35, 34.

**Title,** two lines: "Olympic wrestling limited its heaviest men to 120 kg." / "In 2004, 31 of the 40 were listed at exactly that"

**Subtitle:** "Body weight of men in the heaviest class at each Summer Games, 1972-2016, in kilograms."

**Note,** three lines above the standard source line:
"Weight is recorded for 363 of 371 wrestlers and all 197 lifters. Weights per Games: wrestling 14 to 40, weightlifting 9 to 24."
"The records often repeat one weight for an athlete's whole career, so some wrestlers appear above the limit. Some may list the limit itself, not a scale reading."
"In 2016 the limits were 125 kg (freestyle) and 130 kg (Greco-Roman). Limits come from the sport's rules, not from the data."
