DOI: https://doi.org/10.15468/dl.h6xqpu

6857 United Kingdom

56132 Hyacinthoides non-scripta species
25591 Rana temporaria species
51495 Anthocharis cardamines species
51147 Crataegus monogyna species

Daily histogram: runs from first to last sighting in the date range, with zeros in between; days outside it aren't returned."

# iNaturalist exploration – notes

## Setup
- Every new terminal: `cd inat-explore` then `source .venv/bin/activate`
  (no `(.venv)` in the prompt → "No module named pyinaturalist")
- Run scripts from `inat-explore`, not from `data/`

## IDs
- UK place: 6857
- Bluebell (Hyacinthoides non-scripta): 56132
- Common frog (Rana temporaria): 25591
- Orange-tip (Anthocharis cardamines): 51495
- Hawthorn (Crataegus monogyna): 51147

## API findings
- `get_observation_histogram` with `interval="day"` returns nothing if you
  use `year=`; use `d1`/`d2` dates instead
- Daily histogram runs from the first to the last sighting in the date
  range, with zeros for the days in between. Days outside that span
  aren't returned
- Check: bluebell 2021 daily total = 892 = sum of monthly counts

## Data
- fetch.py saves one CSV per species-year: `data/{taxon_id}_{year}.csv`,
  columns `date,count`. Years 2016–2026
- Cache: existing files are skipped, so a second run makes no requests

## Known issues / traps
- Median timing must be WEIGHTED by count: each day counts as many
  times as it had sightings. Plain `.median()` on dates or counts is wrong
- Missing days = zero sightings; they don't affect the weighted median
- Cache trusts any existing file: a failed or empty fetch would be saved
  and skipped forever. Needs a check or tests later
- Observer numbers grow each year; need total UK obs per year to correct
- 2020 lockdown spike: note it, don't "fix" it

## Verdicts
- Bluebell: early pass (2021: ~890 records, clear Apr–May peak)
- Frog / orange-tip / hawthorn: not checked yet

## "That's interesting" log
-

## GBIF UK DOWNLOAD
- 6.5 million rows, iNaturalist research grade, UK. Folder gbif-uk/ (git-ignored)
- DOI: <copy from the GBIF download page>
- read with: read_csv(FILE, delim='\t', quote='')
- use DuckDB, not pandas, for the full file (8 GB RAM)

THINGS I NOTICED
- eventDate is text with mixed formats (date only, date+time).
  use the year/month/day columns, or the first 10 characters as a date
- coordinateUncertaintyInMeters ranges from ~5 m to 1000+ m, sometimes NULL
- obscured records are placed randomly within ~20 km, so they look precise but aren't
- seed head/leaves are counted, bluebell record in July doesn't mean bluebells are flowering, iNaturalist has optional annotations for flowering/fruiting, could be worth looking into
- newest record in download: 2026-11-16 (downloaded 27 Nov), so about 11 days behind
- recent weeks are incomplete (records still reaching research grade)
- 2026 counts are not comparable to full years

DECISIONS
- keep everything for now. never edit raw; filters go in a "clean" step
  so they can be added later
- measure before deciding: % of records with uncertainty NULL / <=1 km / <=5 km
- accuracy rule may differ per feature (coverage vs near me)

## Phase 0 checks (28 Nov)

- 6.47M rows, all research grade. ✓
- 97% of records are from 2019+. App starts at 2019.
- Records grow every year (more users), so raw counts mislead.
- Accuracy: 75% within 1 km, 19% unknown (NULL), 6% worse.
- Hidden rare-species records have ~26 km uncertainty (160k rows).
- 1.6% not identified to species. Dropped.

Rules:
- Near me: within 1 km only.
- Coverage: within 5 km, plus unknown.

## Three places (2019+, 10 km box)
- Cambridge: 36k records, 426 species in mid-May. Fine.
- Tonbridge: 4.8k records, 159 species in mid-May. Fine.
- Benenden: 908 records, 13 species in mid-May. Too thin.
- Rural "near me" must widen the radius or the dates.
- 1 km rule keeps most local data.
- Verdict: go.

## GBIF lag (#6)
- Newest record: 16 Nov. Nothing from the last 12 days.
- Last full week: 22% below the same week in 2025.
- Recent sightings need the iNaturalist API. ✓ (as planned)
- Mark 2026 as incomplete in the app.

## Observation ID
- catalogNumber = iNaturalist observation ID (checked 3 on the website).
- Use it to remove duplicates against the API in January.

No duplicate IDs: every catalogNumber is unique, so no dedupe step is needed.
No missing months, days or coordinates, so every row gets a full date and a map position.

Clean step removes 287,691 rows (4.4%): 189,606 from before 2019 and 101,088 with no species (3,003 break both rules). 6,186,119 rows are left.

Squares use the British National Grid (EPSG:27700): metres east and north of an origin off Scilly.
Square label = bottom-left corner in metres: FLOOR(x / size) * size. Round down, never to the nearest.
clean stores the 1 km and 10 km corners. Other sizes can be worked out from the 1 km one later.

COALESCE(a, b): first value that isn't NULL. Used to turn missing groups into 'unknown'.
Distinct counts can't be added up across groups. The same person can be in several groups.
GROUPING SETS: several GROUP BYs in one query. NULL in a group column = "total for all".
So missing groups must be 'unknown', not NULL, or totals and missing values look the same.
JOIN copies a row once per match. A lookup table needs exactly one row per key. Check with COUNT(*) vs COUNT(DISTINCT key).