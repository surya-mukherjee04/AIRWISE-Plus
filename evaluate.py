"""
evaluate.py
===========
AIRWISE+ ML Pipeline — STEP 5 wrap-up: consolidated model report.

Reads the metrics JSON files saved by train_aqi.py and train_fog.py and
prints/saves a single combined report. Run this after both training
scripts have been run at least once.

Run:
    python evaluate.py
"""

import os
import json

SAVE_DIR = os.path.join(os.path.dirname(__file__), "saved_models")


def main():
    aqi_metrics_path = os.path.join(SAVE_DIR, "aqi_metrics.json")
    fog_metrics_path = os.path.join(SAVE_DIR, "fog_metrics.json")

    if not (os.path.exists(aqi_metrics_path) and os.path.exists(fog_metrics_path)):
        raise FileNotFoundError(
            "Run train_aqi.py and train_fog.py first to generate metrics files."
        )

    with open(aqi_metrics_path) as f:
        aqi_metrics = json.load(f)
    with open(fog_metrics_path) as f:
        fog_metrics = json.load(f)

    report = {
        "aqi_model": aqi_metrics,
        "fog_model": fog_metrics,
    }

    print("=" * 70)
    print("AIRWISE+ MODEL EVALUATION SUMMARY")
    print("=" * 70)
    print("\nAQI MODEL")
    print(f"  Selected: {aqi_metrics['selected_model']}")
    for name, m in aqi_metrics["comparison"].items():
        print(f"  {name:14s} MAE={m['MAE']:>7}  RMSE={m['RMSE']:>7}  R2={m['R2']:>7}")

    print("\nFOG MODEL")
    print(f"  Selected: {fog_metrics['selected_model']}")
    for name, m in fog_metrics["comparison"].items():
        print(f"  {name:14s} MAE={m['MAE']:>7}  RMSE={m['RMSE']:>7}  R2={m['R2']:>7}")
    print(f"  Category-level accuracy: {fog_metrics['category_accuracy']}")

    print("\nBoth models are saved in ml/saved_models/ and are loaded once by")
    print("the FastAPI backend at startup (no retraining per request).")
    print("=" * 70)

    with open(os.path.join(SAVE_DIR, "combined_report.json"), "w") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    main()
