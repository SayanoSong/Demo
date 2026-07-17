from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
from typing import Optional
import urllib.parse
import httpx
import base64
import random

from app.models import TrackingItem
from app.google_service import google_service
from app.config import ORDER_SKU_MAPPING, DEFAULT_ORDER_NUMBER

# Australia Post API configuration
AUSPOST_API_URL = "https://digitalapi.auspost.com.au/test/shipping/v1"
AUSPOST_ACCOUNT_NUMBER = "2004456017"
AUSPOST_API_KEY = "8ba91b84-ca46-40e6-9680-77e55e3c5942"
AUSPOST_PASSWORD = "kE1Rt1ualfjjL2ESLLB4"

# Generate Basic Auth header
auth_string = base64.b64encode(
    f"{AUSPOST_API_KEY}:{AUSPOST_PASSWORD}".encode()
).decode()


def generate_image_url(product_name: str, sku: str) -> str:
    """Generate image URL based on product name"""
    # Use product name directly, convert spaces to commas for search
    search_term = product_name.replace(" ", ",")
    encoded_term = urllib.parse.quote(search_term)

    # Use LoremFlickr service to get relevant images
    return f"https://loremflickr.com/160/160/{encoded_term}?lock={sku}"


def get_zone_from_postcode(postcode: str) -> str:
    """Determine zone based on Australian postcode"""
    try:
        pc = int(postcode)
    except:
        return "UNKNOWN"

    # Australia Post zone classification
    zones = {
        "NSW_SYDNEY": list(range(2000, 2235)),  # Sydney metropolitan
        "NSW_METRO": list(range(2000, 2600)) + list(range(2619, 2900)),  # NSW metro
        "NSW_COUNTRY": list(range(2600, 2619)) + list(range(2900, 3000)),  # NSW country
        "VIC": list(range(3000, 4000)) + list(range(8000, 9000)),  # Victoria
        "QLD": list(range(4000, 5000)) + list(range(9000, 10000)),  # Queensland
        "SA": list(range(5000, 5800)) + list(range(5800, 6000)),  # South Australia
        "WA": list(range(6000, 6800)) + list(range(6800, 7000)),  # Western Australia
        "TAS": list(range(7000, 7800)) + list(range(7800, 8000)),  # Tasmania
        "NT": list(range(800, 900)),  # Northern Territory
        "ACT": list(range(2600, 2620))
        + list(range(2900, 2930)),  # Australian Capital Territory
    }

    for zone, ranges in zones.items():
        if pc in ranges:
            return zone

    return "UNKNOWN"


def calculate_distance_fee(from_postcode: str, to_postcode: str) -> float:
    """Calculate distance fee based on postcodes"""
    from_zone = get_zone_from_postcode(from_postcode)
    to_zone = get_zone_from_postcode(to_postcode)

    print(f"[SHIPMENT] From: {from_postcode} ({from_zone})")
    print(f"[SHIPMENT] To: {to_postcode} ({to_zone})")

    # Distance fee tiers
    distance_fees = {
        ("NSW_SYDNEY", "NSW_SYDNEY"): 5.00,
        ("NSW_METRO", "NSW_METRO"): 8.00,
        ("NSW_METRO", "NSW_COUNTRY"): 15.00,
        ("NSW_COUNTRY", "NSW_METRO"): 15.00,
        ("NSW_METRO", "VIC"): 20.00,
        ("NSW_METRO", "QLD"): 20.00,
        ("NSW_METRO", "SA"): 22.00,
        ("NSW_METRO", "WA"): 35.00,
        ("NSW_METRO", "TAS"): 30.00,
        ("NSW_METRO", "NT"): 32.00,
        ("NSW_METRO", "ACT"): 10.00,
    }

    # Same zone check
    if from_zone == to_zone:
        if from_zone == "NSW_SYDNEY":
            return 5.00
        elif "NSW" in from_zone:
            return 8.00
        else:
            return 12.00

    # Find cross-state fee
    key = (from_zone, to_zone)
    reverse_key = (to_zone, from_zone)

    if key in distance_fees:
        return distance_fees[key]
    elif reverse_key in distance_fees:
        return distance_fees[reverse_key]
    else:
        return 25.00


def extract_postcode(address: str) -> str:
    """Extract Australian postcode (4 digits) from address"""
    import re

    match = re.search(r"\b(\d{4})\b", address)
    return match.group(1) if match else "2000"


def calculate_shipment_fee(items: list, customer_address: str) -> float:
    """Calculate shipment fee based on item dimensions and address"""
    FROM_POSTCODE = "2111"  # Ryde, NSW
    TO_POSTCODE = extract_postcode(customer_address)

    total_weight = 0
    total_volume = 0

    for item in items:
        quantity = item.get("quantity", 1)

        weight_str = item.get("weight", "0")
        if "kg" in weight_str.lower():
            weight = float(weight_str.lower().replace("kg", "").strip()) * 1000
        elif "g" in weight_str.lower():
            weight = float(weight_str.lower().replace("g", "").strip())
        else:
            weight = 0

        def parse_dimension(dim_str: str) -> float:
            if not dim_str:
                return 0
            dim_str = (
                dim_str.lower()
                .replace("mm", "")
                .replace("mm³", "")
                .replace("mm^3", "")
                .strip()
            )
            try:
                return float(dim_str)
            except:
                return 0

        length = parse_dimension(item.get("length", "0"))
        width = parse_dimension(item.get("width", "0"))
        height = parse_dimension(item.get("height", "0"))

        volume = length * width * height * quantity

        total_weight += weight * quantity
        total_volume += volume

    total_weight_kg = total_weight / 1000
    total_volume_m3 = total_volume / 1_000_000_000

    print(f"[SHIPMENT] Total Weight: {total_weight_kg:.2f} kg")
    print(f"[SHIPMENT] Total Volume: {total_volume_m3:.4f} m³")

    base_fee = 8.00
    weight_fee = max(0, (total_weight_kg - 3) * 1.5)
    volume_fee = max(0, (total_volume_m3 - 0.02) * 200)
    distance_fee = calculate_distance_fee(FROM_POSTCODE, TO_POSTCODE)

    shipment_fee = round(base_fee + weight_fee + volume_fee + distance_fee, 2)
    shipment_fee = max(10.00, min(shipment_fee, 150.00))

    print(
        f"[SHIPMENT] Base: ${base_fee}, Weight: ${weight_fee:.2f}, Volume: ${volume_fee:.2f}, Distance: ${distance_fee:.2f}"
    )
    print(f"[SHIPMENT] Final Shipment Fee: ${shipment_fee}")

    return shipment_fee


router = APIRouter(prefix="/api", tags=["api"])


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Tracking-Center Backend"}


async def fetch_tracking_info(tracking_id: str) -> Optional[dict]:
    """Fetch tracking information"""
    print(f"[TRACKING] Fetching tracking info for: {tracking_id}")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Account-Number": AUSPOST_ACCOUNT_NUMBER,
        "Authorization": f"Basic {auth_string}",
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{AUSPOST_API_URL}/track",
                params={"tracking_ids": tracking_id},
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            print(f"[TRACKING] Success: {tracking_id}")
            return data
    except httpx.HTTPStatusError as e:
        print(f"[TRACKING] HTTP Error: {e.response.status_code}")
        return None
    except Exception as e:
        print(f"[TRACKING] Error: {e}")
        return None


@router.get("/order/details")
async def get_order_details(
    orderNumber: Optional[str] = Query(DEFAULT_ORDER_NUMBER, description="订单号")
):
    print("\n" + "=" * 60)
    print(f"[ORDER DETAILS] Request received at {datetime.now()}")
    print(f"[ORDER DETAILS] Order Number: {orderNumber}")

    sku_list = ORDER_SKU_MAPPING.get(
        orderNumber, ORDER_SKU_MAPPING[DEFAULT_ORDER_NUMBER]
    )
    print(f"[ORDER DETAILS] SKUs for this order: {sku_list}")

    raw_data = await google_service.fetch_product_data()
    print(f"[ORDER DETAILS] Total products available: {len(raw_data.get('rows', []))}")

    rows = raw_data.get("rows", [])
    sku_set = set(sku_list)

    order_items = []
    total = 0

    for row in rows:
        row_sku = row.get("SKU", "")
        if row_sku not in sku_set:
            continue

        try:
            # Random 1-10
            quantity = random.randint(1, 10)

            unit_price = float(row.get("RRP", "0").replace("A$", "").strip())
            item_total = round(unit_price * quantity, 2)
            total += item_total

            product_name = row.get("ProductName", "")
            image_url = generate_image_url(product_name, row_sku)

            item_data = {
                "id": row_sku,
                "name": product_name,
                "description": row.get("Description", "").replace("\n", " "),
                "quantity": quantity,
                "company": row.get("PlantSpecies", ""),
                "unitPrice": unit_price,
                "total": item_total,
                "image": image_url,
                "weight": row.get("weight", "0"),
                "length": row.get("length", "0"),
                "width": row.get("width", "0"),
                "height": row.get("height", "0"),
            }
            order_items.append(item_data)
        except (ValueError, TypeError):
            continue

    print(f"[ORDER DETAILS] Filtered items: {len(order_items)}")
    print("=" * 60 + "\n")

    subtotal = total
    gst = round(subtotal * 0.1, 2)  # 10% GST

    customer_address = "123 Queen Street, Brisbane QLD 4000, Australia"
    shipment_fee = calculate_shipment_fee(order_items, customer_address)
    final_total = round(subtotal + gst + shipment_fee, 2)

    tracking_number = "AU1234567890"
    tracking_data = await fetch_tracking_info(tracking_number)

    tracking_info = {"trackingNumber": tracking_number, "trackingData": tracking_data}

    order_details = {
        "orderNumber": orderNumber,
        "items": order_items,
        "subtotal": subtotal,
        "gst": gst,
        "shipmentFee": shipment_fee,
        "total": final_total,
        "customer": {
            "name": "John Smith",
            "phone": "+61 400 123 456",
            "email": "john.smith@example.com",
            "address": "123 Queen Street, Brisbane QLD 4000, Australia",
        },
        "tracking": tracking_info,
    }

    return {"code": 200, "message": "Success", "data": order_details}
