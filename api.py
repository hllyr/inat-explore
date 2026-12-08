import duckdb
from fastapi import FastAPI, HTTPException

DB_PATH = "gbif-uk/inat.duckdb"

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