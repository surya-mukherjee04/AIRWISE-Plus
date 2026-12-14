"""
config.py
=========
AIRWISE+ Backend Configuration

All configurable values are loaded from environment variables (via a .env
file in development). NOTHING here is a hard-coded secret/API key — see
rule 19 (API Security & Validation).

Copy `.env.example` to `.env` and adjust values as needed.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _get_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _get_float(name: str, default: float) -> float:
    val = os.getenv(name)
    return float(val) if val is not None else default


class Settings:
    # --- App mode ---
    # DATASET mode: predictions come from the trained ML models over
    #   user-supplied / demo sensor-shaped input.
    # IOT_LIVE mode: reserved for when a real ESP32 device is streaming
    #   live readings to /api/iot/ingest (not yet implemented in this
    #   prototype — architecture is ready, see iot/esp32/README.md).
    APP_MODE: str = os.getenv("APP_MODE", "DATASET")  # DATASET | IOT_LIVE
    DEMO_MODE: bool = _get_bool("DEMO_MODE", True)

    # --- Server ---
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")

    # --- Database ---
    # Prototype default: local SQLite file (zero setup). Swap
    # DATABASE_URL to a postgres:// URL to use PostgreSQL without any
    # code changes (SQLAlchemy handles both).
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./airwise.db")

    # --- ML model paths ---
    ML_MODELS_DIR: str = os.getenv(
        "ML_MODELS_DIR",
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml", "saved_models"),
    )

    # --- Routing service ---
    # Public OSRM demo server used for real routing geometry when network
    # access is available. Falls back to synthetic multi-route generation
    # in DEMO_MODE or if this is unreachable — see services/route_service.py
    OSRM_BASE_URL: str = os.getenv("OSRM_BASE_URL", "https://router.project-osrm.org")
    ROUTING_TIMEOUT_SECONDS: float = _get_float("ROUTING_TIMEOUT_SECONDS", 6.0)

    # --- Route scoring weights (configurable, sum need not be 1.0 —
    #     they're relative weights on normalized 0-1 sub-scores) ---
    WEIGHT_POLLUTION: float = _get_float("WEIGHT_POLLUTION", 0.35)
    WEIGHT_FOG: float = _get_float("WEIGHT_FOG", 0.30)
    WEIGHT_TRAFFIC: float = _get_float("WEIGHT_TRAFFIC", 0.15)
    WEIGHT_ENERGY: float = _get_float("WEIGHT_ENERGY", 0.20)


settings = Settings()
