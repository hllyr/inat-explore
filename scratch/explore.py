import duckdb

FILE = "gbif-uk/initial_test_data.csv"

con = duckdb.connect("gbif-uk/inat.duckdb")

con.sql(f"""
    CREATE TABLE IF NOT EXISTS raw AS
    SELECT * FROM read_csv('{FILE}', delim='\t', quote='')
""")

con.sql(f"DESCRIBE SELECT * FROM read_csv('{FILE}', delim='\t', quote='')").show()

# # duckdb.sql(f"""
# #     SELECT species, decimalLatitude, decimalLongitude, coordinateUncertaintyInMeters, eventDate
# #     FROM read_csv('{FILE}', delim='\t', quote='')
# #     LIMIT 10
# # """).show()

# # duckdb.sql(f"""
# #     SELECT species, decimalLatitude, decimalLongitude, coordinateUncertaintyInMeters, eventDate
# #     FROM read_csv('{FILE}', delim='\t', quote='')
# #     ORDER BY eventDate DESC
# #     LIMIT 10
# # """).show()

# # duckdb.sql(f"""
# #     SELECT datasetKey, COUNT(*) AS n FROM read_csv('{FILE}', delim='\t', quote='') GROUP BY datasetKey
# # """).show()

# # con.sql("""
# #     SELECT year, COUNT(*) AS n 
# #     FROM raw
# #     GROUP BY year
# #     ORDER BY year DESC
# # """).show()

# con.sql("""
#     SELECT 
#         CASE
#             WHEN coordinateUncertaintyInMeters IS NULL THEN 'NULL'
#             WHEN coordinateUncertaintyInMeters <= 1000 THEN '≤1 km'
#             WHEN coordinateUncertaintyInMeters <= 5000 THEN '1<x≤5 km'
#             ELSE '>5 km'
#         END AS band,
#         COUNT(*) AS n
#     FROM raw
#     WHERE year >= 2019
#     GROUP BY band
#     ORDER BY MIN(coordinateUncertaintyInMeters)
# """).show()

# con.sql("""
#     SELECT taxonRANK, COUNT(*) AS n
#     FROM raw
#     WHERE species IS NULL
#     GROUP BY taxonRank
#     ORDER BY n
# """).show()

# con.sql("""
#     SELECT COUNT(*) AS n
#     FROM raw
#     WHERE decimalLatitude BETWEEN 51.150 AND 52.240
#     AND decimalLongitude BETWEEN 0.205 AND 0.345
#     GROUP BY recordedBy
#     ORDER BY n DESC
# """).show()

# PLACES = {
#     "Cambridge": (52.205, 0.119),
#     "Tonbridge": (51.195, 0.275),
#     "Benenden": (51.064, 0.578),
# }
# DLAT, DLON = 0.045, 0.07   # box half-widths, about 5 km each way

# BOX = """
#     decimalLatitude BETWEEN ? AND ?
#     AND decimalLongitude BETWEEN ? AND ?
#     AND year >= 2019
# """

# MAY = "month = 5 AND day BETWEEN 11 AND 17"

# summary_sql = f"""
#     SELECT
#         COUNT(*) AS n,
#         COUNT(DISTINCT species) AS species,
#         COUNT(*) FILTER (WHERE {MAY}) AS may_n,
#         COUNT(DISTINCT species) FILTER (WHERE {MAY}) AS may_species,
#         COUNT(*) FILTER (WHERE {MAY} AND coordinateUncertaintyInMeters <= 1000) AS may_n_1km,
#         COUNT(DISTINCT species) FILTER (WHERE {MAY} AND coordinateUncertaintyInMeters <= 1000) AS may_species_1km
#     FROM raw
#     WHERE {BOX}
# """

# year_sql = f"""
#     SELECT year, COUNT(*) AS n, COUNT(DISTINCT species) AS species
#     FROM raw
#     WHERE {BOX}
#     GROUP BY year
#     ORDER BY year
# """

# for name, (lat, lon) in PLACES.items():
#     params = [lat - DLAT, lat + DLAT, lon - DLON, lon + DLON]
#     print(name)
#     con.sql(summary_sql, params=params).show()
#     con.sql(year_sql, params=params).show()


# con.sql("""
#     SELECT year, COUNT(*) AS n
#     FROM raw
#     WHERE decimalLatitude BETWEEN 51.150 AND 51.240
#       AND decimalLongitude BETWEEN 0.205 AND 0.345
#     GROUP BY year
#     ORDER BY n DESC
#     LIMIT 10
# """).show()

# con.sql("""
#     SELECT
#         weekofyear(make_date(year, month, day)) AS week,
#         COUNT(*) FILTER (WHERE year = 2025) AS n_2025,
#         COUNT(*) FILTER (WHERE year = 2026) AS n_2026
#     FROM raw
#     WHERE year IN (2025, 2026) AND month IN (10, 11)
#     GROUP BY week
#     ORDER BY week
# """).show()

# con.sql("""
#     SELECT catalogNumber, occurrenceID FROM raw LIMIT 3
# """).show()

# # 1. Duplicates: if the two numbers match, every catalogNumber is unique
# con.sql("""
#     SELECT COUNT(*) AS total_rows,
#            COUNT(DISTINCT catalogNumber) AS unique_ids
#     FROM raw
# """).show()

# # 2. Missing date parts, 2019 onwards
# con.sql("""
#     SELECT COUNT(*) FILTER (WHERE month IS NULL) AS no_month,
#            COUNT(*) FILTER (WHERE day IS NULL)   AS no_day,
#            COUNT(*) AS rows_2019_on
#     FROM raw
#     WHERE year >= 2019
# """).show()

# # 3. Missing coordinates
# con.sql("""
#     SELECT COUNT(*) FILTER (WHERE decimalLatitude IS NULL)  AS no_lat,
#            COUNT(*) FILTER (WHERE decimalLongitude IS NULL) AS no_lon
#     FROM raw
# """).show()

con.sql("""
    SELECT COUNT(*) FILTER (WHERE year < 2019)        AS before_2019,
           COUNT(*) FILTER (WHERE species IS NULL)    AS no_species,
           COUNT(*) FILTER (WHERE year < 2019 OR species IS NULL) AS removed_total
    FROM raw
""").show()