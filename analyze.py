import sqlite3
import os
from datetime import datetime

DB_PATH = os.environ.get("DB_PATH", "weather.db")

def analyze():
    if not os.path.exists(DB_PATH):
        print("❌ No database found. Run pipeline.py first!")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    total = conn.execute("SELECT COUNT(*) FROM weather_data").fetchone()[0]
    if total == 0:
        print("❌ No data yet. Run pipeline.py first!")
        conn.close()
        return

    print("\n" + "="*60)
    print("  📊 WEATHER DATA ANALYSIS")
    print("="*60)
    print(f"  Total records collected : {total}")

    # ── Average temp per city ──────────────────────────────────
    print("\n  🌡️  Average Temperature per City:")
    print(f"  {'City':<14} {'Avg Temp':>10} {'Min':>8} {'Max':>8} {'Records':>9}")
    print("  " + "-"*52)
    rows = conn.execute('''
        SELECT city,
               ROUND(AVG(temperature), 1) as avg_temp,
               ROUND(MIN(temperature), 1) as min_temp,
               ROUND(MAX(temperature), 1) as max_temp,
               COUNT(*) as records
        FROM weather_data
        GROUP BY city
        ORDER BY avg_temp DESC
    ''').fetchall()

    for r in rows:
        bar_len = int((r["avg_temp"] + 10) / 2)  # simple ASCII bar
        bar = "█" * max(bar_len, 1)
        print(f"  {r['city']:<14} {r['avg_temp']:>8.1f}°C {r['min_temp']:>6.1f}°C {r['max_temp']:>6.1f}°C {r['records']:>7}x  {bar}")

    # ── Average humidity per city ──────────────────────────────
    print("\n  💧 Average Humidity per City:")
    print(f"  {'City':<14} {'Avg Humidity':>14}")
    print("  " + "-"*30)
    hum_rows = conn.execute('''
        SELECT city, ROUND(AVG(humidity), 1) as avg_hum
        FROM weather_data GROUP BY city ORDER BY avg_hum DESC
    ''').fetchall()
    for r in hum_rows:
        print(f"  {r['city']:<14} {r['avg_hum']:>12.1f}%")

    # ── Most common weather descriptions ──────────────────────
    print("\n  🌤️  Most Common Weather Conditions:")
    desc_rows = conn.execute('''
        SELECT description, COUNT(*) as count
        FROM weather_data
        GROUP BY description
        ORDER BY count DESC
        LIMIT 5
    ''').fetchall()
    for r in desc_rows:
        print(f"  {r['description']:<30} {r['count']:>5}x")

    # ── Latest fetch time ──────────────────────────────────────
    latest = conn.execute("SELECT MAX(fetched_at) FROM weather_data").fetchone()[0]
    print(f"\n  🕐 Last data fetch : {latest}")
    print("="*60 + "\n")
    conn.close()

if __name__ == "__main__":
    analyze()
