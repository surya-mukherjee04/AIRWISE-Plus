"""
train_fog.py
============
AIRWISE+ ML Pipeline — STEP 4: Fog Prediction Model

Target: fog_amount (continuous, 0-1 scale in this dataset)
Features: temperature, humidity, PM2_5, PM10, NO2, AQI, hour, day, month

Trains RandomForestRegressor and XGBRegressor, compares MAE/RMSE/R2,
saves the better model. Also defines fog_amount -> category conversion
(LOW / MODERATE / HIGH / VERY HIGH) used by the risk engine and API.

NOTE: These category thresholds are a prototype convention chosen for
this project (quartile-based cut points on the 0-1 fog_amount scale).
They are NOT a claim of a medical, meteorological, or regulatory
standard — see AIRWISE_RISK_ENGINE docs.

Run:
    python train_fog.py
"""

import os
import json
import joblib
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

from data_processing import load_and_prepare, FOG_CATEGORY_BINS, FOG_CATEGORY_LABELS

FEATURES = ["temperature", "humidity", "PM2_5", "PM10", "NO2", "AQI", "hour", "day", "month"]
TARGET = "fog_amount"

SAVE_DIR = os.path.join(os.path.dirname(__file__), "saved_models")


def fog_value_to_category(value: float) -> str:
    """Convert a raw fog_amount prediction into a category label, using
    bins derived from this dataset's actual observed range (see
    data_processing.py FOG_CATEGORY_BINS) — not an assumed 0-1 scale."""
    value = max(0.0, min(FOG_CATEGORY_BINS[-1], value))
    for i in range(len(FOG_CATEGORY_BINS) - 1):
        hi = FOG_CATEGORY_BINS[i + 1]
        if value <= hi or i == len(FOG_CATEGORY_BINS) - 2:
            return FOG_CATEGORY_LABELS[i]
    return FOG_CATEGORY_LABELS[-1]


def evaluate(y_true, y_pred) -> dict:
    return {
        "MAE": round(mean_absolute_error(y_true, y_pred), 4),
        "RMSE": round(np.sqrt(mean_squared_error(y_true, y_pred)), 4),
        "R2": round(r2_score(y_true, y_pred), 4),
    }


def main():
    print("Loading and preparing dataset...")
    df = load_and_prepare()
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"Train rows: {len(X_train):,}  Test rows: {len(X_test):,}")

    results = {}

    print("\nTraining RandomForestRegressor...")
    rf = RandomForestRegressor(
        n_estimators=80, max_depth=10, min_samples_leaf=3,
        n_jobs=-1, random_state=42,
    )
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    results["RandomForest"] = evaluate(y_test, rf_pred)
    print(f"  RandomForest: {results['RandomForest']}")

    print("\nTraining XGBRegressor...")
    xgb = XGBRegressor(
        n_estimators=300, max_depth=6, learning_rate=0.08,
        subsample=0.9, colsample_bytree=0.9,
        random_state=42, n_jobs=-1,
    )
    xgb.fit(X_train, y_train)
    xgb_pred = xgb.predict(X_test)
    results["XGBoost"] = evaluate(y_test, xgb_pred)
    print(f"  XGBoost: {results['XGBoost']}")

    best_name = min(results, key=lambda k: results[k]["RMSE"])
    best_model = rf if best_name == "RandomForest" else xgb
    print(f"\nBest model: {best_name} -> {results[best_name]}")

    # Sanity-check categorical accuracy (predicted category vs actual category)
    best_pred = rf_pred if best_name == "RandomForest" else xgb_pred
    y_test_cat = [fog_value_to_category(v) for v in y_test]
    pred_cat = [fog_value_to_category(v) for v in best_pred]
    cat_accuracy = np.mean([a == b for a, b in zip(y_test_cat, pred_cat)])
    print(f"Category-level accuracy (LOW/MODERATE/HIGH/VERY HIGH): {cat_accuracy:.4f}")

    os.makedirs(SAVE_DIR, exist_ok=True)
    model_path = os.path.join(SAVE_DIR, "fog_model.joblib")
    joblib.dump({"model": best_model, "features": FEATURES, "model_type": best_name}, model_path)
    print(f"Saved best fog model to {model_path}")

    metrics_path = os.path.join(SAVE_DIR, "fog_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump(
            {
                "comparison": results,
                "selected_model": best_name,
                "category_accuracy": round(float(cat_accuracy), 4),
                "features": FEATURES,
                "category_bins": FOG_CATEGORY_BINS,
                "category_labels": FOG_CATEGORY_LABELS,
                "note": "Category thresholds are a prototype convention, not a scientific/regulatory standard.",
                "low_confidence_warning": (
                    results[best_name]["R2"] < 0.3
                ),
                "reliability_note": (
                    "R2 below 0.3 indicates the model explains little of the "
                    "variance in fog_amount using the available features "
                    "(temperature, humidity, pollutants, time). Predictions "
                    "should be treated as exploratory/low-confidence, not a "
                    "reliable fog forecast, until additional predictive "
                    "features (e.g. actual visibility/wind data) are available."
                ) if results[best_name]["R2"] < 0.3 else None,
            },
            f,
            indent=2,
        )
    print(f"Saved metrics report to {metrics_path}")


if __name__ == "__main__":
    main()
