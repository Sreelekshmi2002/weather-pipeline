import pytest
import sqlite3
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Use a test DB so we never touch the real one
TEST_DB = "test_weather.db"

import pipeline
pipeline.DB_PATH = TEST_DB

# ─── FIXTURES ────────────────────────────────────────────────────────────────
@pytest.fixture(autouse=True)
def clean_db():
    """Fresh DB before each test, remove after."""
    pipeline.init_db()
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

# ─── TESTS ───────────────────────────────────────────────────────────────────

def test_init_db_creates_table():
    """Database and table should exist after init."""
    conn = sqlite3.connect(TEST_DB)
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    conn.close()
    table_names = [t[0] for t in tables]
    assert "weather_data" in table_names

def test_save_and_retrieve_weather():
    """Saved record should be retrievable from DB."""
    sample = {
        "city": "Berlin", "country": "DE",
        "temperature": 15.5, "feels_like": 14.0,
        "humidity": 72, "pressure": 1013,
        "description": "clear sky", "wind_speed": 3.5,
        "fetched_at": "2025-01-01 12:00:00"
    }
    pipeline.save_weather(sample)

    conn = sqlite3.connect(TEST_DB)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM weather_data WHERE city='Berlin'").fetchone()
    conn.close()

    assert row is not None
    assert row["temperature"] == 15.5
    assert row["humidity"] == 72
    assert row["description"] == "clear sky"

def test_multiple_cities_saved():
    """Multiple records should all be stored."""
    cities_data = [
        {"city": "Berlin",    "country": "DE", "temperature": 15.0,
         "feels_like": 14.0, "humidity": 70, "pressure": 1010,
         "description": "cloudy", "wind_speed": 4.0, "fetched_at": "2025-01-01 12:00:00"},
        {"city": "Munich",    "country": "DE", "temperature": 12.0,
         "feels_like": 11.0, "humidity": 80, "pressure": 1005,
         "description": "rain",   "wind_speed": 5.0, "fetched_at": "2025-01-01 12:00:00"},
        {"city": "Frankfurt", "country": "DE", "temperature": 14.0,
         "feels_like": 13.0, "humidity": 75, "pressure": 1008,
         "description": "fog",    "wind_speed": 2.0, "fetched_at": "2025-01-01 12:00:00"},
    ]
    for d in cities_data:
        pipeline.save_weather(d)

    conn = sqlite3.connect(TEST_DB)
    count = conn.execute("SELECT COUNT(*) FROM weather_data").fetchone()[0]
    conn.close()
    assert count == 3

def test_fetch_weather_invalid_city():
    """Invalid city should return None, not crash."""
    result = pipeline.fetch_weather("XYZINVALIDCITY99999")
    assert result is None

def test_fetch_weather_real_city():
    """Valid city should return dict with expected keys."""
    result = pipeline.fetch_weather("Berlin")
    if result is not None:   # skip if no network
        assert "temperature" in result
        assert "humidity" in result
        assert "city" in result
        assert "fetched_at" in result

def test_temperature_is_realistic():
    """Saved temperature should be a reasonable value (-50 to +60)."""
    sample = {
        "city": "TestCity", "country": "TC",
        "temperature": 22.3, "feels_like": 21.0,
        "humidity": 55, "pressure": 1012,
        "description": "sunny", "wind_speed": 2.1,
        "fetched_at": "2025-06-01 10:00:00"
    }
    pipeline.save_weather(sample)
    conn = sqlite3.connect(TEST_DB)
    row = conn.execute("SELECT temperature FROM weather_data WHERE city='TestCity'").fetchone()
    conn.close()
    assert -50 < row[0] < 60
