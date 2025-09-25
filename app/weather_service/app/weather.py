import re
import requests
from typing import Tuple, List
from datetime import date

USER_AGENT = "weather-microservice/1.0 (contact: example@example.com)"
LATLON_RE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$")

def resolve_location(location: str) -> Tuple[float, float, str]:
    m = LATLON_RE.match(location)
    if m:
        lat = float(m.group(1))
        lon = float(m.group(2))
        return lat, lon, f"{lat:.4f},{lon:.4f}"
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": location, "format": "json", "limit": 1}
    r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=15)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError(f"Could not geocode location: {location}")
    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    display_name = data[0].get("display_name", f"{lat:.4f},{lon:.4f}")
    return lat, lon, display_name

def fetch_todays_weather(lat: float, lon: float) -> List[dict]:
    points_url = f"https://api.weather.gov/points/{lat:.4f},{lon:.4f}"
    resp = requests.get(points_url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    points = resp.json()
    forecast_url = points["properties"]["forecast"]
    f = requests.get(forecast_url, headers={"User-Agent": USER_AGENT}, timeout=20)
    f.raise_for_status()
    j = f.json()
    periods = j["properties"]["periods"]
    today_str = date.today().isoformat()
    todays_periods = [p for p in periods if p.get("startTime", "")[:10] == today_str]
    if not todays_periods and periods:
        todays_periods = periods[:2]
    return todays_periods
