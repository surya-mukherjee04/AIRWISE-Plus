"""
main.py
=======
AIRWISE+ Backend — FastAPI application entrypoint.

Run (from the backend/ directory):
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

Then visit http://localhost:8000/docs for interactive API docs (Swagger UI).
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.db import init_db
from routes import conditions, predictions, risk, routes_api, history
from services import ml_service

app = FastAPI(
    title="AIRWISE+ API",
    description=(
        "AI-Powered Health-Aware & Fog-Aware Smart Mobility backend. "
        "Provides AQI/fog prediction, the AIRWISE environmental risk "
        "engine, and route scoring. Environmental risk output is a "
        "prototype travel indicator, NOT medical advice."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(conditions.router, tags=["Current Conditions"])
app.include_router(predictions.router, tags=["Predictions"])
app.include_router(risk.router, tags=["Risk Engine"])
app.include_router(routes_api.router, tags=["Route Scoring"])
app.include_router(history.router, tags=["History"])


@app.on_event("startup")
def on_startup():
    init_db()
    print(f"[startup] APP_MODE={settings.APP_MODE}  DEMO_MODE={settings.DEMO_MODE}")
    print(f"[startup] ML models ready: {ml_service.is_ready()}")
    if not ml_service.is_ready():
        print("[startup] WARNING: ML models not loaded — run ml/train_aqi.py and "
              "ml/train_fog.py, then restart the server.")


@app.get("/")
def root():
    return {
        "app": "AIRWISE+",
        "status": "running",
        "app_mode": settings.APP_MODE,
        "demo_mode": settings.DEMO_MODE,
        "models_loaded": ml_service.is_ready(),
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "models_loaded": ml_service.is_ready(),
        "app_mode": settings.APP_MODE,
    }
