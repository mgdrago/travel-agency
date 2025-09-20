import os
from typing import Dict

import requests
from dotenv import load_dotenv

load_dotenv()
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

# Map of Open-Meteo weather codes to human descriptions (subset of common codes).
WEATHER_CODE_DESCRIPTIONS: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Freezing drizzle",
    57: "Heavy freezing drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Rain showers",
    81: "Heavy rain showers",
    82: "Violent rain showers",
    85: "Snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def get_simple_weather(city: str) -> dict:
    """Return a tiny weather dict via Open-Meteo (no API key required)."""
    city = (city or "").strip()
    if not city:
        return {}

    if DEMO_MODE:
        return {"city": city, "temp_c": 26.0, "desc": "Pleasant breeze (demo)"}

    try:
        geo_resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=15,
        )
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()
        results = geo_data.get("results") or []
        if not results:
            return {}
        top = results[0]
        lat, lon = top.get("latitude"), top.get("longitude")
        resolved_name = top.get("name") or city
        if top.get("country_code"):
            resolved_name = f"{resolved_name}, {top['country_code']}"

        weather_resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,weather_code",
                "timezone": "auto",
            },
            timeout=15,
        )
        weather_resp.raise_for_status()
        weather_data = weather_resp.json()
        current = weather_data.get("current") or {}
        temp = current.get("temperature_2m")
        code = current.get("weather_code")
        desc = WEATHER_CODE_DESCRIPTIONS.get(code, "Weather details unavailable")

        if temp is None:
            return {}

        return {"city": resolved_name, "temp_c": round(temp, 1), "desc": desc}
    except Exception:
        return {}