"""
routes/routes_api.py
=====================
POST /api/routes/score

The MAIN FEATURE endpoint (section 5) — takes origin/destination, returns
scored + ranked route alternatives with a clear recommendation.
"""

import os
import sys
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db import get_db
from database.models import RouteRequest, RouteScore
from schemas import RouteScoreRequest
from services.route_service import score_routes

router = APIRouter()


@router.post("/api/routes/score")
def routes_score_endpoint(payload: RouteScoreRequest, db: Session = Depends(get_db)):
    result = score_routes(
        origin_lat=payload.origin_lat, origin_lon=payload.origin_lon,
        dest_lat=payload.dest_lat, dest_lon=payload.dest_lon,
        origin_label=payload.origin_label, dest_label=payload.dest_label,
    )

    req_row = RouteRequest(
        origin_lat=payload.origin_lat, origin_lon=payload.origin_lon,
        dest_lat=payload.dest_lat, dest_lon=payload.dest_lon,
        origin_label=payload.origin_label, dest_label=payload.dest_label,
        routing_source=result["routing_source"],
    )
    db.add(req_row)
    db.flush()  # get req_row.id before commit

    for r in result["routes"]:
        db.add(RouteScore(
            request_id=req_row.id,
            route_label=r["route_label"],
            distance_km=r["distance_km"],
            duration_min=r["duration_min"],
            geometry=r["geometry"],
            avg_aqi_exposure=r["avg_aqi_exposure"],
            aqi_exposure_level=r["aqi_exposure_level"],
            fog_risk_level=r["fog_risk_level"],
            traffic_factor=r["traffic_factor"],
            energy_efficiency=r["energy_efficiency"],
            pollution_score=r["pollution_score"],
            fog_score=r["fog_score"],
            traffic_score=r["traffic_score"],
            energy_score=r["energy_score"],
            total_route_score=r["total_route_score"],
            is_recommended=1 if r["is_recommended"] else 0,
            recommendation_label=r["recommendation_label"],
            explanation=r["explanation"],
        ))
    db.commit()

    result["request_id"] = req_row.id
    return result
