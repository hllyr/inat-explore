# inat-explore

A map of UK wildlife sightings from 6 million iNaturalist records, corrected for where people actually look.

**Status: in progress.** The data pipeline and first API endpoint work; the coverage endpoint, map and deployment are next.

## Aim

Show the distribution of species across the country's climates/habitats, and explore the data by visualising it, including whether distribution may be changing over years. Also, show what's out near me and when, according to past sightings in a similar location at a similar time.

Planned features: species coverage year by year, "what's out near me this week", and recent sightings. 

## Corrections

A sighting count reflects the people recording as much as the wildlife:
 
- **How many people record there.** Cities and popular spots have far more recorders than remote areas, and iNaturalist itself grew about 47x between 2017 and 2026.
- **What they like to record.** A square full of birdwatchers will appear rich in birds.
- **How keen individuals are.** Particularly keen individuals will skew that square's counts. 
 
To separate these from where species actually are, each 10 km square and year stores:
 
- **The species' own counts**: how many records and how many different observers. Counting observers means one keen recorder counts once.
- **Total recording effort**: records and observers for *all* species there. This shows how well-recorded the square is.
- **Effort within the species' class and order** (e.g. birds, perching birds). A species is compared with others that the same kind of recorder would notice.
 
The map can then show a species as a share of the recording in each square, not a raw total. Squares with too few recorders to give a reliable share are greyed out.

## How it works

`raw` (GBIF download, never edited) → `clean` (2019+, species level, grid squares) → summary tables → FastAPI → map

Built with Python, DuckDB, SQL, FastAPI and pytest.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py    # needs the GBIF download (tab-separated) saved as gbif-uk/initial_test_data.csv
pytest                # API tests need the built database
fastapi dev api.py
```