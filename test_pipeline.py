import duckdb
from pipeline import build_clean


def make_raw():
    con = duckdb.connect()  # in-memory: gone when the test ends
    con.sql("""
        CREATE TABLE raw (
            catalogNumber BIGINT,
            species VARCHAR,
            decimalLatitude DOUBLE,
            decimalLongitude DOUBLE,
            coordinateUncertaintyInMeters DOUBLE,
            year INTEGER,
            month INTEGER,
            day INTEGER,
            recordedBy VARCHAR
        )
    """)
    con.sql("""
        INSERT INTO raw VALUES
            (1, 'Rana temporaria', 52.2053, 0.1218, 50,   2024, 5, 1, 'alice'),
            (2, 'Rana temporaria', 51.2,    0.3,    50,   2018, 5, 1, 'alice'),
            (3, NULL,              51.2,    0.3,    50,   2023, 5, 1, 'bob'),
            (4, 'Rana temporaria', 51.2,    0.3,    NULL, 2022, 5, 1, 'bob'),
            (5, 'Rana temporaria', 51.2,    0.3,    1000, 2024, 5, 1, 'carol'),
            (6, 'Rana temporaria', 51.2,    0.3,    1001, 2024, 5, 1, 'carol'),
            (7, 'Rana temporaria', 51.2,    0.3,    5000, 2024, 5, 1, 'dave'),
            (8, 'Rana temporaria', 51.2,    0.3,    5001, 2024, 5, 1, 'dave')
    """)
    return con

def test_drops_old_and_unidentified():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT obs_id FROM clean ORDER BY obs_id").fetchall()
    assert result == [(1,), (4,), (5,), (6,), (7,), (8,)]


def test_accuracy_bands():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT obs_id, accuracy_band FROM clean ORDER BY obs_id").fetchall()
    assert result == [(1, '1km'), (4, 'unknown'), (5, '1km'), (6, '5km'), (7, '5km'), (8, 'over5km')]

def test_squares():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT e10, n10, e1, n1 FROM clean WHERE obs_id = 1").fetchall()
    assert result == [(540000, 250000, 545000, 258000)]