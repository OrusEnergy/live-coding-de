# Local S3 Storage Setup (MinIO)

MinIO is an S3-compatible object storage that runs locally. It works with the standard AWS SDK (`boto3`).

## Quick Start

### 1. Start MinIO

**Option A: Docker Compose (recommended)**
```bash
docker compose up -d
```

> **Note:** When using Docker Compose, the `data` bucket is automatically created on startup. You can skip the bucket creation step in your code.

**Option B: Docker run**
```bash
docker run -p 9000:9000 -p 9001:9001 \
  -e "MINIO_ROOT_USER=minioadmin" \
  -e "MINIO_ROOT_PASSWORD=minioadmin" \
  minio/minio server /data --console-address ":9001"
```

### 2. Access

| Service     | URL                     |
|-------------|-------------------------|
| S3 API      | `http://localhost:9000` |
| Web Console | `http://localhost:9001` |

**Credentials:**
- Username: `minioadmin`
- Password: `minioadmin`

## Python Usage

### Configure boto3

```python
import boto3
from botocore.client import Config

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minioadmin",
    aws_secret_access_key="minioadmin",
    config=Config(signature_version="s3v4"),
    region_name="us-east-1"
)
```

### Common Operations

#### Create a Bucket

> **Note:** If you're using Docker Compose, the bucket is created automatically. You only need this step if using Docker run or a custom setup.

```python
s3.create_bucket(Bucket="weather-data")
```

#### Upload Data

```python
import json

# Upload JSON
s3.put_object(
    Bucket="weather-data",
    Key="2024/01/15/paris.json",
    Body=json.dumps(data)
)

# Upload bytes (e.g., Parquet)
s3.put_object(
    Bucket="weather-data",
    Key="2024/01/15/paris.parquet",
    Body=parquet_bytes
)
```

#### List Objects

```python
response = s3.list_objects_v2(Bucket="weather-data")

for obj in response.get("Contents", []):
    print(obj["Key"])
```

#### Download Data

```python
response = s3.get_object(Bucket="weather-data", Key="2024/01/15/paris.json")
data = json.loads(response["Body"].read())
```

#### Check if Object Exists

```python
from botocore.exceptions import ClientError

def object_exists(bucket: str, key: str) -> bool:
    try:
        s3.head_object(Bucket=bucket, Key=key)
        return True
    except ClientError:
        return False
```

## Storage Organization

### Recommended Patterns

**By date (daily partitions):**
```
weather-data/
  year=2024/
    month=01/
      day=15/
        paris.parquet
        london.parquet
```

**By location and date:**
```
weather-data/
  location=paris/
    2024-01-15.parquet
    2024-01-16.parquet
  location=london/
    2024-01-15.parquet
```

**Simple flat structure:**
```
weather-data/
  paris_2024-01-15.parquet
  paris_2024-01-16.parquet
  london_2024-01-15.parquet
```

## Working with Parquet

### Write Parquet to S3

```python
import pandas as pd
import io

df = pd.DataFrame({
    "date": ["2024-01-15", "2024-01-16"],
    "temperature_max": [8.5, 9.2],
    "temperature_min": [3.2, 4.1],
    "precipitation": [0.0, 2.5]
})

# Convert to Parquet bytes
buffer = io.BytesIO()
df.to_parquet(buffer, index=False)
buffer.seek(0)

# Upload
s3.put_object(
    Bucket="weather-data",
    Key="paris/2024-01.parquet",
    Body=buffer.getvalue()
)
```

### Read Parquet from S3

```python
response = s3.get_object(Bucket="weather-data", Key="paris/2024-01.parquet")
df = pd.read_parquet(io.BytesIO(response["Body"].read()))
```

## Troubleshooting

### "Bucket does not exist"

If using Docker Compose, the bucket should be created automatically. If it's missing, check the `minio-init` container logs:
```bash
docker compose logs minio-init
```

Otherwise, create the bucket manually:
```python
s3.create_bucket(Bucket="weather-data")
```

### Connection refused

Ensure MinIO is running:
```bash
docker ps | grep minio
```

### Web Console

Open `http://localhost:9001` in your browser to visually inspect buckets and objects.

## Dependencies

```
boto3
pandas
pyarrow  # for Parquet support
```
