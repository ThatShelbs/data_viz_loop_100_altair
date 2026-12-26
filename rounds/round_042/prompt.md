# Recreation prompt

Draw a radial bar chart of every event at the 1904 Summer Olympics, with a text column to its right, in Altair with the Slipstream theme.

## Data

Read `data/olympics.parquet` and `data/editions.parquet`. Keep Summer Games up to 2016, without 1906 and without the sport Art Competitions. Host nation is `host_noc` from the first Summer row of `editions` for each year. For each year, sport and event, count distinct athlete ids (n) and those whose `noc` is the host (home). Share = home / n. An event is host-only when home = n. It is host-won when more than half of its distinct gold medallists have the host's `noc`; this matters for two mixed teams in 1904, the fencing team foil (1 American of 3, not a US win) and the gymnastics team all-around (5 of 6, a US win).

The wheel uses the 95 events of 1904 (host USA); 43 are host-only. Of the other 52, Americans won 32. The table uses host-only events and total events per Games.

## Wheel

Left view, 860 by 860 px, centre in the middle. Radius 125 px is 0% and radius 300 px is 100%. Each event is one spoke of equal angle, running clockwise from the top. Blank space is 4 spokes wide at the top (half on each side of 12 o'clock) and 0.8 of a spoke between sports, so one spoke is the full circle divided by 95 + 0.8 x 17 + 4. Each wedge fills the middle 82% of its slot (from 0.09 to 0.91).

Order sports by share of events that are US-only (descending), then number of events (descending), then mean US share of the field (descending), then name. This gives Boxing, Archery, Roque, Water polo, Cycling, Rowing, Gymnastics, Golf, Track and field, Swimming, Fencing, Wrestling, then the sports with none, ending with Lacrosse. Within a sport, order events by US share descending, then event name.

A US-only event is a full wedge from 0% to 100% in `blue`. Any other event is a wedge from 0% to its US share in `blue` at 28% opacity, then a wedge from there to 100% in `ink`. No strokes.

Sport labels are 14 px and run along the radius, starting 10 px outside the wheel at the middle angle of the sport. On the left half they are flipped so they read outward to inward and are right-aligned. Text is the sport name, then "N of M" (US-only events of all events), for example "Boxing 7 of 7" and "Track and field 5 of 24" (Athletics is renamed Track and field; also "Tug of war" and "Water polo"). Sports where every event is US-only are bold `blue`; the rest are `slate`.

In the gap at the top, centred, 12 px `slate` labels "0%", "50%" and "100%" sit at their radii. In the centre: "43 of 95" in bold 38 px `blue`, 22 px above the middle; below it "events had only" and "American athletes", 16 px `ink`, 14 and 35 px below the middle.

## Text column

Right view, 400 by 860 px, 30 px from the wheel, no axes. All text is left-aligned at x = 0 unless stated, y measured from the top. Headings are 16 px bold `ink`; other text is 14 px.

- y 118, heading "One spoke is one event". Key rows at y 150, 178 and 206: a 16 px square, then `ink` text at x = 26: "US-only event" (`blue`), "American share of the athletes" (`blue` at 28% opacity), "Foreign share of the athletes" (`ink`).
- y 276, heading "How often Americans won". In `slate` at y 302 and 324: "All 43 US-only events: the gold was certain." and "32 of the 52 events with foreigners in the field."
- y 410, heading "No other Summer host came close". In `slate` at y 434 and 454: "Events with only host-nation athletes," and "Summer Games to 2016".
- Table from y 486, rows 28 px apart, values right-aligned at x = 320, `slate`: Athens 1896, 1 of 43; Paris 1900, 4 of 90; St. Louis 1904, 43 of 95; London 1908, 10 of 109; Stockholm 1912, 0 of 102; Antwerp 1920, 4 of 153; Paris 1924, 0 of 126; 1928 to 2016, None. The St. Louis row is bold `blue` on a `mist` band 28 px high from x = -8 to 330.

## Title, subtitle, notes (use `slipstream.finish`)

Title, two lines: "At the 1904 St. Louis Olympics, Americans faced" / "no foreign opponent in 43 of 95 events"

Subtitle, two lines: "Who was in the field: American and foreign share of the athletes in every event, grouped by sport." / "Beside each sport: how many of its events had only American athletes."

Notes, four lines above the standard source line: "Athletes are counted once per event, by the nation recorded in the data. The 1906 Games and Art Competitions are left out." / "An American win means most of the gold medallists were American: the gymnastics team gold (five Americans, one Austrian) counts, the fencing team foil gold (two Cubans, one American) does not." / "The host table covers Summer Games and stops at 2016 because nation codes are missing for many team entries after that." / "Early entry records are incomplete. Which 1904 contests count as Olympic, and some athletes' nationality, are disputed. Roque is a form of croquet."
