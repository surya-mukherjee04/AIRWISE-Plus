"""
routes/history.py
==================
GET /api/history

Returns recent environmental readings, predictions, risk scores, and
route searches — powers the History screen (section 13) and dashboard
trend charts (section 21).
"""

import os
import sys
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from database.models import EnvironmentalReading, RiskScore, RouteRequest, RouteScore

router = APIRouter()


@router.get("/api/history")
def get_history(limit: int = Query(20, ge=1, le=200), db: Session = Depends(get_db)):
    readings = (
        db.query(EnvironmentalReading)
        .order_by(desc(EnvironmentalReading.created_at))
        .limit(limit)
        .all()
    )
    risk_scores = (
        db.query(RiskScore)
        .order_by(desc(RiskScore.created_at))
        .limit(limit)
        .all()
    )
    route_requests = (
        db.query(RouteRequest)
        .order_by(desc(RouteRequest.created_at))
        .limit(limit)
        .all()
    )

    def route_request_to_dict(rr: RouteRequest):
        scores = (
            db.query(RouteScore)
            .filter(RouteScore.request_id == rr.id)
            .all()
        )
        recommended = next((s for s in scores if s.is_recommended), None)
        return {
            "id": rr.id,
            "origin_label": rr.origin_label,
            "dest_label": rr.dest_label,
            "origin": {"lat": rr.origin_lat, "lon": rr.origin_lon},
            "destination": {"lat": rr.dest_lat, "lon": rr.dest_lon},
            "routing_source": rr.routing_source,
            "recommended_route": recommended.route_label if recommended else None,
            "created_at": rr.created_at.isoformat() + "Z",
        }

    return {
        "readings": [
            {
                "id": r.id,
                "lat": r.lat, "lon": r.lon,
                "pm2_5": r.pm2_5, "pm10": r.pm10, "no2": r.no2,
                "temperature": r.temperature, "humidity": r.humidity,
                "aqi": r.aqi, "fog_amount": r.fog_amount,
                "recorded_at": r.recorded_at.isoformat() + "Z",
            }
            for r in readings
        ],
        "risk_scores": [
            {
                "id": rs.id,
                "aqi_value": rs.aqi_value, "fog_value": rs.fog_value,
                "airwise_risk_score": rs.airwise_risk_score,
                "risk_category": rs.risk_category,
                "created_at": rs.created_at.isoformat() + "Z",
            }
            for rs in risk_scores
        ],
        "route_searches": [route_request_to_dict(rr) for rr in route_requests],
    }
