"""
generate_synthetic_dataset.py
==============================
AIRWISE+ — SYNTHETIC DATASET GENERATOR

*** THIS DATA IS 100% SYNTHETIC — NOT REAL SENSOR DATA ***

Purpose:
    You do not yet have the real `Kolkata_AQI_Fog_1M.csv` file loaded into
    this environment. To let development proceed (ML training, backend,
    mobile app) before the real file is available, this script generates a
    dataset with the SAME SCHEMA and plausible seasonal/diurnal structure
    for Kolkata:

        timestamp, lat, lon, PM2_5, PM10, NO2, temperature, humidity, AQI, fog_amount

    The generation logic encodes generally-known facts about Kolkata's
    climate (winter fog season, monsoon humidity, pollution worse in
    winter mornings/evenings) so the synthetic data is *plausible* for
    development/testing — but it is NOT measured data and must not be
    presented as such in any report, demo narration, or dashboard copy.

Swapping in the real dataset:
    Once you have the real `Kolkata_AQI_Fog_1M.csv`, place it at
    ml/data/Kolkata_AQI_Fog_1M.csv and re-run:
        python ml/data_processing.py
        python ml/train_aqi.py
        python ml/train_fog.py
    No other code changes are required — the pipeline reads whichever
    CSV is present at that path and doesn't care whether it's real or
    synthetic, but the docs/UI should be updated to remove "DEMO/SYNTHETIC"
    labels once real data is in use.

Usage:
    python generate_synthetic_dataset.py --rows 100000
"""

import argparse
import os
import numpy as np
import pandas as pd

# Kolkata approximate bounding box (small spatial spread, matches the real
# dataset's description of being concentrated around one geographic area —
# see PROJECT RULE 17: don't over-rely on lat/lon as predictors if variation
# is small).
LAT_CENTER, LON_CENTER = 22.5726, 88.3639
SPATIAL_JITTER_DEG = 0.03  # ~3km jitter, intentionally small


def generate(n_rows: int, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    start = pd.Timestamp("2023-01-01 00:00:00")
    # Irregular-ish but monotonic timestamps, ~1 reading per few minutes on average
    minutes_offsets = np.sort(rng.integers(1, 5, size=n_rows)).cumsum()
    # regenerate as random gaps instead of sorted (sorted made them all same-ish)
    gaps = rng.integers(1, 6, size=n_rows)
    minutes_offsets = np.cumsum(gaps)
    timestamps = start + pd.to_timedelta(minutes_offsets, unit="m")

    hour = timestamps.hour.values
    month = timestamps.month.values
    day = timestamps.day.values
    day_of_year = timestamps.dayofyear.values

    # --- Season signal: Kolkata winter (Nov-Feb) = worse AQI & more fog,
    #     Monsoon (Jun-Sep) = high humidity, cleaner air (rain washout)
    winter_factor = np.clip(np.cos((month - 1) / 12 * 2 * np.pi), 0, 1)  # peaks ~Jan
    monsoon_factor = np.clip(np.sin((month - 6) / 12 * 2 * np.pi + 1), 0, 1)

    # --- Diurnal signal: pollution peaks at morning/evening rush hours
    rush_factor = (
        np.exp(-((hour - 8) ** 2) / 8) + np.exp(-((hour - 19) ** 2) / 8)
    )
    rush_factor = rush_factor / rush_factor.max()

    # --- Base pollutant levels with seasonal + diurnal + noise
    PM2_5 = (
        45
        + 90 * winter_factor
        + 35 * rush_factor
        - 20 * monsoon_factor
        + rng.normal(0, 12, n_rows)
    )
    PM2_5 = np.clip(PM2_5, 5, 500)

    PM10 = PM2_5 * rng.uniform(1.4, 1.9, n_rows) + rng.normal(0, 10, n_rows)
    PM10 = np.clip(PM10, 10, 600)

    NO2 = (
        20
        + 35 * rush_factor
        + 15 * winter_factor
        - 8 * monsoon_factor
        + rng.normal(0, 6, n_rows)
    )
    NO2 = np.clip(NO2, 2, 200)

    # --- Temperature: Kolkata seasonal cycle, hottest Apr-May, coolest Dec-Jan
    temperature = (
        26
        + 8 * np.sin((day_of_year - 100) / 365 * 2 * np.pi)
        + 3 * np.sin((hour - 15) / 24 * 2 * np.pi)
        + rng.normal(0, 1.5, n_rows)
    )
    temperature = np.clip(temperature, 8, 45)

    # --- Humidity: high in monsoon, lower in winter afternoons
    humidity = (
        55
        + 30 * monsoon_factor
        + 10 * winter_factor * np.exp(-((hour - 6) ** 2) / 10)  # winter morning fog humidity
        - 10 * np.sin((hour - 15) / 24 * 2 * np.pi)
        + rng.normal(0, 5, n_rows)
    )
    humidity = np.clip(humidity, 20, 100)

    # --- AQI: derived mainly from PM2.5/PM10/NO2 (US EPA-ish nonlinear breakpoints, simplified)
    def pm25_to_aqi(pm):
        # simplified piecewise-linear approximation of AQI from PM2.5 (not official EPA table)
        bins = [0, 30, 60, 90, 120, 250, 380, 500]
        aqis = [0, 50, 100, 200, 300, 400, 450, 500]
        return np.interp(pm, bins, aqis)

    AQI = pm25_to_aqi(PM2_5) * 0.7 + (NO2 / 200 * 500) * 0.15 + (PM10 / 600 * 500) * 0.15
    AQI = AQI + rng.normal(0, 8, n_rows)
    AQI = np.clip(AQI, 5, 500)

    # --- Fog amount (0-1 scale): winter mornings, high humidity, low temperature, low wind proxy
    fog_amount = (
        0.55 * winter_factor
        + 0.35 * np.exp(-((hour - 6) ** 2) / 6)  # early morning peak
        + 0.15 * (humidity - 50) / 50
        - 0.15 * (temperature - 15) / 30
        + rng.normal(0, 0.08, n_rows)
    )
    fog_amount = np.clip(fog_amount, 0, 1)

    lat = LAT_CENTER + rng.normal(0, SPATIAL_JITTER_DEG, n_rows)
    lon = LON_CENTER + rng.normal(0, SPATIAL_JITTER_DEG, n_rows)

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "lat": lat.round(5),
            "lon": lon.round(5),
            "PM2_5": PM2_5.round(2),
            "PM10": PM10.round(2),
            "NO2": NO2.round(2),
            "temperature": temperature.round(2),
            "humidity": humidity.round(2),
            "AQI": AQI.round(1),
            "fog_amount": fog_amount.round(3),
        }
    )

    # Inject a small % of missing values and a handful of duplicates,
    # mirroring realistic sensor data imperfections (and giving the
    # dataset-inspection step in Step 1 something real to report on).
    for col in ["PM2_5", "PM10", "NO2", "humidity"]:
        missing_idx = rng.choice(n_rows, size=int(0.002 * n_rows), replace=False)
        df.loc[missing_idx, col] = np.nan

    dup_idx = rng.choice(n_rows, size=int(0.001 * n_rows), replace=False)
    df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)

    df = df.sample(frac=1.0, random_state=seed).sort_values("timestamp").reset_index(drop=True)
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument(
        "--out",
        type=str,
        default=os.path.join(os.path.dirname(__file__), "data", "Kolkata_AQI_Fog_1M.csv"),
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df = generate(args.rows)
    df.to_csv(args.out, index=False)
    print(f"[SYNTHETIC DATA] Wrote {len(df):,} rows to {args.out}")
    print("Reminder: this file is SYNTHETIC. Replace with the real")
    print("Kolkata_AQI_Fog_1M.csv when available — same path, same schema.")
