## Headline

US Olympians' weights cluster on round pounds, 34% at a multiple of ten; everyone else's cluster on round kilos

## Insight

Every weight in the Olympic record is stored in kilograms, but the American ones carry the marks of another unit. Of 7,284 US Olympians, 34% have a weight that is a multiple of 10 pounds once converted; a smooth spread of weights would put 22% there. Adding the fives, 67% sit on a multiple of 5 pounds, against 44% expected. The other 93,395 athletes show no pull to round pounds (22%, as expected) but a clear one to multiples of 5 kilos: 30%, against 20%. Canada shows both habits: after 1976, 27% on round pounds (22% expected) and 26% on round kilos (20% expected).

## So what

Bodies do not come in round numbers, so many listed weights look stated or rounded rather than read off a scale. Treat a single athlete's weight as good to a couple of kilos, and do not build a finding on differences smaller than that. Averages over many athletes are much safer.

## Evidence

Keys in `facts.json`: `usa_ten_lb`, `usa_five_lb_between`, `usa_any_five_lb`, `usa_five_kg`, `usa_pct_at_70_75_77_kg`, `grey_spikes_kg_to_lb`, `round_in_both_units_to_120kg`, `rest_five_kg`, `rest_ten_lb`, `canada_after_1976_ten_lb`, `canada_after_1976_five_kg`, `canada_to_1976_ten_lb`, `canada_to_1976_five_kg`, `usa_ten_lb_no_weight_classes`, `rest_five_kg_no_weight_classes`, `usa_ten_lb_debut_2000_2016`, `athletes_with_weight`, `coverage_pct`.

## Caveats

- The data does not say how a weight was obtained. Rounding is inferred from the pattern; it cannot be shown for any one athlete.
- Weight is known for 75% of athletes in 1896-2016. Coverage is thin before 1960. The series stops at 2016 because coverage falls after that.
- One weight per athlete, from the first Games where it is recorded, under the nation of that Games.
- "Expected" is the athletes' own distribution smoothed with a Gaussian of 3 kg. A bin counts as round if a multiple of 10 (or 5) pounds converts and rounds to it. Up to 120 kg, some bins are round in both units: 45, 50, 95 and 100 kg among the multiples of 10 pounds, and 70, 75 and 120 kg (155, 165 and 265 lb) among the other multiples of 5. The last three count in the 67% but not in the 34%; 70 and 75 kg are two of the three tallest US bars, so part of their height may be a kilo habit.
- Weight limits in combat sports and weightlifting create spikes of their own. Leaving those five sports out changes the shares to 35% and 30%.
- The rest of the world includes other nations that used pounds, Canada among them, so its kilo habit is if anything understated.
- The pattern is not only old: US athletes first weighed in 2000-2016 are at 32%.

## Builds on

Nothing directly. Rounds 2 and 7 used body size; this one tests how far a recorded weight can be trusted.
