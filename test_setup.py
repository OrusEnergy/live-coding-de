"""
Setup verification test.

Run with: uv run python test_setup.py
"""
import json
import io
from datetime import datetime, timedelta

import boto3
import pandas as pd
import requests
from botocore.client import Config


def log(message: str, indent: int = 0):
    """Print a log message with optional indentation."""
    prefix = "  " * indent
    print(f"{prefix}[{datetime.now().strftime('%H:%M:%S')}] {message}")


def test_weather_api():
    """Test the Open-Meteo Historical Weather API."""
    log("=" * 50)
    log("TESTING WEATHER API")
    log("=" * 50)

    # Calculate date range (7 days, ending 5 days ago to ensure data exists)
    end_date = datetime.now() - timedelta(days=5)
    start_date = end_date - timedelta(days=7)

    log(f"Requesting data for Paris (48.85, 2.35)")
    log(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")

    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 48.85,
        "longitude": 2.35,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "GMT"
    }

    log(f"GET {url}")
    log(f"Params: {params}")

    response = requests.get(url, params=params, timeout=30)
    log(f"Response status: {response.status_code}")

    response.raise_for_status()
    data = response.json()

    if "error" in data:
        raise Exception(f"API Error: {data.get('reason')}")

    # Show response structure
    log("Response structure:")
    log(f"Keys: {list(data.keys())}", indent=1)
    log(f"Daily keys: {list(data['daily'].keys())}", indent=1)

    # Show actual data
    log("Data received:")
    for i, date in enumerate(data['daily']['time']):
        temp_max = data['daily']['temperature_2m_max'][i]
        temp_min = data['daily']['temperature_2m_min'][i]
        precip = data['daily']['precipitation_sum'][i]
        log(f"{date}: max={temp_max}°C, min={temp_min}°C, precip={precip}mm", indent=1)

    log("WEATHER API TEST PASSED")
    return data


def test_minio():
    """Test MinIO S3-compatible storage."""
    log("=" * 50)
    log("TESTING MINIO S3")
    log("=" * 50)

    # Connection details
    endpoint = "http://localhost:9000"
    access_key = "minioadmin"
    secret_key = "minioadmin"

    log(f"Connecting to MinIO at {endpoint}")
    log(f"Access key: {access_key}")

    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1"
    )

    bucket = "test-weather-data"

    # Create bucket
    log(f"Creating bucket: {bucket}")
    try:
        s3.create_bucket(Bucket=bucket)
        log("Bucket created", indent=1)
    except s3.exceptions.BucketAlreadyOwnedByYou:
        log("Bucket already exists", indent=1)

    # Upload JSON
    log("Uploading JSON data...")
    test_json = {"city": "Paris", "timestamp": datetime.now().isoformat()}
    s3.put_object(
        Bucket=bucket,
        Key="json/sample.json",
        Body=json.dumps(test_json, indent=2)
    )
    log(f"Uploaded to: s3://{bucket}/json/sample.json", indent=1)
    log(f"Content: {test_json}", indent=1)

    # Upload Parquet
    log("Uploading Parquet data...")
    df = pd.DataFrame({
        "date": ["2024-01-15", "2024-01-16", "2024-01-17"],
        "city": ["Paris", "Paris", "Paris"],
        "temperature_max": [8.5, 9.2, 7.1],
        "temperature_min": [3.2, 4.1, 2.8],
        "precipitation": [0.0, 2.5, 0.0]
    })
    log(f"DataFrame:\n{df.to_string()}", indent=1)

    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False)
    parquet_size = buffer.tell()
    buffer.seek(0)

    s3.put_object(
        Bucket=bucket,
        Key="parquet/weather.parquet",
        Body=buffer.getvalue()
    )
    log(f"Uploaded to: s3://{bucket}/parquet/weather.parquet ({parquet_size} bytes)", indent=1)

    # List all objects
    log("Listing bucket contents...")
    response = s3.list_objects_v2(Bucket=bucket)
    for obj in response.get("Contents", []):
        log(f"s3://{bucket}/{obj['Key']} ({obj['Size']} bytes)", indent=1)

    # Read back Parquet
    log("Reading back Parquet file...")
    response = s3.get_object(Bucket=bucket, Key="parquet/weather.parquet")
    df_read = pd.read_parquet(io.BytesIO(response["Body"].read()))
    log(f"Read {len(df_read)} rows, columns: {list(df_read.columns)}", indent=1)

    log("MINIO S3 TEST PASSED")
    log("")
    log("You can view the bucket contents at: http://localhost:9001")
    log("Login: minioadmin / minioadmin")


def main():
    print("\n")
    log("=" * 50)
    log("SETUP VERIFICATION TEST")
    log("=" * 50)
    print()

    try:
        test_weather_api()
        print()
        test_minio()
        print()
        log("=" * 50)
        log("ALL TESTS PASSED")
        log("=" * 50)
    except requests.exceptions.ConnectionError as e:
        log(f"CONNECTION ERROR: {e}")
        log("Is MinIO running? Start it with: docker compose up -d")
        raise
    except Exception as e:
        log(f"TEST FAILED: {e}")
        raise


if __name__ == "__main__":
    main()
