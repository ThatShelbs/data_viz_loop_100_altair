## Headline

Medallists were clearly taller than their rivals in 60 of 186 Olympic events; allow for nationality, and it is 40

## Insight

In 186 individual Summer events from 1960 to 2016, medallists averaged 1.05 cm taller than the other entrants. The gap is clear in 60 events and reversed in 11, all in gymnastics, weightlifting and wrestling. But taller nations also win more. Subtract how far each athlete's compatriots stand above or below their own fields, and the average edge falls 55%, to 0.47 cm. Clearly taller cases drop to 40: 21 events fall out and one, women's badminton singles, joins. Clearly shorter cases rise to 17. What survives is strongest in men's freestyle swimming: +6.9 cm at 50 m, down from +9.3 cm.

## So what

Comparing champions with the field overstates what height itself is worth. A coach picking on height would be partly picking a passport. In sprint swimming the edge remains; in 21 events it is no longer clear.

## Evidence

Keys in `facts.json`: `raw`, `adjusted`, `lost_clear_taller`, `gained_clear_taller`, `gained_clear_taller_events`, `shorter_events_by_sport_raw`, `gained_clear_shorter`, `lost_clear_shorter`, `average_gap_removed_pct`, `labelled_gap_raw_cm`, `labelled_gap_adjusted_cm`, `national_height_vs_field_men_cm`, `height_coverage_pct`, `expected_by_chance_each_side`, `one_row_per_athlete_raw`, `one_row_per_athlete_adjusted`.

## Caveats

- This describes a pattern; it does not prove that height or nationality causes medals. National height also reflects who each country selects, not only its population.
- "Clear" means a gap of more than 1.96 standard errors, with no correction for testing 186 events. Luck alone would put about 5 events on each side.
- Athletes who came back count once per Games. With one averaged row per athlete and event, 167 events qualify and the clear cases fall from 58 taller to 30, so the direction holds.
- Weight-class events are included; there height is compared among people of similar weight.
- Height is known for 95.5% of entries in individual events. The count stops at 2016 because height is sparse after that. Exact duplicate rows are removed.
- National teams are taken by code as entered; no codes are merged. The national figure leaves out the athlete's own rows.

## Builds on

Round 2 showed that height pays differently in two weight-class sports. This tests every individual event and asks how much of the edge is nationality.
