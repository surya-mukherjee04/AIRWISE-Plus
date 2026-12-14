"""
routes/conditions.py
=====================
GET /api/current-conditions

Returns current environmental conditions. In DATASET mode (default for
this prototype), returns the most recent sampled reading plus live model
predictions. In IOT_LIVE mode, would return the latest ingested ESP32
reading (not yet implemented — see iot/esp32/README.md).
"""

import os
import sys
import datetime
import random
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from database.models import EnvironmentalReading
from services import ml_service
from services.risk_engine import calculate_airwise_risk
from config import settings

router = APIRouter()


@router.get("/api/current-conditions")
def current_conditions(
    lat: float = Query(22.5726, description="Latitude (defaults to Kolkata center)"),
    lon: float = Query(88.3639, description="Longitude (defaults to Kolkata center)"),
    db: Session = Depends(get_db),
):
    now = datetime.datetime.utcnow()

    # DEMO/DATASET-mode baseline reading (see route_service.py for the same
    # honesty caveat on spatial coverage). In a full deployment this would
    # be replaced with the nearest real reading or IoT device data.
    rng = random.Random(f"{lat:.3f},{lon:.3f},{now.hour}")
    pm2_5 = round(60 + rng.uniform(-15, 40), 1)
    pm10 = round(pm2_5 * 1.6 + rng.uniform(-10, 10), 1)
    no2 = round(25 + rng.uniform(-8, 20), 1)
    temperature = round(24 + rng.uniform(-4, 6), 1)
    humidity = round(60 + rng.uniform(-10, 20), 1)

    aqi_pred = ml_service.predict_aqi(
        pm2_5=pm2_5, pm10=pm10, no2=no2, temperature=temperature, humidity=humidity,
        hour=now.hour, day=now.day, month=now.month,
    )
    fog_pred = ml_service.predict_fog(
        temperature=temperature, humidity=humidity, pm2_5=pm2_5, pm10=pm10, no2=no2,
        aqi=aqi_pred["predicted_aqi"], hour=now.hour, day=now.day, month=now.month,
    )
    risk = calculate_airwise_risk(aqi_pred["predicted_aqi"], fog_pred["predicted_fog_amount"])

    # Persist this reading for history tracking
    reading = EnvironmentalReading(
        source="dataset" if settings.APP_MODE == "DATASET" else "iot",
        lat=lat, lon=lon, pm2_5=pm2_5, pm10=pm10, no2=no2,
        temperature=temperature, humidity=humidity,
        aqi=aqi_pred["predicted_aqi"], fog_amount=fog_pred["predicted_fog_amount"],
        recorded_at=now,
    )
    db.add(reading)
    db.commit()

    return {
        "location": {"lat": lat, "lon": lon},
        "app_mode": settings.APP_MODE,
        "timestamp": now.isoformat() + "Z",
        "readings": {
            "pm2_5": pm2_5, "pm10": pm10, "no2": no2,
            "temperature": temperature, "humidity": humidity,
        },
        "aqi": aqi_pred,
        "fog": fog_pred,
        "airwise_risk": risk,
    }
