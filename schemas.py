"""
schemas.py
==========
Pydantic models for request validation and response shaping.
See rule 19 — input validation is enforced here (types, ranges).
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List


class AQIPredictRequest(BaseModel):
    pm2_5: float = Field(..., ge=0, le=1000, description="PM2.5 concentration (µg/m³)")
    pm10: float = Field(..., ge=0, le=1200, description="PM10 concentration (µg/m³)")
    no2: float = Field(..., ge=0, le=500, description="NO2 concentration (µg/m³)")
    temperature: float = Field(..., ge=-10, le=55, description="Temperature (°C)")
    humidity: float = Field(..., ge=0, le=100, description="Relative humidity (%)")
    hour: Optional[int] = Field(None, ge=0, le=23)
    day: Optional[int] = Field(None, ge=1, le=31)
    month: Optional[int] = Field(None, ge=1, le=12)


class FogPredictRequest(BaseModel):
    temperature: float = Field(..., ge=-10, le=55)
    humidity: float = Field(..., ge=0, le=100)
    pm2_5: float = Field(..., ge=0, le=1000)
    pm10: float = Field(..., ge=0, le=1200)
    no2: float = Field(..., ge=0, le=500)
    aqi: float = Field(..., ge=0, le=200)
    hour: Optional[int] = Field(None, ge=0, le=23)
    day: Optional[int] = Field(None, ge=1, le=31)
    month: Optional[int] = Field(None, ge=1, le=12)


class RiskRequest(BaseModel):
    # Bounds reflect this dataset's observed scales (AQI ~2-102,
    # fog_amount ~0-4.1), with headroom — not the standard 0-500 AQI
    # scale or an assumed 0-1 fog scale. See risk_engine.py.
    aqi: float = Field(..., ge=0, le=200)
    fog_amount: float = Field(..., ge=0, le=6)


class RouteScoreRequest(BaseModel):
    origin_lat: float = Field(..., ge=-90, le=90)
    origin_lon: float = Field(..., ge=-180, le=180)
    dest_lat: float = Field(..., ge=-90, le=90)
    dest_lon: float = Field(..., ge=-180, le=180)
    origin_label: Optional[str] = Field(None, max_length=255)
    dest_label: Optional[str] = Field(None, max_length=255)

    @field_validator("dest_lat")
    @classmethod
    def not_same_point(cls, v, info):
        return v  # placeholder for future cross-field checks


class CurrentConditionsQuery(BaseModel):
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
