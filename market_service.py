"""
Mandi (market) price lookup via data.gov.in's open government data API.
"""
import os
import httpx

DEFAULT_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"

def _base_url() -> str:
    resource_id = os.getenv("DATA_GOV_RESOURCE_ID", DEFAULT_RESOURCE_ID)
    return f"https://api.data.gov.in/resource/{resource_id}"

def _demo_prices(commodity: str, state: str) -> dict:
    return {
        "commodity": commodity,
        "state": state,
        "district": None,
        "records": [
            {
                "market": "Local Mandi (Demo)",
                "min_price": "1200",
                "max_price": "1800",
                "modal_price": "1500",
                "arrival_date": "Today",
            }
        ],
        "source": "demo-data",
    }

async def get_prices(commodity: str = "Onion", state: str = "Maharashtra", district: str | None = None) -> dict:
    api_key = os.getenv("DATA_GOV_API_KEY")
    if not api_key:
        return _demo_prices(commodity, state)

    params = {
        "api-key": api_key,
        "format": "json",
        "limit": 10,
        "filters[commodity]": commodity,
        "filters[state]": state,
    }
    if district:
        params["filters[district]"] = district

    # 🛡️ THE SAFETY NET: If anything fails, catch it and return demo data
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(_base_url(), params=params)
            response.raise_for_status()
            data = response.json()

        records = [
            {
                "market": rec.get("market"),
                "min_price": rec.get("min_price"),
                "max_price": rec.get("max_price"),
                "modal_price": rec.get("modal_price"),
                "arrival_date": rec.get("arrival_date"),
            }
            for rec in data.get("records", [])
        ]

        # If the API returned empty records, trigger the fallback
        if not records:
            raise ValueError("API returned empty records.")

        return {
            "commodity": commodity,
            "state": state,
            "district": district,
            "records": records,
            "source": "data.gov.in",
        }
        
    except Exception as e:
        print(f"⚠️ Mandi API Error: {e}. Falling back to demo data.")
        return _demo_prices(commodity, state)