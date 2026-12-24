# Recreation prompt

Build one Altair chart with the Slipstream theme: a horizontal ranked bar chart on the left and a small aligned table with a text note on the right. All of it sits in one layered chart 1,180 px wide and 600 px tall, positioned in pixels (x runs 0 to 1,180, y runs 0 at the top to 600), with both axes hidden.

## Data

Use the olympics table. Keep Summer rows, drop the sport Art Competitions and the year 1906. Keep one row per athlete (id) per year. The first name is the first word of the name after deleting anything in double quotes and anything in round brackets. Do not merge spellings.

For each Games count women, count men by first name, take the most common men's name and its count, and count how many men's names have more athletes than all women together.

For 1908 take the ten most common men's names and add one row, All women. Sort by count, descending, ties alphabetical. Expected: John 86, William 74, Charles 69, George 53, All women 44, James 38, Arthur 37, Thomas 37, Frederick 32, Joseph 31, Edward 30. There are 1,980 men.

## Bars

Rect marks. Every bar starts at x = 100, which is zero, and is 6.6 px long per athlete. Rows are 52 px apart, the first centred at y = 30, and bars are 36 px thick. Names above the women are solid blue, All women is solid pine, names below are blue at 30% opacity.

Row labels are right-aligned at x = 88, 15 px: bold ink for names above the women, bold pine 16 px for "All women", regular slate for names below. The count is printed 10 px past the end of each bar: bold 18 px blue above, bold 18 px pine for women, regular 15 px slate below.

Beside the women's bar, 42 px past its end, two 13 px lines centred on the row, 18 px apart: "Every woman, from every nation:" in ink, then "25 archers, 10 tennis players, 7 skaters, 2 in boats" in slate.

## Table

Bold 16 px ink heading at x = 770, y = 20: "Since 1920, no name has outnumbered the women".

Column heads, bold 13 px: "Women" in pine, right-aligned at x = 935, y = 76; "Top men's name" in blue, left-aligned at x = 960, y = 76; "Names above" and "all women" in ink on two lines, right-aligned at x = 1,170, y = 60 and 76. Below them a 1 px slate line at half opacity from x = 770 to 1,180 at y = 96.

Six rows, 38 px apart from y = 122, 14 px ink, Games name at x = 770:

- Paris 1900: 23, Louis 32, 4
- St. Louis 1904: 6, John 46, 20
- London 1908: 44, John 86, 4 (bold, on a mist band 34 px tall from x = 760 to 1,180)
- Stockholm 1912: 53, Karl 61, 2
- Antwerp 1920: 77, Charles 49, None
- Paris 2024: 5,211, Mohamed 40, None

## Note under the table

At x = 770. Bold 16 px ink at y = 400: "Two women have no first name here". Then 14 px slate at y = 426, 446 and 466: "The records list them only by title:", "Mrs. Norman Robertson and", "Mrs. C. Priestley Foster, both archers."

## Title block and footer

Use the finish helper.

Title, two lines: "At the 1908 Olympics, 86 men were named John." and "Only 44 competitors were women".

Subtitle, two lines: "Athletes at the London 1908 Games by first name: the 10 most common men's names, and all women together." and "William, Charles and George each outnumbered the women too. In all, 1,980 men competed."

Note, two lines: "Each athlete counts once. First names as recorded, so spellings such as Karl and Carl are counted separately, and men listed only by initials match no name." and "Britain supplied 54 of the 86 Johns and 39 of the 44 women. Table: Summer Games; no women competed in 1896, and the 1906 Games and Art Competitions are left out." The helper adds the standard data line.
