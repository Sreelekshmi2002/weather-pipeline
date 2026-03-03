# 🌦️ Weather Data Pipeline

An automated data pipeline that fetches real-time weather data for German cities from the **OpenWeatherMap API**, stores it in **SQLite**, and generates analytical reports — all containerised with **Docker**.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                                                      │
│  OpenWeatherMap API                                  │
│         │                                            │
│         ▼  (HTTP GET every 10 min)                   │
│  ┌─────────────┐    stores    ┌──────────────────┐  │
│  │ pipeline.py │ ──────────▶  │   weather.db     │  │
│  │  (Python)   │              │   (SQLite)       │  │
│  └─────────────┘              └────────┬─────────┘  │
│                                        │ reads       │
│                                        ▼             │
│                               ┌──────────────────┐  │
│                               │   analyze.py     │  │
│                               │ (Reports & Stats)│  │
│                               └──────────────────┘  │
│                                                      │
│  All running inside Docker Container 🐳              │
└─────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Without Docker:
```bash
# Install dependencies
pip install -r requirements.txt

# Run pipeline (fetches data every 10 min)
python pipeline.py

# Run analysis report
python analyze.py
```

### With Docker:
```bash
docker-compose up --build
```

---

## 📊 Sample Output

```
=================================================================
  🌍 WEATHER REPORT — 2025-03-01 14:30:00
=================================================================
  City           Temp   Feels  Humidity  Description
-----------------------------------------------------------------
  Frankfurt      12.3°C  10.1°C      68%  light rain
  Mainz          11.8°C   9.5°C      71%  overcast clouds
  Berlin         10.2°C   8.0°C      75%  broken clouds
  Munich          8.5°C   6.3°C      82%  light snow
-----------------------------------------------------------------
  🌡️  Hottest : Frankfurt (12.3°C)
  🥶  Coldest : Munich (8.5°C)
  📊  Average : 10.7°C
  💾  Total records in DB: 32
=================================================================
```

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11 |
| Data Source | OpenWeatherMap API |
| Storage | SQLite |
| Container | Docker, Docker Compose |
| CI/CD | GitLab CI |
| Testing | pytest |

---

## 📁 Project Structure

```
weather-pipeline/
├── pipeline.py        # Main pipeline: fetch → store → report
├── analyze.py         # Data analysis and statistics
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .gitlab-ci.yml     # CI/CD pipeline
├── .gitignore
└── tests/
    └── test_pipeline.py  # Unit tests (pytest)
```

---

## 🌍 Cities Tracked

Berlin · Munich · Frankfurt · Hamburg · Mainz · Cologne · Stuttgart · Bingen

---

## 👩‍💻 Author

**Sreelekshmi Rajeshkumar**  
M.Sc. Informatics — Technische Hochschule Bingen  
[LinkedIn](https://linkedin.com/in/sreelekshmi-rajeshkumar-64b61833b) · [GitHub](https://github.com/Sreelekshmi2002)
