import duckdb

FILE = "gbif-uk/initial_test_data.csv"

def build_clean(con):
    
    con.sql("INSTALL spatial")
    con.sql("LOAD spatial")

    con.sql("""
    CREATE OR REPLACE TABLE clean AS
    WITH step1 AS (
        SELECT catalogNumber AS obs_id,
            species,
            COALESCE(kingdom, 'unknown') AS kingdom,
            COALESCE("class", 'unknown') AS taxon_class,
            COALESCE("order", 'unknown') AS taxon_order,
            decimalLatitude AS lat,
            decimalLongitude AS lon,
            coordinateUncertaintyInMeters AS uncertainty_m,
            MAKE_DATE(year, month, day) AS obs_date,
            year,
            recordedBy AS observer,
            ST_Transform(ST_Point(decimalLongitude, decimalLatitude),
                         'EPSG:4326', 'EPSG:27700', always_xy := true) AS p,
            CASE
                WHEN coordinateUncertaintyInMeters IS NULL THEN 'unknown'
                WHEN coordinateUncertaintyInMeters <= 1000 THEN '1km'
                WHEN coordinateUncertaintyInMeters <= 5000 THEN '5km'
                ELSE 'over5km'
            END AS accuracy_band
        FROM raw
        WHERE species IS NOT NULL
          AND year >= 2019
    ),
    step2 AS (
        SELECT *, ST_X(p) AS easting, ST_Y(p) AS northing
        FROM step1
    )
    SELECT * EXCLUDE (p),
        CAST(FLOOR(easting / 10000) * 10000 AS INTEGER) AS e10,
        CAST(FLOOR(northing / 10000) * 10000 AS INTEGER) AS n10,
        CAST(FLOOR(easting / 1000) * 1000 AS INTEGER) AS e1,
        CAST(FLOOR(northing / 1000) * 1000 AS INTEGER) AS n1
    FROM step2
    """)

def build_coverage(con):
    con.sql("""
    CREATE OR REPLACE TABLE coverage AS
        SELECT species, year, e10, n10, accuracy_band,
            COUNT(*) AS n_records,
            COUNT(DISTINCT observer) AS n_observers
        FROM clean
        GROUP BY species, year, e10, n10, accuracy_band
        UNION ALL
        -- combined = 1km + 5km + unknown counted together; over5km excluded
        SELECT species, year, e10, n10, 'combined' AS accuracy_band,
            COUNT(*) AS n_records,
            COUNT(DISTINCT observer) AS n_observers
        FROM clean
        WHERE accuracy_band IN ('1km', '5km', 'unknown')
        GROUP BY species, year, e10, n10
    """)

def build_species_info(con):
    con.sql("""
    CREATE OR REPLACE TABLE species_info AS
        SELECT species, kingdom, taxon_class, taxon_order,
            COUNT(*) AS n_records
        FROM clean
        GROUP BY species, kingdom, taxon_class, taxon_order
    """)

def build_square_effort(con):
    con.sql("""
    CREATE OR REPLACE TABLE square_effort AS
        SELECT year, e10, n10, accuracy_band,
            kingdom, taxon_class, taxon_order,
            COUNT(*) AS n_all,
            COUNT(DISTINCT observer) AS n_observers_all,
            COUNT(DISTINCT species) AS n_species_all
        FROM clean
        GROUP BY GROUPING SETS (
            (year, e10, n10, accuracy_band),
            (year, e10, n10, accuracy_band, kingdom),
            (year, e10, n10, accuracy_band, kingdom, taxon_class),
            (year, e10, n10, accuracy_band, kingdom, taxon_class, taxon_order)
        )
        UNION ALL
        -- combined = 1km + 5km + unknown counted together; over5km excluded
        SELECT year, e10, n10, 'combined' AS accuracy_band,
            kingdom, taxon_class, taxon_order,
            COUNT(*) AS n_all,
            COUNT(DISTINCT observer) AS n_observers_all,
            COUNT(DISTINCT species) AS n_species_all
        FROM clean
        WHERE accuracy_band IN ('1km', '5km', 'unknown')
        GROUP BY GROUPING SETS (
            (year, e10, n10),
            (year, e10, n10, kingdom),
            (year, e10, n10, kingdom, taxon_class),
            (year, e10, n10, kingdom, taxon_class, taxon_order)
        )
    """)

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

    con.sql("""
        SELECT COUNT(*) AS n_rows,
               COUNT(e10) AS n_with_square,
               MIN(easting), MAX(easting),
               MIN(northing), MAX(northing)
        FROM clean
    """).show()

    build_coverage(con)

    con.sql("""
        SELECT COUNT(*) AS n_rows,
               SUM(n_records) FILTER (WHERE accuracy_band <> 'combined') AS total_records,
               SUM(n_records) FILTER (WHERE accuracy_band = 'combined') AS coverage_records,
               SUM(n_records) FILTER (WHERE accuracy_band = 'combined')
                   = (SELECT COUNT(*) FROM clean WHERE accuracy_band IN ('1km', '5km', 'unknown')) AS coverage_match
        FROM coverage
        """).show()

    build_species_info(con)

    con.sql("""
        SELECT COUNT(*) AS n_rows,
               COUNT(DISTINCT species) AS n_species
        FROM species_info
    """).show()

    build_square_effort(con)

    con.sql("""
        SELECT COUNT(*) AS n_rows,
               SUM(n_all) FILTER (WHERE kingdom IS NULL AND accuracy_band <> 'combined') AS level1_total,
               (SELECT COUNT(*) FROM clean) AS clean_rows,
               SUM(n_all) FILTER (WHERE kingdom IS NULL AND accuracy_band <> 'combined')
                   = (SELECT COUNT(*) FROM clean) AS totals_match,
               SUM(n_all) FILTER (WHERE kingdom IS NULL AND accuracy_band = 'combined') AS coverage_total,
               SUM(n_all) FILTER (WHERE kingdom IS NULL AND accuracy_band = 'combined')
                   = (SELECT COUNT(*) FROM clean WHERE accuracy_band IN ('1km', '5km', 'unknown')) AS coverage_match
        FROM square_effort
    """).show()
