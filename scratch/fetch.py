from pyinaturalist import get_observation_histogram
import pandas as pd
import os
import duckdb

UK_PLACE_ID = 6857
QUALITY = "research"
BLUEBELL = 56132     # Hyacinthoides non-scripta
COMMON_FROG = 25591  # Rana temporaria
ORANGE_TIP = 51495   # Anthocharis cardamines
HAWTHORN = 51147     # Crataegus monogyna

SPECIES = [BLUEBELL, COMMON_FROG, ORANGE_TIP, HAWTHORN]
YEARS = range(2016,2027)

def fetch_counts(taxon_id, year):
    return get_observation_histogram(taxon_id=taxon_id, place_id=UK_PLACE_ID, quality_grade=QUALITY, 
                                     d1=f"{year}-01-01", d2=f"{year}-12-31", interval="day")

def save_counts(taxon_id, year):
    path = f"data/{taxon_id}_{year}.csv"
    if os.path.exists(path):
        print(f"{path} already exists.")
        return
    raw = fetch_counts(taxon_id, year)
    s = pd.Series(raw, name="count")
    s.index.name = "date"
    s.to_csv(path)

os.makedirs("data", exist_ok=True)

for taxon_id in SPECIES:
    for year in YEARS:
        save_counts(taxon_id, year)