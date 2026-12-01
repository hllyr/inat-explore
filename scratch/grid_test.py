import duckdb

con = duckdb.connect()
con.sql("INSTALL spatial")
con.sql("LOAD spatial")

#takes coordinates in GPS and transforms them to british national grid
#this is because one degree of longitude shrinks as you go north because lines of longitude get closer
#towards the pole. so a square drawn in degrees is a different size and shape depending on where it is
#easting and northing (British national grid) are meters so are consistent
con.sql("""
    WITH pts AS (
        SELECT ST_Transform(ST_Point(0.1218, 52.2053), 'EPSG:4326', 'EPSG:27700', always_xy := true) AS p
)
    SELECT ST_X(p) AS easting, ST_Y(p) AS northing
    FROM pts
""").show()

con.sql("""
    WITH step1 AS (
        SELECT ST_Transform(ST_Point(0.1218, 52.2053), 'EPSG:4326', 'EPSG:27700', always_xy := true) AS p
    ),
    
    step2 AS (
        SELECT ST_X(p) AS easting, ST_Y(p) AS northing 
        FROM step1)
    
    SELECT easting, northing,
    CAST(FLOOR(easting / 10000) * 10000 AS INTEGER) AS e10,
    CAST(FLOOR(northing / 10000) * 10000 AS INTEGER) AS n10,
    CAST(FLOOR(easting / 1000) * 1000 AS INTEGER) AS e1,
    CAST(FLOOR(northing / 1000) * 1000 AS INTEGER) AS n1
    FROM step2

""").show()

