"""
services/ml_service.py
=======================
Loads the trained AQI and fog models ONCE (at import / app startup) and
exposes prediction functions. The backend never retrains on request —
see rule 14.

If saved models aren't found, raises a clear error at startup rather
than failing silently on the first prediction request.
"""

import os
import sys
import json
import joblib
import numpy as np
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings

AQI_MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "aqi_model.joblib")
FOG_MODEL_PATH = os.path.join(settings.ML_MODELS_DIR, "fog_model.joblib")

# Category thresholds derived from the actual training dataset's observed
# ranges (AQI ~2-102, fog_amount ~0-4.1) — NOT the standard EPA/CPCB 0-500
# AQI scale or an assumed 0-1 fog scale. Kept in sync with
# ml/data_processing.py, the source of truth used at training time.
FOG_CATEGORY_BINS = [0, 0.3, 0.7, 1.2, 5.0]
FOG_CATEGORY_LABELS = ["LOW", "MODERATE", "HIGH", "VERY HIGH"]

AQI_CATEGORY_BINS = [0, 20, 40, 60, 80, 150]
AQI_CATEGORY_LABELS = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor/Severe"]


class ModelNotLoadedError(RuntimeError):
    pass


_aqi_bundle = None
_fog_bundle = None


def _load_models():
    global _aqi_bundle, _fog_bundle
    if not os.path.exists(AQI_MODEL_PATH):
        raise ModelNotLoadedError(
            f"AQI model not found at {AQI_MODEL_PATH}. Run `python ml/train_aqi.py` first."
        )
    if not os.path.exists(FOG_MODEL_PATH):
        raise ModelNotLoadedError(
            f"Fog model not found at {FOG_MODEL_PATH}. Run `python ml/train_fog.py` first."
        )
    _aqi_bundle = joblib.load(AQI_MODEL_PATH)
    _fog_bundle = joblib.load(FOG_MODEL_PATH)
    print(f"[ml_service] Loaded AQI model ({_aqi_bundle['model_type']}) and "
          f"fog model ({_fog_bundle['model_type']}) into memory.")

    fog_metrics_path = os.path.join(settings.ML_MODELS_DIR, "fog_metrics.json")
    if os.path.exists(fog_metrics_path):
        with open(fog_metrics_path) as f:
            fog_metrics = json.load(f)
        global FOG_LOW_CONFIDENCE
        FOG_LOW_CONFIDENCE = bool(fog_metrics.get("low_confidence_warning"))
        if FOG_LOW_CONFIDENCE:
            print("[ml_service] WARNING: fog model has low R^2 "
                  f"({fog_metrics['comparison'][fog_metrics['selected_model']]['R2']}). "
                  "Fog predictions are exploratory/low-confidence — see fog_metrics.json.")


def fog_value_to_category(value: float) -> str:
    value = max(0.0, min(FOG_CATEGORY_BINS[-1], value))
    for i in range(len(FOG_CATEGORY_BINS) - 1):
        hi = FOG_CATEGORY_BINS[i + 1]
        if value <= hi or i == len(FOG_CATEGORY_BINS) - 2:
            return FOG_CATEGORY_LABELS[i]
    return FOG_CATEGORY_LABELS[-1]


def aqi_value_to_category(value: float) -> str:
    for i in range(len(AQI_CATEGORY_BINS) - 1):
        lo, hi = AQI_CATEGORY_BINS[i], AQI_CATEGORY_BINS[i + 1]
        if lo <= value <= hi:
            return AQI_CATEGORY_LABELS[i]
    return AQI_CATEGORY_LABELS[-1]


def predict_aqi(pm2_5: float, pm10: float, no2: float, temperature: float,
                 humidity: float, hour: int, day: int, month: int) -> dict:
    if _aqi_bundle is None:
        _load_models()
    model = _aqi_bundle["model"]
    features = _aqi_bundle["features"]
    row = pd.DataFrame([{
        "PM2_5": pm2_5, "PM10": pm10, "NO2": no2,
        "temperature": temperature, "humidity": humidity,
        "hour": hour, "day": day, "month": month,
    }])[features]
    pred = float(model.predict(row)[0])
    pred = max(0.0, pred)
    return {
        "predicted_aqi": round(pred, 1),
        "category": aqi_value_to_category(pred),
        "model_type": _aqi_bundle["model_type"],
    }


FOG_LOW_CONFIDENCE = None  # populated at load time from fog_metrics.json


def predict_fog(temperature: float, humidity: float, pm2_5: float, pm10: float,
                 no2: float, aqi: float, hour: int, day: int, month: int) -> dict:
    if _fog_bundle is None:
        _load_models()
    model = _fog_bundle["model"]
    features = _fog_bundle["features"]
    row = pd.DataFrame([{
        "temperature": temperature, "humidity": humidity,
        "PM2_5": pm2_5, "PM10": pm10, "NO2": no2, "AQI": aqi,
        "hour": hour, "day": day, "month": month,
    }])[features]
    pred = float(model.predict(row)[0])
    pred = max(0.0, min(FOG_CATEGORY_BINS[-1], pred))
    result = {
        "predicted_fog_amount": round(pred, 3),
        "category": fog_value_to_category(pred),
        "model_type": _fog_bundle["model_type"],
    }
    if FOG_LOW_CONFIDENCE:
        result["low_confidence_warning"] = (
            "This fog model has low predictive power (R^2 well under typical "
            "usability thresholds) given the available features. Treat this "
            "prediction as exploratory, not a reliable forecast."
        )
    return result


def is_ready() -> bool:
    return _aqi_bundle is not None and _fog_bundle is not None


# Load eagerly at import time so failures surface at startup, not on first request.
try:
    _load_models()
except ModelNotLoadedError as e:
    print(f"[ml_service] WARNING: {e}")
