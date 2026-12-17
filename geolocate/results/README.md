# Results: how far a clue search narrows a city (first run, 16 Dec 2026)

Map: Overture Maps release 2026-12-16.0. Ground truth: 527 pieces of public footage
from Kharkiv (374), Kyiv (108) and Mykolaiv (45) that Bellingcat and the Centre for
Information Resilience geolocated in 2022. Settings were fixed before the run
([`../README.md`](../README.md), "Evaluation, as planned"). Files: `narrowing.csv`
(planned measure, k = 1 to 4 clues), `all_clues.csv` (added after the run: every clue
at once), `coverage.csv` (how much of each city has any clue mapped near it),
`per_event.csv` (event ids, no coordinates).

Every figure here is an upper bound: the clues are the map features within 100 m of
the true point, as if a perfect analyst had named all of them and only them.

## 1. With every clue a perfect analyst could name

| City | Events | No mapped clue within 100 m | Median clues | Median sites left | One site | 10 or fewer | 100 or fewer |
|---|---|---|---|---|---|---|---|
| Kharkiv (555 km2) | 374 | 36 (10%) | 2 | 25.5 | 7% | 31% | 78% |
| Kyiv (1,343 km2) | 108 | 5 (5%) | 2 | 60 | 3% | 21% | 62% |
| Mykolaiv (252 km2) | 45 | 1 (2%) | 2 | 11 | 9% | 50% | 100% |

Physical and signed clues together; shares are of events with at least one clue.
With physical clues only (what looks the same whatever the signs say), Kharkiv falls
to 21% within 10 sites and Kyiv to 10%.

**Confirmed, for these three cities:** a clue search over open map data rarely places
footage on its own. Even with perfect clue-reading it left one site for 3 to 9% of
verified events and ten or fewer for a fifth to a half. It is a way to turn a city
into a short list to check on imagery, which is how Bellingcat's guide presents its
own tool, not a way to get coordinates.

The true location was inside a candidate site in every search (0 misses), as the
search radius guarantees; a miss would have been a bug.

## 2. More clues help, but few places have many

Planned measure (`narrowing.csv`), Kharkiv events, physical and signed clues:

| Clues named | Events with that many | Median sites | 10 or fewer |
|---|---|---|---|
| 1 | 338 | 79 | 10% |
| 2 | 263 | 57 | 3% |
| 3 | 163 | 23 | 13% |
| 4 | 106 | 10 | 56% |

Only 106 of 374 events (28%) had four different clue kinds mapped within 100 m.
Events with many clues are in dense central areas, so the rows are not the same
events and should not be read as a curve for one photo.

Footage locations behaved like the city at large: random cells in Kharkiv gave a
median of 47 sites with every clue (events: 25.5).

## 3. Where the map is thin, the search has little to work with

Share of the city (50 m cells) with any clue kind mapped within 100 m, and named
places per km2 (Overture confidence 0.5 or more):

| City | Share with a clue | Named places per km2 |
|---|---|---|
| Mykolaiv | 62% | 1.7 |
| Kyiv | 49% | 5.1 |
| Kharkiv | 49% | 3.0 |
| Gaza City | 47% | 4.8 |
| Khartoum | 26% | 0.9 |
| Nyala | 22% | 0.1 |
| El Fasher | 8% | 0.2 |

In El Fasher, 92% of the city has no railway, road of note, water, bridge, power line,
cemetery, pitch or named place mapped within 100 m. Where a clue is mapped there,
the search leaves few sites (median 4), but that is because almost nothing else is
mapped, not because the clue is distinctive. **Likely:** for footage from El Fasher or
Nyala, an analyst who correctly sees a clue that the map lacks will be sent to the
wrong places, and a clue search over open map data is close to useless there. This
was not tested against verified Sudanese footage; no geolocated event table for Sudan
was at hand.

Box sizes differ (El Fasher 108 km2, Kyiv 1,343 km2), and site counts grow with area,
so compare the coverage column across cities, not the site counts.

## Limits

- Upper bound: real analysts see part of 100 m, name fewer clues and sometimes wrong
  ones. A test with clues read from the footage itself is the next step.
- The map is from December 2026 and the footage from 2022. Destroyed, rebuilt and
  newly mapped features are wrong in both directions.
- Three Ukrainian cities, one archive of events, one map provider.

## 4. Second test, planned before running (17 Dec 2026): clues from the captions

The first test cannot miss, because its clues come from the map around the true
point. This one takes clues from what people wrote about the footage.

- **Events:** the same 527 (Kharkiv, Kyiv, Mykolaiv).
- **Clues:** each event's "brief description" in the CIR/Bellingcat table, read by
  `geolocate.textclues.parse` as committed with this plan: clue kinds from a fixed word
  list, plus names (a mall, a street, a numbered school). I read about a hundred of the
  470 captions while writing the word list, so the parser has seen part of the test.
- **Search:** the whole city box, 50 m cells, clues within 150 m (captions say "near"
  and "at", not "within 100 m"), every clue required. Second run: one clue may be
  missing (n − 1 of n, for two or more clues).
- **Measures:** share of events whose caption gives any clue; share where the true
  point falls inside a candidate site ("found"); for found events, median sites and
  share with 10 or fewer. Reported for kinds only, names only, and both.
- **Known leak:** captions were written by the people who placed the footage, so a
  street or shop name may come from the geolocation, not from what the footage shows.
  Names are reported apart for that reason; read the names rows as the best case for a
  sign or street name visible in the footage.

### Results of the second test (run 17 Dec 2026)

Files: `text_summary.csv`, `text_clues.csv` (event ids and counts, no coordinates or
captions), `TEXT_RUN.md`. All 527 events:

| Clues used | Events whose caption gives them | True spot inside a candidate | Median sites when found | Placed within 10 sites (of all 527) |
|---|---|---|---|---|
| Kinds only | 166 (31%) | 113 (68%) | 75 | 10 (2%) |
| Names only | 124 (24%) | 62 (50%) | 15 | 25 (5%) |
| Both | 221 (42%) | 121 (55%) | 57 | 32 (6%) |

By city, both: Kharkiv 148 captions with clues, 47% found, 23 events (6%) within 10
sites; Kyiv 50, 66%, 4 (4%); Mykolaiv 23, 83%, 5 (11%).

Allowing one clue to be missing (78 events with two or more clues): the true spot was
found for 54 instead of 28, but the median rose to 58 sites and only 6 were within 10.

Which caption clues were mapped within 150 m of the true point: government building
9 of 9, tram 7 of 7, university 16 of 20, school 31 of 45, shopping mall 9 of 14,
park 6 of 10, market 2 of 15, memorial or monument 1 of 5. Of 150 names read, 126
matched something on the map somewhere in the city.

**Confirmed, for these captions:** the clues people actually wrote place far fewer
events than the best case. 58% of captions give nothing to search; where they do, the
true spot is missed 45% of the time; 6% of all events end within 10 sites, against 31%
in Kharkiv in the first test. Names did most of the useful work.

**Likely:** markets miss because open map data lists few of them (about ten in all of
Kharkiv). Changes in the city since 2022, and captions describing what is in view
rather than within 150 m, explain some other misses; this was not checked case by case.

**Not shown:** how well clues read from the footage itself would do. Captions are a
sentence long and were written after placing the footage, so a street or shop name in
them may come from the geolocation rather than the image.
