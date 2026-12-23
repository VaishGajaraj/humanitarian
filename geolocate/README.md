# geolocate: where in this city could this footage have been shot?

This tool helps check where a public photo or video of an event was filmed (shelling
damage, fires, floods, demolitions). It matters because footage is often shared with a
false or missing location, and checking it by hand is slow.

How it works. An analyst names what they can see in the footage (a tram line, a river, a
bridge, a petrol station, a place of worship) and picks an area. The tool returns every
place in that area where those things occur together, using map data from
[Overture Maps](https://overturemaps.org/) (a free, open world map dataset).
It also says how many candidate sites there are, which tells the analyst whether the clues
are enough.

This is the manual method that Bellingcat (an open-source investigations group), the
Centre for Information Resilience and others already use, made offline, scriptable and
measurable. Earlier tools and how this one differs:
[`../research/2026-12-16-photo-geolocation-survey.md`](../research/2026-12-16-photo-geolocation-survey.md).

## Plainly, what it can be used for

Placing a photo is dual use. The same search that confirms where a strike on a school
was filmed can place any outdoor photo, including one a private person posted. Locating
footage is routine military and police intelligence work too. This repository builds it
for verifying public footage of events, publishes it openly, and leaves out the parts
that make misuse easy:

- no face, person or vehicle matching, and nothing that reads people's social media;
- no bulk mode that runs over collections of other people's photos;
- tests and examples use public footage that reputable groups have already geolocated.

If you use it, check the result against imagery yourself. A candidate list is a lead,
not a location.

## Use

```bash
pip install -e geolocate            # needs network access to Overture's S3 bucket
geolocate kinds                     # list clue kinds
geolocate parse "Damage at the tram depot next to School No. 12"   # clues from a caption
geolocate search --bbox WEST,SOUTH,EAST,NORTH --clue tram --name "School No. 12" \
    --radius 150 --min-match 1 --out sites.csv
geolocate check --bbox WEST,SOUTH,EAST,NORTH --at LON,LAT --clue tram --name "School No. 12"
```

- `--radius` is how far from the scene each clue may be (default 100 m).
- The area is cut into 50 m cells; touching candidate cells count as one site.
- `--name` is a name read in the footage (a shop sign, a street sign, a numbered school),
  matched to map names in Cyrillic or Latin letters. A bare number is only matched
  against places of the kind it was attached to.
- `--min-match` lets a place miss some clues, for a clue that was misread or is not on
  the map.
- `check` works the other way round, for verifying a claim: given a claimed spot, how far
  is each clue from it.

Map data is cached under `.cache/overture/`.

## Using the parts in other projects

Each part works on its own (`from geolocate import ...`):

- `OpenMap.fetch(west, south, east, north)`: Overture features for an area, by clue kind
  or by name, with `distance`, `kinds_near` and `search` on top. Use it to label event
  points with what is around them, or to check a claimed location.
- `parse(text)`: clue kinds and names from a written description (a caption, a report).
- `name_matches(query, name)`: does a Latin-letter name match a map name in Cyrillic.
- `ALL_KINDS`: the clue kinds and the Overture rule behind each, to extend.

Add `geolocate @ file:../geolocate` (or `pip install -e ../geolocate`) to depend on it.
It covers places and events only; it has nothing for finding people.

Clue kinds come in two groups (`src/geolocate/features.py`):

- **physical** ones that look the same whatever the signs say: railway, tram, major road,
  secondary road, water body, bridge, power line, substation, communication tower,
  cemetery, sports pitch, playground, garage rows, industrial land (park is physical too);
- **signed** ones a viewer usually knows from a sign or building type: petrol station,
  place of worship, school, hospital, pharmacy, supermarket, bank, hotel, shopping mall,
  station, monument, university, post office, market, government building, police
  station, museum, theatre.

Places with an Overture confidence score below 0.5 are left out.

## Evaluation, as planned (written before the first run)

Question: if an analyst correctly names k clues visible in a piece of footage, how many
places in the city would they still have to check?

- **Ground truth.** The Bellingcat / Centre for Information Resilience event table
  behind their Ukraine map (archived copy `events.csv` in
  [mauforonda/ukraine](https://github.com/mauforonda/ukraine), to 8 December 2022). Each
  row is public footage their volunteers geolocated. Kept: Ukraine; groups "Civilian
  Infrastructure Damage", "Bombing or Explosion", "Civilian Casualty"; town Kharkiv,
  Kyiv or Mykolaiv and inside that city's box; coordinates with 5 or more decimals; a
  coordinate pair used only once in the table (repeats may stand for an area).
- **Clues.** For each event, the clue kinds with a feature within 100 m of its point.
  This is what a perfect analyst could name, so the result is an upper bound (the best
  it could possibly do). Real analysts name fewer clues, sometimes wrong ones, and see
  only part of 100 m.
- **Search.** Whole city box, 50 m cells, clue radius 135.4 m (100 m plus half a cell
  diagonal, so the true cell always qualifies; any miss is a bug and is counted).
- **k.** 1 to 4; up to 10 random subsets of k per event (seed 2026). The event's score
  is the median candidate-site count over its subsets.
- **Two vocabularies.** Physical only, and physical plus signed.
- **Reported.** Per city, vocabulary and k: events, events with no clue within 100 m,
  median sites, share narrowed to 1 site, to 10 or fewer, to 100 or fewer.
- **Cities without events.** The same count from 300 cells drawn at random among
  cells with at least one clue near (seed fixed per city), in the Ukrainian cities (to
  compare with the events) and in Khartoum, El Fasher, Nyala and Gaza City. Also the
  share of each city with any clue within 100 m and the density of signed places.
- **Known limits, stated now.** The map is Overture's December 2026 release and the
  footage is from 2022, so destroyed or rebuilt features will be wrong in both
  directions. Overture's coverage differs a lot between countries, which is part of
  what this measures.

## Results (16 Dec 2026)

Full tables and limits: [`results/README.md`](results/README.md).

- With every clue a perfect analyst could name within 100 m (median two), the search
  left one candidate site for 7% of the Kharkiv events, 3% in Kyiv and 9% in Mykolaiv;
  ten or fewer for 31%, 21% and 50%. These are shares of the 485 events, out of 527, that
  had any clue mapped near them. The search gives a short list to check on imagery, not
  coordinates. With the eight clue kinds added later the shares within ten sites rise to
  38%, 28% and 71%. Rechecked 23 Dec with separate code: every number is the same.
- A "site" is a group of touching map cells, so a single site can be a whole road
  network. In that first run, 12 of the 30 one-site results covered more than 1 km2 (up
  to 91 km2). With the current clue kinds it is 5 of 54.
- One addition after the plan: `scripts/all_clues.py` (every clue at once), because
  the planned k = 1 to 4 rows drop events with fewer clues.
- Open map data is thin in Sudan: 8% of El Fasher, 22% of Nyala and 26% of Khartoum has
  any clue kind mapped within 100 m, against 49% of Kharkiv and Kyiv.

## Second test (17 Dec 2026): clues from what people wrote, not from the map

The first test cannot miss, because its clues come from the map around the true point.
The second reads clues from each event's caption in the same table (plan committed
before the run, [`results/README.md`](results/README.md) section 4).

- 58% of the 527 captions name nothing a map holds ("Aftermath of shelling in Kyiv").
- Where they do, the true spot was inside a candidate site 58% of the time. The rest
  of the time a clue was not mapped within 150 m of it (markets, memorials) or the
  name did not match. Allowing one clue to be missing raised that from 40% to 76% for
  captions with two or more clues.
- In all, 6.5% of the 527 events were placed within 10 candidate sites, against 37% in
  the best-case test (same 527 events, same clue kinds). Names (a mall, a street, a numbered school) did most
  of that work: median 13 sites when found, against 72 for kinds alone. (Rerun 19 Dec
  2026 with the search radius fixed; before: 55%, 36% to 69%, 6%, 15 and 75.)

## Third test (17 Dec 2026): clues read from street photos by an image model

`geolocate.imageclues` reads clue kinds and the likely country from a photo with an
open CLIP model (an AI model that scores how well a photo matches a text description;
optional extra: `pip install -e '.[image]'`). Tested on 110 street photos with known GPS
from OpenStreetView-5M, a public set of street photos (plan committed before the run,
[`results/README.md`](results/README.md) section 5):

- 4.5% of photos ended within ten candidate sites of a 12 km box, against 25.5% with
  the clues a perfect reader would name and 0% for guessed clues.
- Railways, water and industrial land were read far better than guessing. Shops,
  hotels, stations and other signed places were never right.
- StreetCLIP (a CLIP model trained to guess where street photos were taken) named the
  right country first for 46% of photos and in its top three for 75%, among 17
  countries. Always answering "Russia" would have been right for 35%.

```python
from geolocate import ClipReader, Calibration
reader = ClipReader("openai/clip-vit-large-patch14")
cal = Calibration.fit(reader.kind_scores(calibration_photos))
kinds = [cal.pick(row) for row in reader.kind_scores(photos)]   # kinds seen in each photo
```

## Fourth test: names read off signs (17 Dec 2026)

Plan: [`results/README.md`](results/README.md), section 6, pushed before the run. An open
text reader (Florence-2 base, MIT licence) read the same 110 photos, and each line it read
was looked up as a place or street name in the photo's 12 km box.

- 18 of 110 photos (16%) gave a line worth looking up, and none of those lines matched
  any name on the map. None of the 18 was a shop sign or street plate. They were
  dashcam overlays (date, speed, position), photo credits and copyright lines.
- So sign reading found nothing on these photos, and the test of whether it beats chance
  could not be judged (there was no photo where the two differed). Most of these photos
  were taken from moving cars, often outside towns; the reader may also have missed
  small signs. This is a limit of the test, not a verdict that signs do not help.
- The lookup works on real names: a shop or chain name taken from the map itself is
  found again in its box. The reader is shared (`hcommon.imagetext`) for any study
  with photos; the lookup is `geolocate.signs.sign_search`.

```python
from hcommon.imagetext import TextReader
from geolocate.signs import sign_search
lines = TextReader().read("photo.jpg")                    # text lines on the photo
hits = sign_search(tables, frame, grid, lines, radius=150) # sites near the named places
```

## Not built yet

- Sign reading on photos taken in town centres, where signs are common, and a sign-only
  reader (find the text first, then read it), since the general reader returned almost
  no sign text here.
- Sun and shadow checks (is the shadow direction right for the claimed place and time?).
