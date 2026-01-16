# Open-Meteo Forecast API

## Overview

The Open-Meteo Forecast API provides weather forecasts up to 16 days. No API key required.

**Base URL:** `https://api.open-meteo.com/v1/forecast`

## Required Parameters

| Parameter   | Type  | Description                       |
|-------------|-------|-----------------------------------|
| `latitude`  | Float | Location latitude (-90 to 90)     |
| `longitude` | Float | Location longitude (-180 to 180)  |

## Optional Parameters

| Parameter       | Default | Description                              |
|-----------------|---------|------------------------------------------|
| `hourly`        | -       | Comma-separated hourly variables         |
| `daily`         | -       | Comma-separated daily variables          |
| `timezone`      | GMT     | Timezone for timestamps (e.g., `Europe/Paris`) |
| `forecast_days` | 7       | Number of forecast days (1-16)           |

## Hourly Variables

| Variable         | Unit | Description                    |
|------------------|------|--------------------------------|
| `temperature_2m` | °C   | Air temperature at 2m height   |
| `precipitation`  | mm   | Total precipitation (hourly)   |
| `rain`           | mm   | Rain only (hourly)             |
| `weather_code`   | WMO  | Weather condition code         |

## Daily Variables

| Variable              | Unit | Description               |
|-----------------------|------|---------------------------|
| `temperature_2m_max`  | °C   | Maximum daily temperature |
| `temperature_2m_min`  | °C   | Minimum daily temperature |
| `precipitation_sum`   | mm   | Total daily precipitation |

## Example Request

### Python

```python
import requests

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 48.85,
    "longitude": 2.35,
    "hourly": "temperature_2m,precipitation",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
    "timezone": "Europe/Paris",
    "forecast_days": 7
}

response = requests.get(url, params=params)
data = response.json()
```

### URL

```
GET https://api.open-meteo.com/v1/forecast?latitude=48.85&longitude=2.35&hourly=temperature_2m,precipitation&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=Europe/Paris
```

## Response Format

```json
{
  "latitude": 48.85,
  "longitude": 2.3,
  "timezone": "Europe/Paris",
  "hourly": {
    "time": ["2024-01-15T00:00", "2024-01-15T01:00", ...],
    "temperature_2m": [5.2, 4.8, 4.5, ...],
    "precipitation": [0.0, 0.0, 0.1, ...]
  },
  "hourly_units": {
    "temperature_2m": "°C",
    "precipitation": "mm"
  },
  "daily": {
    "time": ["2024-01-15", "2024-01-16", ...],
    "temperature_2m_max": [8.5, 9.2, ...],
    "temperature_2m_min": [3.2, 4.1, ...],
    "precipitation_sum": [0.0, 2.5, ...]
  },
  "daily_units": {
    "temperature_2m_max": "°C",
    "temperature_2m_min": "°C",
    "precipitation_sum": "mm"
  }
}
```

## Key Points

1. **Arrays are aligned by index**: `time[0]` corresponds to `temperature_2m[0]`
2. **Hourly data**: 168 hours (7 days * 24 hours) by default
3. **Daily data**: 7 days by default

## Test Coordinates

| City   | Latitude | Longitude |
|--------|----------|-----------|
| Paris  | 48.85    | 2.35      |
| London | 51.51    | -0.13     |
