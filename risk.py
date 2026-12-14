"""
routes/risk.py
===============
POST /api/risk

Computes the AIRWISE environmental risk score from AQI + fog inputs.
"""

import os
import sys
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from database.models import RiskScore
from schemas import RiskRequest
from services.risk_engine import calculate_airwise_risk

router = APIRouter()


@router.post("/api/risk")
def risk_endpoint(payload: RiskRequest, db: Session = Depends(get_db)):
    result = calculate_airwise_risk(payload.aqi, payload.fog_amount)

    db.add(RiskScore(
        aqi_value=payload.aqi,
        fog_value=payload.fog_amount,
        aqi_risk_component=result["aqi_risk_component"],
        fog_risk_component=result["fog_risk_component"],
        airwise_risk_score=result["airwise_risk_score"],
        risk_category=result["risk_category"],
    ))
    db.commit()
    return result
