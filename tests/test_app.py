from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_requests_empty_initially():
    r = client.get("/requests?limit=5")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_weather_by_latlon(monkeypatch):
    from app import weather

    def fake_resolve(loc):
        return 40.71, -74.01, "40.7100,-74.0100"

    def fake_fetch(lat, lon):
        return [{
            "name": "Today",
            "startTime": "2025-09-25T06:00:00-04:00",
            "endTime": "2025-09-25T18:00:00-04:00",
            "detailedForecast": "Sunny.",
            "temperature": 75,
            "temperatureUnit": "F",
            "windSpeed": "5 to 10 mph",
            "windDirection": "NW",
            "shortForecast": "Sunny",
            "probabilityOfPrecipitation": {"unitCode":"wmoUnit:percent","value":0},
        }]

    monkeypatch.setattr(weather, "resolve_location", fake_resolve)
    monkeypatch.setattr(weather, "fetch_todays_weather", fake_fetch)

    r = client.get("/40.71,-74.01")
    assert r.status_code == 200
    body = r.json()
    assert body["latitude"] == 40.71
    assert body["forecast"][0]["shortForecast"] == "Sunny"
