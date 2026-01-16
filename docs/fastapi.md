# FastAPI

## Install

Already included in `pyproject.toml`.

## Minimal Example

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello"}
```

## Run

```bash
uv run uvicorn main:app --reload
```

- Server: http://localhost:8000
- Docs: http://localhost:8000/docs
