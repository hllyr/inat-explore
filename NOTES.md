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
