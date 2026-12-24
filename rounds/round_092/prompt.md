Build a rarefaction-curve chart in Altair with the Slipstream theme that asks how many different nations would hold a medal if each Games' medals were handed out in random order.

**Data.** Use `data/medal_table.parquet`. Keep season Summer, year 1952 or later. For each year sum `total` by `noc` (this adds the 1956 Stockholm equestrian medals to Melbourne). Call the medal counts of a Games c1, c2, ... and their sum N.

**Curve formula.** The expected number of different nations among n medals drawn without replacement is the sum over nations of 1 minus C(N - ci, n) / C(N, n), where the ratio is 0 if N - ci is below n. Use log-gamma for the binomials. Evaluate at n = 0, 6, 12, ... and at N itself.

**Curves.**
- Seoul 1988: 739 medals, 52 nations.
- Paris 2024: 1,044 medals, 92 nations.
- Paris 2024 with old borders: before the calculation, merge AIN, RUS, UKR, BLR, KAZ, UZB, GEO, ARM, AZE, KGZ, TJK, TKM, MDA, EST, LAT, LTU into one; SRB, CRO, SLO, BIH, KOS, MKD, MNE into one; CZE, SVK into one. Germany stays as it is. This gives 78 nations at 1,044 medals.
- Each of the nine Games from 1952 to 1984.

**Split at 739 medals.** Paris stands at 86.4 and Paris with old borders at 72.9. So +5.6 (92 minus 86.4) comes from extra medals, +13.5 from break-ups and +20.9 (72.9 minus 52) from wider spread. For the note, draw 739 Paris medals without replacement 4,000 times (numpy default_rng seed 92) and take the 2.5th and 97.5th percentiles of the number of nations: 82 and 90.

**Canvas and axes.** One layered plot, 1,240 wide by 640 tall. x is linear, domain 0 to 1,330, labels at 0, 200, 400, 600, 800 and 1,000 with thousands separators, no grid, title "Medals handed out, in random order" at the left. y is linear, domain 0 to 100, labels every 20, with a horizontal two-line title above the axis at top left: "Different nations" / "holding a medal". Draw the horizontal gridlines yourself in `mist`, at each y label, from x = 0 to 1,050 only, so the space at the right stays free for labels.

**Marks, back to front.**
1. Gridlines.
2. The nine 1952-1984 curves: `slate`, width 1.2, opacity 0.3.
3. Two thin dotted `slate` rules (width 1.2, dash 3-4): vertical at x = 739 from 0 to 52; horizontal at y = 86.4 from x = 739 to 1,044.
4. Paris with old borders: `blue`, width 2, dashed 7-4. Paris 2024: solid `blue`, width 4. Seoul 1988: solid `ink`, width 4.
5. Thick vertical segments: at x = 739 from 52 to 72.9, `slate`, width 6, opacity 0.55; at x = 739 from 72.9 to 86.4, `slate`, width 6, full opacity; at x = 1,044 from 86.4 to 92, `pine`, width 9.
6. Filled dots, size 130, at the ends of the Seoul (`ink`) and Paris (`blue`) curves.

**Text on the plot** (left-aligned, vertically centred, 13 px `slate` unless stated; positions in data units).
- "Paris 2024: 92 nations, 1,044 medals": bold 15 px `blue`, right-aligned at (1,044, 97.5).
- "Seoul 1988: 52 nations, 739 medals": bold 15 px `ink` at (755, 50.5).
- "+5.6": bold 22 px `pine` at (1,062, 90.8), then bold `pine` "from the extra" at (1,122, 91.8) and "305 medals" at (1,122, 88.9).
- "+13.5": bold 22 px `ink` at (755, 83), then bold `ink` "from three countries" at (827, 84.4) and "breaking up" at (827, 81.5).
- "+20.9": bold 22 px `ink` at (755, 65.5), then bold `ink` "from medals spreading" at (827, 66.9) and "to more of the world" at (827, 64).
- "2024 if the Soviet Union," / "Yugoslavia and Czechoslovakia" / "were still one team each" at x = 1,062, y = 79, 76.1 and 73.2.
- "Equal footing: 739 medals from each Games" at (751, 4).
- "Thin lines: the nine Games of 1952-1984" at (400, 28).

No legend.

**Title block and footer** (via the shared finish helper).
- Title, two lines: "305 extra medals explain only 6 of the 40 nations" / "added to the Summer Olympic medal table since 1988".
- Subtitle, two lines: "Imagine handing out each Games' medals in random order. Each curve shows how many different nations hold one so far, on average." / "Stop Paris 2024 at the 739 medals of Seoul 1988, and about 86 nations would still have one, not 52."
- Note, three lines: "The rise of 40 is net, and the three parts add up to it. In 95% of random draws of 739 Paris medals, 82 to 90 nations held one." / "One medal per event, as in the official table. Nations are the teams listed there: Paris includes the refugee team and the neutral athletes (counted with the Soviet Union in the dashed line)." / "East and West Germany were two teams in 1988 and are one in 2024; that loss is inside the wider-spread part."
- The standard data-source line follows the note.
