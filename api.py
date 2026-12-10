import duckdb
from fastapi import FastAPI, HTTPException

DB_PATH = "gbif-uk/inat.duckdb"
CHECK_SPECIES = """
    SELECT species 
    FROM species_info
    WHERE species = ?
"""
COVERAGE_SQL = """
    SELECT
        c.e10, c.n10,
        c.n_records, c.n_observers,
        s_all.n_all AS all_records,
        s_all.n_observers_all AS all_observers,
        s_class.n_all AS class_records,
        s_class.n_observers_all AS class_observers,
        s_order.n_all AS order_records,
        s_order.n_observers_all AS order_observers

    FROM coverage AS c

    --1. the species' group (one row per species)
    JOIN species_info AS sp
    ON c.species = sp.species

    --2. effort for ALL species in this square
    JOIN square_effort AS s_all
    ON  s_all.e10 = c.e10
    AND s_all.n10 = c.n10
    AND s_all.year = c.year
    AND s_all.accuracy_band = c.accuracy_band
    AND s_all.kingdom IS NULL

    --3. effort for the species' CLASS in this square
    JOIN square_effort AS s_class
    ON  s_class.e10 = c.e10
    AND s_class.n10 = c.n10
    AND s_class.year = c.year
    AND s_class.accuracy_band = c.accuracy_band
    AND s_class.kingdom = sp.kingdom
    AND s_class.taxon_class = sp.taxon_class
    AND s_class.taxon_order IS NULL

    --4. effort for the species' ORDER in this square
    JOIN square_effort AS s_order
    ON  s_order.e10 = c.e10
    AND s_order.n10 = c.n10
    AND s_order.year = c.year
    AND s_order.accuracy_band = c.accuracy_band
    AND s_order.kingdom = sp.kingdom
    AND s_order.taxon_class = sp.taxon_class
    AND s_order.taxon_order = sp.taxon_order

    WHERE c.species = ?
    AND c.year = ?
    AND c.accuracy_band = 'combined'

    ORDER BY c.n_records DESC
"""

app = FastAPI()

@app.get("/")
def home():
    return {"message": "hello from the wildlife map API"}

@app.get("/species/{name}")
def get_species(name: str):
    con = duckdb.connect(DB_PATH, read_only=True)
    row = con.execute(
        """
        SELECT species, kingdom, taxon_class, taxon_order, n_records
        FROM species_info
        WHERE species = ?
        """,
        [name],
    ).fetchone()
    con.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Species not found")

    return {
        "species": row[0],
        "kingdom": row[1],
        "taxon_class": row[2],
        "taxon_order": row[3],
        "n_records": row[4],
    }

@app.get("/coverage/{name}")
def get_coverage(name: str, year: int):

    con = duckdb.connect(DB_PATH, read_only=True)

    # check if species exists
    species_row = con.execute(CHECK_SPECIES,[name]).fetchone()
    if species_row is None:
        con.close()
        raise HTTPException(status_code=404, detail="Species not found")

    result = con.execute(COVERAGE_SQL,[name, year])
    names = [col[0] for col in result.description]
    rows = result.fetchall()
    con.close()
    
    squares = []
    for row in rows:
        squares.append(dict(zip(names, row)))

    return squares


