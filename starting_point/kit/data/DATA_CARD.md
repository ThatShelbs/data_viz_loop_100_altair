# Data card

One dataset, 1896-2026. Read this before touching the data; the caveats decide whether a claim is true.

## Source

`olympicAthletes` by Chester Ismay (moderndive), CC BY 4.0. It extends rgriff23's `Olympic_history` (1896-2016, scraped from sports-reference.com) with five editions from Olympedia (PyeongChang 2018 to Milano-Cortina 2026).

- Repository: `https://github.com/moderndive/olympicAthletes`, folder `data-raw/`
- Commit: `aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a` (2026-11-11), fetched 2026-12-23

| Raw file | SHA-256 |
|---|---|
| `athlete_events_through_2026.csv` | `b010d575cf3d3f2e2eb8b73b1a4fb833c0766a56fe66ab7b213dab73af6fdded` |
| `medal_table_summary.csv` | `a3deb5cbe400acfd06dbf0b9e36689c79765cafe6db1deacda313d72e307c5ac` |
| `edition_metadata.csv` | `e88aee31e035916872ec70821fd3a7ece35202260d820613c7040a22e5cb2731` |

Preparation (`src/prepare_data.py`): snake_case names, dtypes, empty strings as null. No row is filtered, imputed, de-duplicated or derived. Each table exists as CSV and Parquet with identical content; read the Parquet.

## `olympics`: 315,094 rows, one per athlete per event per Games

157,377 athletes, 235 NOCs, 69 sports, 1,270 event names, 31 Summer editions (1896-2024, including 1906) and 25 Winter (1924-2026).

| Column | Type | Non-null | Meaning |
|---|---|---|---|
| `id` | int | 100% | Athlete. Count athletes with distinct `id` |
| `name` | text | 100% | Full name |
| `sex` | text | 100% | `M` or `F` |
| `age` | int | 97.0% | Age at the Games, whole years, 10 to 97 |
| `height` | float | 74.2% | cm |
| `weight` | float | 72.4% | kg |
| `team` | text | 96.8% | Team name as entered: often the country, sometimes a club, boat or "Country-1" |
| `noc` | text | 96.8% | Three-letter National Olympic Committee code |
| `games` | text | 100% | For example `2016 Summer` |
| `year` | int | 100% | |
| `season` | text | 100% | `Summer` or `Winter` |
| `city` | text | 100% | Host city |
| `sport` | text | 100% | |
| `event` | text | 100% | |
| `medal` | text | 14.0% | `Gold`, `Silver`, `Bronze` or null (no medal) |

## `medal_table`: 1,929 rows, one per edition and medal-winning NOC

`edition_id, games, year, season, noc, country, gold, silver, bronze, total, notes`. One medal per event, IOC convention. NOCs that won nothing have no row.

## `editions`: 62 rows, one per edition

`edition_id, games, year, season, city, country, opening_ceremony, closing_ceremony, participants, nocs, medal_events, disciplines, notes, source`, plus four curated columns: `city_english, host_noc, lat, lon`. `participants` and `nocs` are Olympedia's own counts and differ a little from distinct counts in `olympics`.

## `reference/`: geography only, hand-built

- `noc.csv`: `noc, name, continent, iso_numeric, lat, lon, note` for the 235 NOCs plus `MIX`. `continent` follows the five Olympic associations, so Turkey, Israel, Cyprus and the Caucasus are Europe. `iso_numeric` is a zero-padded string (read it with `dtype=str`) and is the feature `id` in the basemap; it is blank for bodies with no single country today (URS, YUG, TCH, refugee and neutral teams). `lat`/`lon` are label points, approximate to about a degree.
- `hosts.csv`: the host columns, by `edition_id`. Milano-Cortina 2026 is placed at Milan.
- `world_110m.topo.json`: Natural Earth 110m countries (world-atlas 2.0.2, public domain), object `countries`. Of the 235 NOCs, 183 have a polygon at this scale; small islands do not, so map them as points. Modern borders: say so when mapping older Games.

Checks made: codes match the data exactly; ISO codes come from a standard list; label points fall inside their own country and hosts inside theirs, except two label points just offshore (Gambia, Indonesia).

## Caveats

- A row is not an athlete and not a medal. Count athletes with distinct `id`.
- Medals are per athlete: every member of a winning team has a medal row. For country medal counts use `medal_table` (one medal per event, IOC convention), never a raw count of the main table. Its totals include Art Competitions medals for 1912-1948 (Finland's 24 in 1948 include 4), so take those out before comparing it with sport entries.
- Height and weight are sparse before about 1960 and again for 2020-2026 (Paris 2024 is roughly one third covered). Any body-size claim states its coverage, or stops where coverage collapses.
- Ages for 2018-2026 are approximated from date of birth.
- `team` and `noc` are both null in 10,094 rows, all in 2018-2026 (about 23% of those editions' rows). Any per-country count from the main table for 2018 onward must deal with them and say how. They are not random: about four in five are team, pair or relay entries and none carries a medal, so dropping them inflates medal rates. About 62% can be recovered from the same athlete's other rows; say so if you do it.
- 1,385 rows are exact duplicates of another row, almost all in Art Competitions and all before 2018. They are left in. De-duplicate when counting entries, and say so.
- `id` runs 1 to 157,377 with no gaps. Athletes first seen in 2018-2026 are ids 135,572 and up; 2,754 ids span the 2016/2018 seam. Before any career-span claim that crosses the seam, allow for returning athletes who got a new id: at least 1,000 did, often under a shorter form of their name ("Dawn Michelle Staley" became "Dawn Staley"). Counts of careers, debuts or returning medallists across the seam are therefore wrong unless you match on name, sex, sport and birth year, and say so.
- Sport names are continuous across the 2016/2018 seam, but event names are not: no 2018-2026 event string matches a pre-2018 one ("Alpine Skiing Men's Downhill" became "Alpine Skiing Downhill, Men"). A per-event series that crosses the seam needs an explicit mapping, stated in the chart.
- NOC codes change with history (URS/EUN/RUS/ROC, GER/FRG/GDR/EUA, TCH, YUG, ANZ and others). Never merge silently; say what was merged in the subtitle or footnote.
- 1906 is the Intercalated Games. Summer and Winter shared a year until 1992. Tokyo 2020 is coded 2020. 1916, 1940 and 1944 were cancelled and exist only in `editions`.
- `editions` has 62 rows: 56 Games with athletes, five cancelled editions, and the 1956 Stockholm equestrian events as their own row. Its key is `edition_id`; `games` is not unique ("1956 Summer" appears twice). `medal_table` likewise has 57 edition ids, and a `MIX` code for mixed-nation teams that never appears in the main table.
- Art Competitions (1912-1948) appear as a sport.
- `city` is mostly the local-language Latin form ("Athina", "Roma", "Moskva"), but not always ("Mexico City", "Munich", "Montreal"), and `editions` spells some hosts differently ("Ciudad de México", "München"). Join the main table to `editions` on `games` plus a check on 1956, never on `city`.
- NOC codes seen in this data that need care: Russia is URS 1952-1988, EUN 1992, RUS 1994-2016, mostly ROC (some RUS) in 2018, ROC 2020-2022 and AIN 2024-2026. The united German team of 1956-1964 is coded GER, not EUA. Lebanon is LIB before 2018 and LBN after. Refugee teams are ROT in 2016 and EOR after. Singapore is SGP. SCG covers 1996-2006.
- `age` for Art Competitions reaches 97; exclude that sport from claims about athletes' ages, or say it is included.
