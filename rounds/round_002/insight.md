## Headline
Summer Olympic hosts win 41% more medals at home, but they also make 50% more entries.

## The insight
Fifteen Summer hosts from 1952 to 2016, leaving out the boycotted Games, won 422 medals at the Games before their own and 596 at home. Entries grew faster, from 3,353 to 5,039, so the overall hit rate slipped from 12.6 to 11.8 medals per 100 entries. That is not because hosts got worse at what they already did. In events entered at both Games their hit rate rose, from 12.4 to 13.9. But they added 1,620 entries in other events, and those won only 7.5 per 100. Hosts differ: seven saw their hit rate fall, and five, led by China 2008 and Spain 1992, gained more from hit rate than from entries.

## So what
A host's medal jump should be read against its extra starts. Much of it comes with a bigger team, and the added events pay less than the familiar ones, so a medal count alone overstates how much better a host became.

## Evidence
Keys in `facts.json`:
- `medals_before`, `medals_home`, `medals_gain_pct`; `entries_before`, `entries_home`, `entries_gain_pct`
- `hit_rate_before`, `hit_rate_home`; `medals_from_entries` (+212), `medals_from_hit_rate` (-38)
- `same_events_hit_rate_before`, `same_events_hit_rate_home`, `added_event_entries`, `added_event_hit_rate`
- `host_by_host_from_entries` (+174) and `host_by_host_from_hit_rate` (0): the same split done host by host and summed
- `hosts_with_lower_hit_rate`, `hosts_gaining_more_from_hit_rate`, and `by_host` for all 17 Games
- `all_17_*`, `finland_1948_*`, `rough_check`

## Caveats
- The totals exclude Moscow 1980 and Los Angeles 1984, where rivals stayed away and the hit rate jumped (35 to 49, and 24 to 41). The result depends on that choice: with all 17 hosts, medals rise 51% (641 to 965), entries rise 43% (4,103 to 5,864) and the hit rate climbs from 15.6 to 16.5.
- The split is arithmetic, not proof of cause. The pooled slip also reflects that hosts with low hit rates added the most entries; host by host, the hit-rate effects cancel out.
- Events are matched by name, so a renamed event or a new weight class counts as another event. Without China, the same-events hit rate rose from 11.8 to 12.4. These figures use medals in the athlete table, which differ slightly from the medal table.
- An entry is an athlete in an individual event or a team in a team event, inferred from how many people share each event's gold. Medals come from the medal table, one per event.
- Art Competitions are left out of both entries and medals. This matters once: Finland's 24 medals in 1948 include 4 for art, so its baseline is 20.
- The baseline is the previous Games; for the United States in 1984 it is 1976. South Korea's baseline, 1984, was itself a boycotted Games. The series starts in 1952, the first host with a Games four years earlier after the war.
- Tokyo 2020 and Paris 2024 are excluded because 23% of rows lack a country. After a rough repair, the hit rate fell in Tokyo (14.5 to 12.8) and rose in Paris (9.5 to 14.5).
- West Germany (FRG) and the Soviet Union (URS) are not merged with any other team.

## Builds on
Nothing directly. Round 1 separated who qualifies from who wins in one sport; this applies the same distinction to a different question, the host's medal gain.
