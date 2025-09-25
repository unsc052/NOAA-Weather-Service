from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime
from app.database import Base

class RequestLog(Base):
    __tablename__ = "request_logs"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    location_raw = Column(String, nullable=False)
    resolved_name = Column(String, nullable=True)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    client_ip = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    status = Column(String, nullable=False, index=True)
    error_message = Column(String, nullable=True)
    duration_ms = Column(Integer, nullable=True)
