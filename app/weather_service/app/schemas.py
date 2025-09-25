from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ForecastPeriod(BaseModel):
    name: str
    startTime: Optional[str]
    endTime: Optional[str]
    detailedForecast: Optional[str]
    temperature: Optional[float]
    temperatureUnit: Optional[str]
    windSpeed: Optional[str]
    windDirection: Optional[str]
    shortForecast: Optional[str]
    probabilityOfPrecipitation: Optional[dict] = None

class WeatherResponse(BaseModel):
    request_id: int
    location_input: str
    resolved_location: str
    latitude: float
    longitude: float
    forecast: List[ForecastPeriod]
    duration_ms: int

class RequestLogOut(BaseModel):
    id: int
    created_at: datetime
    location_raw: str
    resolved_name: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    client_ip: Optional[str]
    user_agent: Optional[str]
    status: str
    error_message: Optional[str]
    duration_ms: Optional[int]

    class Config:
        from_attributes = True
