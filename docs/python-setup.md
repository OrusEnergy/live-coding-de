# Python Environment Setup

## Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package manager.

### Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with Homebrew
brew install uv
```

### Setup Project

```bash
# Create virtual environment and install dependencies
uv sync

# Activate the environment
source .venv/bin/activate

# Or run commands directly with uv
uv run python your_script.py
```

### Add Dependencies

```bash
uv add some-package
```

## Using pip (Alternative)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e .
```

## Verify Installation

```python
import boto3
import requests
import pandas
import pyarrow
import fastapi
import uvicorn

print("All dependencies installed!")
```

## Run FastAPI Server

```bash
uv run uvicorn main:app --reload
```

## Dependencies

| Package  | Purpose                          |
|----------|----------------------------------|
| boto3    | AWS/S3 SDK                       |
| requests | HTTP client for Weather API      |
| pandas   | Data manipulation                |
| pyarrow  | Parquet file support             |
| fastapi  | Web API framework                |
| uvicorn  | ASGI server for FastAPI          |
