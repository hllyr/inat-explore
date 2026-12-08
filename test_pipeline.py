import duckdb
from pipeline import build_clean, build_coverage, build_species_info, build_square_effort


def make_raw():
    con = duckdb.connect()  # in-memory: gone when the test ends
    con.sql("""
        CREATE TABLE raw (
            catalogNumber BIGINT,
            species VARCHAR,
            kingdom VARCHAR,
            "class" VARCHAR,
            "order" VARCHAR,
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
            (1, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 52.2053, 0.1218, 50,   2024, 5, 1, 'alice'),
            (2, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    50,   2018, 5, 1, 'alice'),
            (3, NULL,              'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    50,   2023, 5, 1, 'bob'),
            (4, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    NULL, 2022, 5, 1, 'bob'),
            (5, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    1000, 2024, 5, 1, 'carol'),
            (6, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    1001, 2024, 5, 1, 'carol'),
            (7, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    5000, 2024, 5, 1, 'dave'),
            (8, 'Rana temporaria', 'Animalia', 'Amphibia', 'Anura', 51.2,    0.3,    5001, 2024, 5, 1, 'dave'),
            (9, 'Rana temporaria', 'Animalia', 'Amphibia', NULL,    51.2,    0.3,    50,   2024, 5, 1, 'erin')
    """)
    return con

def test_drops_old_and_unidentified():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT obs_id FROM clean ORDER BY obs_id").fetchall()
    assert result == [(1,), (4,), (5,), (6,), (7,), (8,), (9,)]


def test_accuracy_bands():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT obs_id, accuracy_band FROM clean ORDER BY obs_id").fetchall()
    assert result == [(1, '1km'), (4, 'unknown'), (5, '1km'), (6, '5km'), (7, '5km'), (8, 'over5km'), (9, '1km')]

def test_squares():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT e10, n10, e1, n1 FROM clean WHERE obs_id = 1").fetchall()
    assert result == [(540000, 250000, 545000, 258000)]

def test_taxonomy():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT kingdom, taxon_class, taxon_order FROM clean WHERE obs_id = 1").fetchall()
    assert result == [('Animalia', 'Amphibia', 'Anura')]

def test_unknown_order():
    con = make_raw()
    build_clean(con)
    result = con.sql("SELECT kingdom, taxon_class, taxon_order FROM clean WHERE obs_id = 9").fetchall()
    assert result == [('Animalia', 'Amphibia', 'unknown')]

def make_small_clean():
    con = duckdb.connect()  # in-memory database, empty
    con.sql("""
        CREATE TABLE clean AS
        SELECT * FROM (VALUES
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 540000, 250000, '1km',     'alice'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 540000, 250000, '1km',     'alice'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 540000, 250000, '1km',     'bob'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 540000, 250000, 'unknown', 'alice'),
            ('Turdus merula',      'Animalia', 'Aves', 'Passeriformes', 2024, 540000, 250000, '1km',     'alice'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2025, 540000, 250000, '1km',     'alice'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 550000, 250000, '1km',     'alice'),
            ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 2024, 560000, 250000, '1km',     NULL),
            ('Rana temporaria',    'Animalia', 'Amphibia', 'Anura',     2024, 540000, 250000, '1km',     'alice')
        ) AS t(species, kingdom, taxon_class, taxon_order,
               year, e10, n10, accuracy_band, observer)
    """)
    return con

def test_coverage_counts():
    con = make_small_clean()

    build_coverage(con)

    rows = con.sql("""
        SELECT species, year, e10, n10, accuracy_band, n_records, n_observers
        FROM coverage
        ORDER BY species, year, e10, accuracy_band
    """).fetchall()

    assert rows == [
        ('Erithacus rubecula', 2024, 540000, 250000, '1km',      3, 2),
        ('Erithacus rubecula', 2024, 540000, 250000, 'coverage', 4, 2),
        ('Erithacus rubecula', 2024, 540000, 250000, 'unknown',  1, 1),
        ('Erithacus rubecula', 2024, 550000, 250000, '1km',      1, 1),
        ('Erithacus rubecula', 2024, 550000, 250000, 'coverage', 1, 1),
        ('Erithacus rubecula', 2024, 560000, 250000, '1km',      1, 0),
        ('Erithacus rubecula', 2024, 560000, 250000, 'coverage', 1, 0),
        ('Erithacus rubecula', 2025, 540000, 250000, '1km',      1, 1),
        ('Erithacus rubecula', 2025, 540000, 250000, 'coverage', 1, 1),
        ('Rana temporaria',    2024, 540000, 250000, '1km',      1, 1),
        ('Rana temporaria',    2024, 540000, 250000, 'coverage', 1, 1),
        ('Turdus merula',      2024, 540000, 250000, '1km',      1, 1),
        ('Turdus merula',      2024, 540000, 250000, 'coverage', 1, 1),
    ]

def test_species_info():
    con = make_small_clean()

    build_species_info(con)

    rows = con.sql("""
        SELECT species, kingdom, taxon_class, taxon_order, n_records
        FROM species_info
        ORDER BY species
    """).fetchall()

    assert rows == [
        ('Erithacus rubecula', 'Animalia', 'Aves', 'Passeriformes', 7),
        ('Rana temporaria',    'Animalia', 'Amphibia', 'Anura', 1),
        ('Turdus merula',      'Animalia', 'Aves', 'Passeriformes', 1),
    ]

def test_square_effort_observer_counted_once_overall():
    con = make_small_clean()

    build_square_effort(con)

    rows = con.sql("""
        SELECT kingdom, taxon_class, n_all, n_observers_all, n_species_all
        FROM square_effort
        WHERE year = 2024 AND e10 = 540000 AND n10 = 250000
          AND accuracy_band = '1km'
          AND taxon_order IS NULL
          AND (kingdom IS NULL OR taxon_class IS NOT NULL)
        ORDER BY taxon_class NULLS FIRST
    """).fetchall()

    assert rows == [
        (None,       None,       5, 2, 3),   # level 1: alice and bob, alice counted once
        ('Animalia', 'Amphibia', 1, 1, 1),   # alice's frog
        ('Animalia', 'Aves',     4, 2, 2),   # alice and bob's birds
    ]

def test_square_effort_coverage_counts_observer_once():
    con = make_small_clean()

    build_square_effort(con)

    rows = con.sql("""
        SELECT accuracy_band, n_all, n_observers_all
        FROM square_effort
        WHERE year = 2024 AND e10 = 540000 AND n10 = 250000
          AND kingdom IS NULL
        ORDER BY accuracy_band
    """).fetchall()

    assert rows == [
        ('1km',      5, 2),   # alice and bob
        ('coverage', 6, 2),   # alice counted once across both bands
        ('unknown',  1, 1),   # alice
    ]
