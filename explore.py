import duckdb

FILE = "gbif-uk/initial_test_data.csv"

con = duckdb.connect("gbif-uk/inat.duckdb")

con.sql(f"""
    CREATE TABLE IF NOT EXISTS raw AS
    SELECT * FROM read_csv('{FILE}', delim='\t', quote='')
""")

con.sql(f"DESCRIBE SELECT * FROM read_csv('{FILE}', delim='\t', quote='')").show()

# duckdb.sql(f"""
#     SELECT species, decimalLatitude, decimalLongitude, coordinateUncertaintyInMeters, eventDate
#     FROM read_csv('{FILE}', delim='\t', quote='')
#     LIMIT 10
# """).show()

# duckdb.sql(f"""
#     SELECT species, decimalLatitude, decimalLongitude, coordinateUncertaintyInMeters, eventDate
#     FROM read_csv('{FILE}', delim='\t', quote='')
#     ORDER BY eventDate DESC
#     LIMIT 10
# """).show()

# duckdb.sql(f"""
#     SELECT datasetKey, COUNT(*) AS n FROM read_csv('{FILE}', delim='\t', quote='') GROUP BY datasetKey
# """).show()

# con.sql("""
#     SELECT year, COUNT(*) AS n 
#     FROM raw
#     GROUP BY year
#     ORDER BY year DESC
# """).show()

con.sql("""
    SELECT 
        CASE
            WHEN coordinateUncertaintyInMeters IS NULL THEN 'NULL'
            WHEN coordinateUncertaintyInMeters <= 1000 THEN '≤1 km'
            WHEN coordinateUncertaintyInMeters <= 5000 THEN '1<x≤5 km'
            ELSE '>5 km'
        END AS band,
        COUNT(*) AS n
    FROM raw
    WHERE year >= 2019
    GROUP BY band
    ORDER BY MIN(coordinateUncertaintyInMeters)
""").show()

con.sql("""
    SELECT COUNT(*) AS n
    FROM raw
    WHERE 25000 < coordinateUncertaintyInMeters AND coordinateUncertaintyInMeters < 27000
""").show()