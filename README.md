# Data Engineering Live Coding Challenge

## Context

You are building a weather data pipeline that collects historical weather data and stores it for analytical queries.

## Objective

Build a scheduled data pipeline that:

1. **Fetches** historical weather data from the Open-Meteo API
2. **Transforms** the raw API response into a clean, analysis-ready format
3. **Stores** the data in S3-compatible storage (MinIO) with proper organization

## Requirements

### Functional Requirements

- Fetch daily temperature and precipitation data for a configurable location
- Handle the API's 92-day limit by implementing date range chunking if needed
- Store data in a format suitable for analytical queries (Parquet recommended)
- Organize data with a sensible partitioning scheme (e.g., by date or month)
- The pipeline should be idempotent (safe to re-run)

### Technical Requirements

- Use Python
- Use MinIO as local S3 storage (see `docs/s3-setup.md`)
- Use the Open-Meteo Historical Weather API (see `docs/weather-api.md`)

## Deliverables

1. A Python script or module that implements the pipeline
2. Clear data organization in S3
3. Basic error handling

## Evaluation Criteria

- **Code quality**: Clean, readable, well-structured code
- **Data modeling**: Sensible schema and storage format choices
- **Error handling**: Graceful handling of API failures, network issues
- **Idempotency**: Safe to re-run without duplicating data

## Time

You have approximately **60 minutes** for this exercise.

## Getting Started

1. Read the documentation in the `docs/` folder
2. Start MinIO using the provided Docker command
3. Implement your solution

## Documentation

- [Weather API Reference](docs/weather-api.md)
- [S3 Storage Setup (MinIO)](docs/s3-setup.md)
- [Python Setup](docs/python-setup.md)

## Project Structure

```
live-coding-de-1/
  README.md           # This file
  pyproject.toml      # Python dependencies
  docs/
    weather-api.md    # Weather API documentation
    s3-setup.md       # MinIO setup guide
    python-setup.md   # Python environment setup
  src/
    (your code here)
```

Good luck!
