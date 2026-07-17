# Tracking Center

A full-stack order tracking application with Vue 3 + TypeScript frontend and Python FastAPI backend.

> **Important Notes:**
> - **Global VPN proxy may be required** when running the application, especially if Australia Post API services are restricted in your region
> - **Australia Post API may experience delays** that could cause request timeouts. If you encounter timeout issues, please retry the request

## Project Structure

```
AerisHealthAssessment2/
├── frontend/              # Vue 3 + TypeScript frontend
│   ├── src/
│   │   ├── api/          # API interface definitions
│   │   ├── assets/       # Static assets
│   │   ├── pages/        # Page components
│   │   └── types.ts      # TypeScript type definitions
│   ├── package.json
│   └── vite.config.ts
└── backend/              # Python FastAPI backend
    ├── app/
    │   ├── main.py       # FastAPI application entry
    │   ├── routers.py    # API routes
    │   ├── config.py     # Configuration settings
    │   ├── google_service.py  # Google Apps Script integration
    │   └── models.py     # Data models
    └── requirements.txt
```

## Quick Start

### Frontend

**Prerequisites:** Node.js 18+ and npm

```bash
cd frontend
npm install
npm run dev
```

The frontend will run on http://localhost:5173

**Dependencies:**

- vue ^3.5.13
- typescript ^5.6.3
- element-plus ^2.9.0
- axios ^1.7.9
- vite ^6.0.5

### Backend

**Prerequisites:** Python 3.12+ and pip

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The backend will run on http://localhost:8000

**API Documentation:** http://localhost:8000/docs

**Dependencies:**

- fastapi ^0.115.8
- uvicorn ^0.33.0
- httpx ^0.28.1
- pydantic ^2.10.4

## Tech Stack

- **Frontend**: Vue 3, TypeScript, Vite, Element Plus, Axios
- **Backend**: Python, FastAPI, Uvicorn, httpx

## API Endpoints

| Method | Path                 | Description                       |
| ------ | -------------------- | --------------------------------- |
| GET    | `/api/health`        | Health check                      |
| GET    | `/api/order/details` | Get order details by order number |

## Assumptions & Limitations

### Shipment Fee Calculation

The shipment fee is calculated based on SKU dimensions and customer address:

**Formula:**

```
Base Fee: $8.00
Weight Fee: (Total Weight - 3kg) × $1.5/kg [first 3kg free]
Volume Fee: (Total Volume - 0.02m³) × $200/0.01m³ [first 0.02m³ free]
Distance Fee: Based on postcode zones (origin: 2111 Ryde NSW)

Total Shipment Fee = Base + Weight + Volume + Distance
Range: $10.00 ~ $150.00
```

**Distance Fee Examples:**
| Origin → Destination | Fee |
|---------------------|-----|
| NSW Metro → NSW Sydney | $5.00 |
| NSW Metro → QLD | $20.00 |
| NSW Metro → VIC | $20.00 |
| NSW Metro → WA | $35.00 |

### Mock Data

The following data is currently simulated/mocked:

1. **Customer Information**
   - Name, phone, email, and address are static mock data
   - Used for demonstration purposes only

2. **Order-SKU Mapping**
   - Defined in `backend/app/config.py` under `ORDER_SKU_MAPPING`
   - Maps order numbers to their associated SKU items
   - Example mappings:
     - `PO-20251130-00072` → `WL-PAS-ZSMPIN-30-30-1`, `NUBKIKP10`
     - `PO-20251130-00073` → `NUBKIKP10`, `GROOGKU10`
     - `PO-20251130-00074` → `GROSTRC10`, `GROWAFB10`
     - etc.

3. **Product Data**
   - I tried to fetch the google script data from the backend but I did not success and I had wasted
     - a lot of time on it, so I had to use the returned data dircetly.
   - I keep my work in the workspace that shows I tried it.

### Quantity Generation

- Item quantity is randomly generated between 1 and 10
- RRP (Recommended Retail Price) is treated as unit price
- Line Total = Unit Price × Quantity

### Tracking Information

- Real tracking data is fetched from Australia Post API
- API Endpoint: `https://digitalapi.auspost.com.au/test/shipping/v1/track`
- Account Number: `2004456017`
- The tracking number `AU1234567890` is used for demonstration

### Product Images

- Images are dynamically fetched from LoremFlickr based on product name
- Search keywords are generated from product name (spaces converted to commas)
- Each SKU gets a consistent image using the SKU as a lock parameter

## Valid Order Numbers for Testing

```
PO-20251130-00072
PO-20251130-00073
PO-20251130-00074
PO-20251130-00075
PO-20251130-00076
```
