## Headline

By the sports it wins in, Cuba's closest Olympic match is Uzbekistan; 17 of 40 nations match across continents

## Insight

Take the 40 nations with at least 30 Summer medals in 1992-2016 and compare each one's mix of medals by sport with every other's. For 17 of them the most similar nation is on another continent. Cuba and Uzbekistan are each other's closest match, with 64% of their medal mix in common: boxing, judo and wrestling brought 63% of Cuba's medals and 91% of Uzbekistan's. Cuba's overlap with Jamaica is 17%. Denmark and New Zealand also pick each other (73%), through rowing and sailing. Geography still matters: if continents were irrelevant, about 25 of 40 matches would cross.

## So what

A nation looking for a model to copy, or a rival to watch, will often find it far from home. Sporting specialities travel without neighbors.

## Evidence

Keys in `facts.json`: `nations`, `closest_match_on_another_continent`, `crossing_links`, `crossing_links_mutual`, `expected_if_continents_shuffled`, `cuba_uzbekistan_overlap_pct`, `cuba_jamaica_overlap_pct`, `cuba_kazakhstan_overlap_pct`, `cuba_match_when_resampled_pct`, `boxing_judo_wrestling_pct`, `rowing_sailing_pct`, `medals`, `pairs`.

## Caveats

- Overlap is the sum over sports of the smaller of the two nations' medal shares. It compares sports, not events, and says nothing about why two nations are alike.
- Uzbekistan has only 33 medals. When every nation's medals are resampled, Uzbekistan stays Cuba's closest match 64% of the time and Kazakhstan takes its place 29% of the time, so the Central Asian link is firmer than the exact country.
- Medals are counted from athlete records, one per event, nation and medal colour, so two bronzes for one nation in one event count once. Totals differ slightly from the official table, and medals later stripped may be included (mostly Russian).
- Russia includes the 1992 Unified Team. Other codes are not merged.
- Continents follow the five Olympic associations: Turkey, Georgia and Azerbaijan count as Europe. Turkey and Iran are therefore a cross-continent pair.
- Ethiopia, Kenya and Jamaica all won only in track and field, a three-way tie at 100%. Ties go to the same continent, which keeps the 17 conservative.
- The window stops at 2016 because later team medals are incomplete in the athlete records.

## Builds on

Round 45 placed nations by how a medal is decided and set Jamaica beside Cuba. This round asks who each nation's nearest counterpart is, sport by sport, and whether it lives nearby.
