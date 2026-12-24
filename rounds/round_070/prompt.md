Build one Altair chart with the shared Slipstream theme from `data/olympics.parquet`: a 12 by 12 from-to matrix of boxing weight classes, one dot per returning boxer, forming a staircase along the diagonal.

**Data.** Keep sport "Boxing", sex M, years 1952 to 2016, and drop exact duplicate rows. The class is the event name without the prefix "Boxing Men's ". Number the classes 0 to 11 from light to heavy: Light-Flyweight, Flyweight, Bantamweight, Featherweight, Lightweight, Light-Welterweight, Welterweight, Light-Middleweight, Middleweight, Light-Heavyweight, Heavyweight, Super-Heavyweight. Median recorded weight per class over all these rows: 48, 51, 54, 57, 60, 64, 67, 71, 75, 81, 91, 98 kg. Sort by id and year and pair each appearance with the same id's next appearance; each pair is one return. Leave out a pair if the earlier class was not held at the later Games, or if the earlier class is Heavyweight before 1984 and the later Games is 1984 or after (17 pairs in all). This leaves 700 returns by 621 boxers. Compare class numbers: 279 up, 394 same, 27 down. Share of changes that went up = 279 / 306 = 91%. A medal is any non-null medal: at the later Games 20% of those who moved up and 21% of those who stayed; at the earlier Games 19% and 26%.

**Form.** One square panel, 960 by 960 px, x and y both linear from 0 to 12 with no axes. Column i spans i to i+1 and is the class at the earlier Games; row j spans j to j+1, bottom to top, and is the class at the next Games.

**Marks, back to front.**
1. Cells: a rectangle with a 1 px mist outline for every cell where row minus column is between -1 and 4. No other cells are drawn. Diagonal cells (same class) are filled mist, the rest white.
2. Dots: circles of size 50, fully opaque, one per return, in a block centred on its cell's centre. With n dots, the block is ceil(square root of n) dots wide, at most 7, filled left to right and top to bottom, spacing 0.128 units both ways. Colour: moved up = blue, same = slate, moved down = ink. No legend.

**Class labels.** Rows: class name right-aligned at x = -0.15, y = row + 0.6, semi-bold 13 px ink; under it at row + 0.36 the median weight such as "48 kg", 12 px slate. Columns: class name centred under each column, semi-bold 11 px ink, first line at y = -0.2; hyphenated names break after the hyphen, second line at y = -0.43. Axis captions, 13 px slate, right-aligned: "Class at his next Games" at (-0.15, 12.25) and "Class at his earlier Games" at (12, -0.8).

**Annotations**, left-aligned, vertically centred on the given point. In the empty upper left, at x = 0.35:
- y 11.35, bold 26 px blue: "279 moved up"
- y 10.85, 14 px slate: "Blue dots, above the shaded squares"
- y 10.15, bold 15 px ink: "They won medals as often as those who stayed"
- 14 px slate at y 9.8, 9.5, 9.15 and 8.85: "Medal next time: 20% of those who moved up," / "21% of those who stayed." / "Medal the time before: 19% of those who moved up," / "26% of those who stayed."

In the empty lower right, at x = 7:
- y 4.6, bold 22 px slate: "394 stayed"; y 4.2, 14 px slate: "Shaded squares: same class both times"
- y 3.5, bold 22 px ink: "27 moved down"; y 3.1, 14 px slate: "Black dots, below the shaded squares"

**Title**, two lines: "When Olympic boxers come back in a new weight class," / "91% of the time it is a heavier one".
**Subtitle**, two lines: "Men's Olympic boxing, 1952-2016. One dot is one return: read across for the class a boxer fought in," / "and up for the class he fought in at his next Games. Classes run from lightest to heaviest."
**Footnote**, three lines above the standard source line: "700 returns by 621 boxers; one who fought at three Games counts twice. Weights are the median recorded for each class." / "Stops at 2016 because many returning athletes have a new id in the data from 2018." / "Left out: 17 returns where the boxer's old class was no longer held, or was split in 1984 (heavyweight)."
Title, subtitle, footnote and source are added with the shared finish helper and saved with the shared save helper.
