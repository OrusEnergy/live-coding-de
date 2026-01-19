# Data Engineering Live Coding Challenge

## The Task

Build a weather data pipeline with an API.

### Part 1: Data Ingestion

Create a script (to be run daily by cron) that:
1. Fetches **7-day forecast** from Open-Meteo API (hourly + daily data)
2. Stores the data in MinIO (S3)

### Part 2: API

Create a FastAPI app that exposes:
1. **Latest hourly temperature**
2. **DJU** (Degree Days) computed from stored data

## Quick Start

```bash
docker compose up -d   # Start MinIO
uv sync                # Install dependencies
```

## Deliverables

1. Ingestion script
2. FastAPI app
3. Clean code

## Docs

- [Weather API](docs/weather-api.md)
- [S3 Storage](docs/s3-setup.md)
- [DJU](docs/dju.md)
- [FastAPI](docs/fastapi.md)
- [Python Setup](docs/python-setup.md)

## Time: 40 minutes
