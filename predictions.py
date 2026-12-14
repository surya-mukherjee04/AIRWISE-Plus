"""
routes/predictions.py
======================
POST /api/predict/aqi
POST /api/predict/fog

Loads-once, predicts-many — see rule 14. Models are loaded at
services.ml_service import time, not per-request.
"""

import os
import sys
import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from database.models import Prediction
from schemas import AQIPredictRequest, FogPredictRequest
from services import ml_service

router = APIRouter()


def _now_parts(hour, day, month):
    now = datetime.datetime.utcnow()
    return (hour if hour is not None else now.hour,
            day if day is not None else now.day,
            month if month is not None else now.month)


@router.post("/api/predict/aqi")
def predict_aqi_endpoint(payload: AQIPredictRequest, db: Session = Depends(get_db)):
    if not ml_service.is_ready():
        raise HTTPException(status_code=503, detail="AQI model not loaded. Train the model first (ml/train_aqi.py).")

    hour, day, month = _now_parts(payload.hour, payload.day, payload.month)
    result = ml_service.predict_aqi(
        pm2_5=payload.pm2_5, pm10=payload.pm10, no2=payload.no2,
        temperature=payload.temperature, humidity=payload.humidity,
        hour=hour, day=day, month=month,
    )

    db.add(Prediction(
        prediction_type="aqi",
        input_features=payload.model_dump(),
        predicted_value=result["predicted_aqi"],
        category=result["category"],
        model_type=result["model_type"],
    ))
    db.commit()
    return result


@router.post("/api/predict/fog")
def predict_fog_endpoint(payload: FogPredictRequest, db: Session = Depends(get_db)):
    if not ml_service.is_ready():
        raise HTTPException(status_code=503, detail="Fog model not loaded. Train the model first (ml/train_fog.py).")

    hour, day, month = _now_parts(payload.hour, payload.day, payload.month)
    result = ml_service.predict_fog(
        temperature=payload.temperature, humidity=payload.humidity,
        pm2_5=payload.pm2_5, pm10=payload.pm10, no2=payload.no2, aqi=payload.aqi,
        hour=hour, day=day, month=month,
    )

    db.add(Prediction(
        prediction_type="fog",
        input_features=payload.model_dump(),
        predicted_value=result["predicted_fog_amount"],
        category=result["category"],
        model_type=result["model_type"],
    ))
    db.commit()
    return result
