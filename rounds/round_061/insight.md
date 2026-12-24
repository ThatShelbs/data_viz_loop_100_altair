## Headline

71% of US Olympic swimming champions won gold only in relays; for the rest of the world it is 33%

## Insight

From 1984 to 2016, 171 swimmers won Olympic gold for the United States. For 122 of them (71%), every gold came in a relay. Among the 156 champions from all other countries, 52 (33%) were relay-only. Track and field repeats the pattern at a lower level: 58% against 17%. Two things add up. The US won 73% of swimming relays but 35% of individual events, and each relay produced 6.7 champions on average, because swimmers who raced only in the heats also received gold.

## So what

"Olympic champion" describes two different achievements. In US swimming, it more often means belonging to the deepest squad than beating the world alone. Comparisons of champions between countries should separate the two.

## Evidence

Keys in `facts.json`: `swimming`, `track_and_field`, `australia_swimming`, `window`, `longer_windows`, `relay_only_with_earlier_individual_gold`, `us_swimming_by_sex_pct`.

## Caveats

- The count starts in 1984 because swimmers who raced only in the relay heats first received medals then. That rule is general knowledge; the dataset cannot show it. The data credit heats-only swimmers with gold in earlier years too, so earlier counts include people who were never awarded a medal.
- The choice of start year does not create the gap. US against other countries, from 1964: 71% against 31% in swimming, 54% against 19% in track and field. From 1896: 68% against 33% in swimming, 41% against 17% in track and field. The US track and field share does depend on the window. The swimming figures for both longer windows carry the heats-only error above.
- The count ends in 2016 because many athletes have a new id in the data from 2018, so their later golds cannot be linked, and later relay rows often lack a country. Two relay-only swimmers, Caeleb Dressel (US) and Emma McKeon (Australia), won individual gold in Tokyo. They were found by matching names by hand.
- No athlete counted as relay-only had won an individual gold before 1984.
- "Relay only" refers to gold. Some of these champions won individual silver or bronze.
- Athletes count once per sport. A country is the code on the gold-medal row; codes are not merged, and all non-US codes are pooled.
- Australia is also relay-heavy (69% of 42 champions), so the contrast is not the US against a uniform rest of the world.
- The explanation is arithmetic, not a causal estimate.

## Builds on

Nothing directly. It asks what kind of event made someone a champion, which no earlier round separates.
