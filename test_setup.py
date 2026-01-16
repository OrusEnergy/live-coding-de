"""
Setup verification test.

Tests:
1. Forecast API (Open-Meteo)
2. MinIO S3 storage
3. Sample FastAPI app

Run: uv run python test_setup.py
"""
import io
import json
from datetime import datetime

import boto3
import pandas as pd
import requests
from botocore.client import Config


def log(msg: str, indent: int = 0):
    prefix = "  " * indent
    print(f"{prefix}[{datetime.now().strftime('%H:%M:%S')}] {msg}")


# =============================================================================
# S3 Client
# =============================================================================

def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url="http://localhost:9000",
        aws_access_key_id="minioadmin",
        aws_secret_access_key="minioadmin",
        config=Config(signature_version="s3v4"),
        region_name="us-east-1"
    )


# =============================================================================
# Test 1: Forecast API
# =============================================================================

def test_forecast_api() -> dict:
    log("=" * 50)
    log("TEST 1: FORECAST API")
    log("=" * 50)

    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 48.85,
        "longitude": 2.35,
        "hourly": "temperature_2m,precipitation",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "Europe/Paris",
        "forecast_days": 7
    }

    log(f"GET {url}")
    log(f"Location: Paris (48.85, 2.35)")

    response = requests.get(url, params=params, timeout=30)
    log(f"Status: {response.status_code}")
    response.raise_for_status()

    data = response.json()

    # Show hourly data summary
    hourly_count = len(data["hourly"]["time"])
    log(f"Hourly data: {hourly_count} records")
    log(f"  First: {data['hourly']['time'][0]} -> {data['hourly']['temperature_2m'][0]}C", indent=1)
    log(f"  Last:  {data['hourly']['time'][-1]} -> {data['hourly']['temperature_2m'][-1]}C", indent=1)

    # Show daily data
    log(f"Daily data: {len(data['daily']['time'])} days")
    for i, date in enumerate(data["daily"]["time"]):
        t_max = data["daily"]["temperature_2m_max"][i]
        t_min = data["daily"]["temperature_2m_min"][i]
        precip = data["daily"]["precipitation_sum"][i]
        log(f"  {date}: max={t_max}C, min={t_min}C, precip={precip}mm", indent=1)

    log("FORECAST API OK")
    return data


# =============================================================================
# Test 2: MinIO S3
# =============================================================================

def test_minio(forecast_data: dict) -> None:
    log("=" * 50)
    log("TEST 2: MINIO S3")
    log("=" * 50)

    s3 = get_s3_client()
    bucket = "weather-data"

    # Create bucket
    log(f"Creating bucket: {bucket}")
    try:
        s3.create_bucket(Bucket=bucket)
        log("Bucket created", indent=1)
    except s3.exceptions.BucketAlreadyOwnedByYou:
        log("Bucket already exists", indent=1)

    # Store hourly data as Parquet
    log("Storing hourly data...")
    hourly_df = pd.DataFrame({
        "time": forecast_data["hourly"]["time"],
        "temperature_2m": forecast_data["hourly"]["temperature_2m"],
        "precipitation": forecast_data["hourly"]["precipitation"]
    })

    buffer = io.BytesIO()
    hourly_df.to_parquet(buffer, index=False)
    buffer.seek(0)

    s3.put_object(
        Bucket=bucket,
        Key="hourly/latest.parquet",
        Body=buffer.getvalue()
    )
    log(f"  Stored {len(hourly_df)} hourly records", indent=1)

    # Store daily data as Parquet
    log("Storing daily data...")
    daily_df = pd.DataFrame({
        "time": forecast_data["daily"]["time"],
        "temperature_2m_max": forecast_data["daily"]["temperature_2m_max"],
        "temperature_2m_min": forecast_data["daily"]["temperature_2m_min"],
        "precipitation_sum": forecast_data["daily"]["precipitation_sum"]
    })

    buffer = io.BytesIO()
    daily_df.to_parquet(buffer, index=False)
    buffer.seek(0)

    s3.put_object(
        Bucket=bucket,
        Key="daily/latest.parquet",
        Body=buffer.getvalue()
    )
    log(f"  Stored {len(daily_df)} daily records", indent=1)

    # List objects
    log("Bucket contents:")
    response = s3.list_objects_v2(Bucket=bucket)
    for obj in response.get("Contents", []):
        log(f"  s3://{bucket}/{obj['Key']} ({obj['Size']} bytes)", indent=1)

    log("MINIO S3 OK")


# =============================================================================
# Test 3: FastAPI App
# =============================================================================

def test_fastapi() -> None:
    log("=" * 50)
    log("TEST 3: FASTAPI APP")
    log("=" * 50)

    from fastapi import FastAPI, HTTPException
    from fastapi.testclient import TestClient

    app = FastAPI(title="Weather API")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/temperature/latest")
    def get_latest_temperature():
        """Get latest hourly temperature from S3."""
        s3 = get_s3_client()
        try:
            response = s3.get_object(Bucket="weather-data", Key="hourly/latest.parquet")
            df = pd.read_parquet(io.BytesIO(response["Body"].read()))
            latest = df.iloc[-1]
            return {
                "time": latest["time"],
                "temperature_2m": float(latest["temperature_2m"]),
                "unit": "C"
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/dju")
    def get_dju(start_date: str = None, end_date: str = None):
        """
        Compute DJU from stored daily data.
        DJU = max(0, 18 - (temp_max + temp_min) / 2)
        """
        s3 = get_s3_client()
        try:
            response = s3.get_object(Bucket="weather-data", Key="daily/latest.parquet")
            df = pd.read_parquet(io.BytesIO(response["Body"].read()))

            if start_date:
                df = df[df["time"] >= start_date]
            if end_date:
                df = df[df["time"] <= end_date]

            df["average_temp"] = (df["temperature_2m_max"] + df["temperature_2m_min"]) / 2
            df["dju"] = (18 - df["average_temp"]).clip(lower=0)

            return {
                "start_date": df["time"].iloc[0] if len(df) > 0 else None,
                "end_date": df["time"].iloc[-1] if len(df) > 0 else None,
                "total_dju": round(float(df["dju"].sum()), 2),
                "daily_dju": [
                    {"date": row["time"], "dju": round(float(row["dju"]), 2)}
                    for _, row in df.iterrows()
                ]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # Test with TestClient
    log("Testing endpoints...")
    client = TestClient(app)

    # Test health
    response = client.get("/health")
    log(f"GET /health -> {response.status_code}", indent=1)
    assert response.status_code == 200

    # Test latest temperature
    response = client.get("/temperature/latest")
    log(f"GET /temperature/latest -> {response.status_code}", indent=1)
    data = response.json()
    log(f"  Response: {data}", indent=1)
    assert response.status_code == 200

    # Test DJU
    response = client.get("/dju")
    log(f"GET /dju -> {response.status_code}", indent=1)
    data = response.json()
    log(f"  Total DJU: {data['total_dju']}", indent=1)
    for day in data["daily_dju"]:
        log(f"    {day['date']}: {day['dju']} DJU", indent=1)
    assert response.status_code == 200

    log("FASTAPI OK")


# =============================================================================
# Main
# =============================================================================

def main():
    print("\n")
    log("=" * 50)
    log("SETUP VERIFICATION")
    log("=" * 50)
    print()

    try:
        forecast_data = test_forecast_api()
        print()
        test_minio(forecast_data)
        print()
        test_fastapi()
        print()
        log("=" * 50)
        log("ALL TESTS PASSED")
        log("=" * 50)
        print()
        log("MinIO Console: http://localhost:9001 (minioadmin/minioadmin)")

    except requests.exceptions.ConnectionError as e:
        log(f"CONNECTION ERROR: {e}")
        log("Is MinIO running? Start with: docker compose up -d")
        raise
    except Exception as e:
        log(f"TEST FAILED: {e}")
        raise


if __name__ == "__main__":
    main()
