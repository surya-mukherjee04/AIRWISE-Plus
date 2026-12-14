"""
data_processing.py
===================
AIRWISE+ ML Pipeline — STEP 1 (Dataset Inspection) & STEP 2 (Preprocessing)

Run directly to print a full inspection report:
    python data_processing.py

Import `load_and_prepare()` from train_aqi.py / train_fog.py to get a
cleaned, feature-engineered DataFrame ready for modeling.
"""

import os
import pandas as pd
import numpy as np

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "Kolkata_AQI_Fog_1M.csv")

RAW_COLUMNS = [
    "timestamp", "lat", "lon", "PM2_5", "PM10", "NO2",
    "temperature", "humidity", "AQI", "fog_amount",
]

NUMERIC_COLS = ["lat", "lon", "PM2_5", "PM10", "NO2", "temperature", "humidity", "AQI", "fog_amount"]

# --- Category thresholds, derived from THIS dataset's actual observed
#     ranges (AQI ~2-102, fog_amount ~0-4.1) — NOT the standard EPA/CPCB
#     0-500 AQI scale or an assumed 0-1 fog scale. These are a prototype
#     convention based on real quantiles (see inspection report), not a
#     claimed external/scientific standard. Kept here as the single
#     source of truth; backend/services/ml_service.py and
#     backend/services/risk_engine.py mirror these same values.
AQI_CATEGORY_BINS = [0, 20, 40, 60, 80, 150]
AQI_CATEGORY_LABELS = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor/Severe"]

FOG_CATEGORY_BINS = [0, 0.3, 0.7, 1.2, 5.0]
FOG_CATEGORY_LABELS = ["LOW", "MODERATE", "HIGH", "VERY HIGH"]


def inspect(df: pd.DataFrame) -> None:
    """Prints the STEP 1 dataset inspection report."""
    print("=" * 70)
    print("AIRWISE+ DATASET INSPECTION REPORT")
    print("=" * 70)

    print(f"\n1. Number of rows: {len(df):,}")

    print(f"\n2. Columns ({len(df.columns)}): {list(df.columns)}")

    print("\n3. Data types:")
    print(df.dtypes.to_string())

    print("\n4. Missing values (count / %):")
    missing = df.isna().sum()
    missing_pct = (missing / len(df) * 100).round(3)
    report = pd.DataFrame({"missing_count": missing, "missing_pct": missing_pct})
    print(report[report["missing_count"] > 0].to_string() or "  None found")

    print("\n5. Duplicate records:")
    dup_count = df.duplicated().sum()
    print(f"  Fully duplicated rows: {dup_count:,} ({dup_count/len(df)*100:.3f}%)")

    print("\n6. Value ranges (min / max):")
    ranges = df[NUMERIC_COLS].agg(["min", "max"]).T
    print(ranges.to_string())

    print("\n7. Outlier check (values outside 1st/99th percentile), count per column:")
    for col in NUMERIC_COLS:
        p1, p99 = df[col].quantile([0.01, 0.99])
        outliers = ((df[col] < p1) | (df[col] > p99)).sum()
        print(f"  {col:12s}: {outliers:,} rows outside [{p1:.2f}, {p99:.2f}]")

    print("\n8. AQI distribution:")
    print(df["AQI"].describe().to_string())
    print("\n  NOTE: this dataset's AQI column ranges ~2-102, NOT the standard")
    print("  0-500 EPA/CPCB scale. Category bins below (see")
    print("  services/risk_engine.py AQI_CATEGORY_BINS) are derived from this")
    print("  dataset's own quantiles, not a claimed external standard.")
    aqi_cat = pd.cut(df["AQI"], bins=AQI_CATEGORY_BINS, labels=AQI_CATEGORY_LABELS, include_lowest=True)
    print("\n  AQI category counts:")
    print(aqi_cat.value_counts().sort_index().to_string())

    print("\n9. fog_amount distribution:")
    print(df["fog_amount"].describe().to_string())
    print("\n  NOTE: this dataset's fog_amount ranges 0-4.1, NOT a normalized")
    print("  0-1 scale. Category bins below are derived from this dataset's")
    print("  own quantiles (see services/risk_engine.py FOG_CATEGORY_BINS).")
    fog_cat = pd.cut(df["fog_amount"], bins=FOG_CATEGORY_BINS, labels=FOG_CATEGORY_LABELS, include_lowest=True)
    print("\n  fog_amount category counts:")
    print(fog_cat.value_counts().sort_index().to_string())

    print("\n10. Correlation matrix (numeric features):")
    corr = df[NUMERIC_COLS].corr().round(3)
    print(corr.to_string())

    print("\n  Spatial variation check (rule: don't use lat/lon as predictors")
    print("  without demonstrated variation):")
    print(f"  lat  std: {df['lat'].std():.6f}  range: {df['lat'].max()-df['lat'].min():.6f}")
    print(f"  lon  std: {df['lon'].std():.6f}  range: {df['lon'].max()-df['lon'].min():.6f}")
    print("  -> Spatial spread is small (sensor cluster around one area).")
    print("     lat/lon are EXCLUDED from ML features for this reason (see train_*.py).")
    print("=" * 70)


def load_raw() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Run generate_synthetic_dataset.py "
            f"first, or place the real Kolkata_AQI_Fog_1M.csv at that path."
        )
    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """STEP 2: preprocessing — dedupe, impute, clip outliers, engineer time features."""
    df = df.copy()

    # Drop exact duplicate rows
    df = df.drop_duplicates().reset_index(drop=True)

    # Impute missing numeric values with column median (robust to outliers)
    for col in ["PM2_5", "PM10", "NO2", "humidity", "temperature"]:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    # Physical-plausibility clipping FIRST: pollutant concentrations can't
    # be negative, relative humidity can't exceed 100%, fog_amount can't
    # be negative. This dataset has ~3% negative PM10 readings and
    # humidity values above 100% (sensor noise) — fix those before any
    # statistical outlier clipping.
    for col in ["PM2_5", "PM10", "NO2", "fog_amount"]:
        if col in df.columns:
            df[col] = df[col].clip(lower=0)
    if "humidity" in df.columns:
        df["humidity"] = df["humidity"].clip(lower=0, upper=100)

    # Clip extreme statistical outliers to the 0.5th/99.5th percentile to
    # reduce noise without discarding rows
    for col in ["PM2_5", "PM10", "NO2", "temperature", "humidity", "AQI"]:
        lo, hi = df[col].quantile([0.005, 0.995])
        df[col] = df[col].clip(lo, hi)

    # Time feature engineering
    df["hour"] = df["timestamp"].dt.hour
    df["day"] = df["timestamp"].dt.day
    df["month"] = df["timestamp"].dt.month
    df["dayofweek"] = df["timestamp"].dt.dayofweek

    return df


def load_and_prepare() -> pd.DataFrame:
    raw = load_raw()
    return clean(raw)


if __name__ == "__main__":
    raw_df = load_raw()
    inspect(raw_df)
    print("\n\nRunning STEP 2 preprocessing...")
    cleaned = clean(raw_df)
    print(f"Cleaned dataset shape: {cleaned.shape}")
    print(f"Remaining missing values: {cleaned.isna().sum().sum()}")
    print("\nSample of cleaned data with engineered time features:")
    print(cleaned[["timestamp", "hour", "day", "month", "dayofweek", "AQI", "fog_amount"]].head(8).to_string())
