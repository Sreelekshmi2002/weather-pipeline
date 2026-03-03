import requests
import sqlite3
import os
import time
from datetime import datetime

# ─── CONFIG ───────────────────────────────────────────────────────────────────
API_KEY = os.environ.get("WEATHER_API_KEY", "693f02dd4fb37aa7402cc2428f6f350f")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
DB_PATH = "weather.db"

# Cities to track
CITIES = [
    "Berlin", "Munich", "Frankfurt", "Hamburg",
    "Mainz", "Cologne", "Stuttgart", "Bingen"
]

# ─── DATABASE ─────────────────────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS weather_data (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            city        TEXT NOT NULL,
            country     TEXT,
            temperature REAL,
            feels_like  REAL,
            humidity    INTEGER,
            pressure    INTEGER,
            description TEXT,
            wind_speed  REAL,
            fetched_at  TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database initialized: weather.db")

# ─── FETCH ────────────────────────────────────────────────────────────────────
def fetch_weather(city):
    """Fetch weather data for a single city from OpenWeatherMap API."""
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"   # Celsius
    }
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        return {
            "city":        data["name"],
            "country":     data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like":  data["main"]["feels_like"],
            "humidity":    data["main"]["humidity"],
            "pressure":    data["main"]["pressure"],
            "description": data["weather"][0]["description"],
            "wind_speed":  data["wind"]["speed"],
            "fetched_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    except requests.exceptions.HTTPError as e:
        print(f"  ❌ HTTP error for {city}: {e}")
        return None
    except requests.exceptions.ConnectionError:
        print(f"  ❌ Connection error for {city}")
        return None
    except Exception as e:
        print(f"  ❌ Unexpected error for {city}: {e}")
        return None

# ─── STORE ────────────────────────────────────────────────────────────────────
def save_weather(data):
    """Save weather record to SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        INSERT INTO weather_data
            (city, country, temperature, feels_like, humidity,
             pressure, description, wind_speed, fetched_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data["city"], data["country"], data["temperature"],
        data["feels_like"], data["humidity"], data["pressure"],
        data["description"], data["wind_speed"], data["fetched_at"]
    ))
    conn.commit()
    conn.close()

# ─── REPORT ───────────────────────────────────────────────────────────────────
def print_report():
    """Print a summary report of the latest data."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    print("\n" + "="*65)
    print(f"  🌍 WEATHER REPORT — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*65)
    print(f"  {'City':<14} {'Temp':>6} {'Feels':>7} {'Humidity':>9} {'Description'}")
    print("-"*65)

    rows = conn.execute('''
        SELECT * FROM weather_data
        WHERE fetched_at = (
            SELECT MAX(fetched_at) FROM weather_data AS w2
            WHERE w2.city = weather_data.city
        )
        ORDER BY temperature DESC
    ''').fetchall()

    for r in rows:
        print(f"  {r['city']:<14} {r['temperature']:>5.1f}°C {r['feels_like']:>5.1f}°C {r['humidity']:>7}%  {r['description']}")

    # Stats
    if rows:
        temps = [r["temperature"] for r in rows]
        print("-"*65)
        print(f"  🌡️  Hottest : {rows[0]['city']} ({rows[0]['temperature']:.1f}°C)")
        print(f"  🥶  Coldest : {rows[-1]['city']} ({rows[-1]['temperature']:.1f}°C)")
        print(f"  📊  Average : {sum(temps)/len(temps):.1f}°C")

    total = conn.execute('SELECT COUNT(*) FROM weather_data').fetchone()[0]
    print(f"  💾  Total records in DB: {total}")
    print("="*65 + "\n")
    conn.close()

# ─── PIPELINE ─────────────────────────────────────────────────────────────────
def run_pipeline():
    """Run one full fetch → store cycle for all cities."""
    print(f"\n🔄 Fetching weather for {len(CITIES)} cities...")
    success = 0
    for city in CITIES:
        data = fetch_weather(city)
        if data:
            save_weather(data)
            print(f"  ✅ {data['city']}, {data['country']} — {data['temperature']:.1f}°C, {data['description']}")
            success += 1
        time.sleep(0.3)   # small delay to respect API rate limits
    print(f"\n📦 Saved {success}/{len(CITIES)} cities to database.")

# ─── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🌦️  Weather Data Pipeline — Starting")
    print(f"   Cities  : {', '.join(CITIES)}")
    print(f"   Database: {DB_PATH}")

    init_db()

    # Run once, then repeat every 10 minutes
    INTERVAL = int(os.environ.get("FETCH_INTERVAL", 600))  # seconds

    while True:
        run_pipeline()
        print_report()
        print(f"⏳ Next fetch in {INTERVAL//60} minutes... (Ctrl+C to stop)\n")
        time.sleep(INTERVAL)
