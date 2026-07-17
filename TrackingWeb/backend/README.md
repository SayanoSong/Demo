# Tracking Center Backend

Mock API backend service built with Python + FastAPI.

## Installation

```bash
pip install -r requirements.txt
```

## Run the Server

```bash
# Method 1: Direct run
python app.py

# Method 2: Using uvicorn
uvicorn app.main:app --reload --port 8000

# Method 3: Using python -m uvicorn
python -m uvicorn app.main:app --reload --port 8000
```

The backend will run on http://localhost:8000

## API Documentation

After starting the server, visit:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check endpoint |
| GET | `/api/order/details` | Get order details by order number |

## Dependencies

- fastapi ^0.115.8
- uvicorn ^0.33.0
- httpx ^0.28.1
- pydantic ^2.10.4
