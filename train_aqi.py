"""
train_aqi.py
============
AIRWISE+ ML Pipeline — STEP 3: AQI Prediction Model

Target: AQI
Features: PM2_5, PM10, NO2, temperature, humidity, hour, day, month

Trains RandomForestRegressor and XGBRegressor, compares MAE/RMSE/R2,
saves the better model + a metrics report to ml/saved_models/.

Run:
    python train_aqi.py
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

from data_processing import load_and_prepare

FEATURES = ["PM2_5", "PM10", "NO2", "temperature", "humidity", "hour", "day", "month"]
TARGET = "AQI"

SAVE_DIR = os.path.join(os.path.dirname(__file__), "saved_models")


def evaluate(y_true, y_pred) -> dict:
    return {
        "MAE": round(mean_absolute_error(y_true, y_pred), 3),
        "RMSE": round(np.sqrt(mean_squared_error(y_true, y_pred)), 3),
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

    # Select better model by lowest RMSE
    best_name = min(results, key=lambda k: results[k]["RMSE"])
    best_model = rf if best_name == "RandomForest" else xgb
    print(f"\nBest model: {best_name} -> {results[best_name]}")

    os.makedirs(SAVE_DIR, exist_ok=True)
    model_path = os.path.join(SAVE_DIR, "aqi_model.joblib")
    joblib.dump({"model": best_model, "features": FEATURES, "model_type": best_name}, model_path)
    print(f"Saved best AQI model to {model_path}")

    metrics_path = os.path.join(SAVE_DIR, "aqi_metrics.json")
    with open(metrics_path, "w") as f:
        json.dump({"comparison": results, "selected_model": best_name, "features": FEATURES}, f, indent=2)
    print(f"Saved metrics report to {metrics_path}")

    # Feature importance (for transparency in the demo/report)
    importances = getattr(best_model, "feature_importances_", None)
    if importances is not None:
        fi = sorted(zip(FEATURES, importances), key=lambda t: -t[1])
        print("\nFeature importances:")
        for name, val in fi:
            print(f"  {name:12s}: {val:.4f}")


if __name__ == "__main__":
    main()
