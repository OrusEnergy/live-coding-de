# Open-Meteo Historical Weather API

## Overview

The Open-Meteo Historical Weather API provides free access to historical weather data. No API key required.

**Base URL:** `https://archive-api.open-meteo.com/v1/archive`

## Required Parameters

| Parameter    | Type   | Description                          |
|--------------|--------|--------------------------------------|
| `latitude`   | Float  | Location latitude (-90 to 90)        |
| `longitude`  | Float  | Location longitude (-180 to 180)     |
| `start_date` | String | Start date in `YYYY-MM-DD` format    |
| `end_date`   | String | End date in `YYYY-MM-DD` format      |

## Constraints

- **Maximum date range: 92 days per request**
- Dates must be in the past
- Date format: `YYYY-MM-DD`

## Available Parameters

### Daily Data

Use the `daily` parameter to request daily aggregates:

| Parameter            | Unit | Description               |
|----------------------|------|---------------------------|
| `temperature_2m_max` | °C   | Maximum daily temperature |
| `temperature_2m_min` | °C   | Minimum daily temperature |
| `precipitation_sum`  | mm   | Total daily precipitation |

### Hourly Data

Use the `hourly` parameter for hourly data:

| Parameter       | Unit | Description                    |
|-----------------|------|--------------------------------|
| `temperature_2m`| °C   | Air temperature at 2m height   |
| `precipitation` | mm   | Total precipitation (hourly)   |
| `rain`          | mm   | Liquid precipitation (hourly)  |

## Example Request

### Daily Temperature and Precipitation (Paris)

```
GET https://archive-api.open-meteo.com/v1/archive
    ?latitude=48.85
    &longitude=2.35
    &start_date=2024-01-01
    &end_date=2024-01-31
    &daily=temperature_2m_max,temperature_2m_min,precipitation_sum
    &timezone=GMT
```

### Python Example

```python
import requests

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 48.85,
    "longitude": 2.35,
    "start_date": "2024-01-01",
    "end_date": "2024-01-31",
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
    "timezone": "GMT"
}

response = requests.get(url, params=params)
data = response.json()
```

## Response Format

```json
{
    "latitude": 48.85,
    "longitude": 2.35,
    "elevation": 35.0,
    "timezone": "GMT",
    "daily": {
        "time": ["2024-01-01", "2024-01-02", "2024-01-03"],
        "temperature_2m_max": [8.5, 9.2, 7.8],
        "temperature_2m_min": [3.2, 4.1, 2.5],
        "precipitation_sum": [0.0, 2.5, 0.0]
    },
    "daily_units": {
        "temperature_2m_max": "°C",
        "temperature_2m_min": "°C",
        "precipitation_sum": "mm"
    }
}
```

## Key Points

1. **Arrays are aligned by index**: `time[0]` corresponds to `temperature_2m_max[0]`, etc.
2. **All arrays have the same length**
3. **Missing values may be `null`**

## Test Coordinates

| City      | Latitude | Longitude |
|-----------|----------|-----------|
| Paris     | 48.85    | 2.35      |
| London    | 51.51    | -0.13     |
| New York  | 40.71    | -74.01    |

## Error Handling

The API returns errors in this format:

```json
{
    "error": true,
    "reason": "Description of the error"
}
```

Common errors:
- Invalid date format
- Date range exceeds 92 days
- Future dates requested
- Invalid coordinates
