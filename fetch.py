from pyinaturalist import get_observation_histogram
import pandas as pd
import os

os.makedirs("data", exist_ok=True)

UK_PLACE_ID = 6857
QUALITY = "research"
BLUEBELL = 56132

def fetch_counts(taxon_id, year):
    return get_observation_histogram(taxon_id=taxon_id, place_id=UK_PLACE_ID, quality_grade=QUALITY, 
                                     d1=f"{year}-01-01", d2=f"{year}-12-31", interval="day")

def save_counts(taxon_id, year):
    d = fetch_counts(taxon_id, year)
    s = pd.Series(d, name="count")
    s.index.name = "date"
    s.to_csv(f"data/{taxon_id}_{year}.csv")

save_counts(BLUEBELL, 2022)


