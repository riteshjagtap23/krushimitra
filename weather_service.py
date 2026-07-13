"""
Weather lookup via OpenWeatherMap's Current Weather API.

Requires OPENWEATHERMAP_API_KEY in backend/.env. Get a free key at
https://openweathermap.org/api — falls back to clearly-labelled demo
data if the key is missing so the frontend always has something to show.
"""

import os

import httpx

OWM_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def _demo_weather() -> dict:
    return {
        "location": "Demo location",
        "temperature_c": 29.4,
        "feels_like_c": 31.2,
        "humidity_pct": 68,
        "condition": "scattered clouds",
        "wind_speed_ms": 3.1,
        "rain_expected": False,
        "source": "demo-data (add OPENWEATHERMAP_API_KEY to backend/.env for live data)",
    }


async def get_weather(lat: float, lon: float, language: str = "en") -> dict:
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        return _demo_weather()

    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric",
        "lang": "mr" if language.startswith("mr") else "en",
    }

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(OWM_BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()

    return {
        "location": data.get("name") or "Your location",
        "temperature_c": data["main"]["temp"],
        "feels_like_c": data["main"]["feels_like"],
        "humidity_pct": data["main"]["humidity"],
        "condition": data["weather"][0]["description"],
        "wind_speed_ms": data["wind"]["speed"],
        "rain_expected": "rain" in data,
        "source": "openweathermap",
    }
