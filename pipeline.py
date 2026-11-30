import duckdb

FILE = "gbif-uk/initial_test_data.csv"

def build_clean(con):
    con.sql("""
    CREATE OR REPLACE TABLE clean AS 
    
    SELECT catalogNumber AS obs_id, 
        species, decimalLatitude AS lat, 
        decimalLongitude as lon, 
        coordinateUncertaintyInMeters AS uncertainty_m, 
        MAKE_DATE(year, month, day) AS obs_date, 
        year, 
        CASE
            WHEN coordinateUncertaintyInMeters IS NULL THEN 'unknown'
            WHEN coordinateUncertaintyInMeters <= 1000 THEN '1km,'
            WHEN coordinateUncertaintyInMeters <= 5000 THEN '5km'
            ELSE 'over5km'
        END AS accuracy_band
    FROM raw
    WHERE species IS NOT NULL
    AND year >= 2019
""").show()

if __name__ == "__main__":
    con = duckdb.connect("gbif-uk/inat.duckdb")
    con.sql(f"""
        CREATE TABLE IF NOT EXISTS raw AS
        SELECT * FROM read_csv('{FILE}', delim='\t', quote='')
    """)

    build_clean(con)

    con.sql("""
        SELECT accuracy_band, COUNT(*) AS n,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
        FROM clean
        GROUP BY accuracy_band
        ORDER BY n DESC
    """).show()