from fastapi import FastAPI, Request, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import time

from app.database import get_db, init_db
from app import models, schemas
from app.weather import resolve_location, fetch_todays_weather
from app.utils import get_client_ip

app = FastAPI(title="NOAA Weather Microservice")

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/{location}", response_model=schemas.WeatherResponse)
def get_weather_for_location(location: str, request: Request, db: Session = Depends(get_db)):
    started = time.time()
    client_ip = get_client_ip(request)
    user_agent = request.headers.get("user-agent", "")

    req = models.RequestLog(location_raw=location, client_ip=client_ip, user_agent=user_agent, status="PENDING")
    db.add(req)
    db.commit()
    db.refresh(req)

    try:
        lat, lon, resolved_name = resolve_location(location)
        forecast = fetch_todays_weather(lat, lon)

        duration_ms = int((time.time() - started) * 1000)
        req.status = "SUCCESS"
        req.lat = lat
        req.lon = lon
        req.resolved_name = resolved_name
        req.duration_ms = duration_ms
        db.commit()

        return schemas.WeatherResponse(
            request_id=req.id,
            location_input=location,
            resolved_location=resolved_name,
            latitude=lat,
            longitude=lon,
            forecast=forecast,
            duration_ms=duration_ms,
        )
    except Exception as e:
        req.status = "ERROR"
        req.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=502, detail=f"Weather lookup failed: {e}")

@app.get("/requests", response_model=List[schemas.RequestLogOut])
def get_recent_requests(limit: int = Query(25, ge=1, le=200), db: Session = Depends(get_db)):
    rows = db.query(models.RequestLog).order_by(models.RequestLog.id.desc()).limit(limit).all()
    return [schemas.RequestLogOut.from_orm(r) for r in rows]

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": f"Internal error: {exc}"})
