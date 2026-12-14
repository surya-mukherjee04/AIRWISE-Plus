"""
services/risk_engine.py
========================
AIRWISE Risk Engine (section 4 of spec)

Combines predicted/current AQI and fog level into a single transparent
"AIRWISE Risk Score". The scoring logic is intentionally simple and
fully visible here (no black-box model) so it can be explained in a
presentation/report.

*** THIS IS AN ENVIRONMENTAL TRAVEL-RISK SCORE FOR THIS PROTOTYPE. ***
*** IT IS NOT A MEDICAL DIAGNOSIS OR MEDICAL ADVICE.               ***

Scoring method
--------------
1. AQI Risk (0-100): piecewise-linear mapping of AQI to a 0-100 risk
   score, using breakpoints derived from THIS TRAINING DATASET's own
   observed AQI range (~2-102) — not the standard 0-500 EPA/CPCB scale.
   If you retrain on a dataset with a different AQI scale/definition,
   update AQI_RISK_BINS below to match its observed range.
2. Fog Risk (0-100): fog_amount mapped via breakpoints derived from
   this dataset's observed fog_amount range (~0-4.1), not an assumed
   0-1 normalized scale.
3. AIRWISE Risk Score = 0.6 * AQI_Risk + 0.4 * Fog_Risk
   (AQI weighted higher because it's typically a more sustained/chronic
   exposure factor for a commute than a single trip's fog risk; both
   weights are constants defined below and can be changed).
4. The combined 0-100 score is bucketed into LOW / MODERATE / HIGH / VERY HIGH.

Kept in sync with ml/data_processing.py's AQI_CATEGORY_BINS /
FOG_CATEGORY_BINS, the source of truth used at training time.
"""

AQI_RISK_WEIGHT = 0.6
FOG_RISK_WEIGHT = 0.4

RISK_CATEGORY_BINS = [0, 25, 50, 75, 100]
RISK_CATEGORY_LABELS = ["LOW", "MODERATE", "HIGH", "VERY HIGH"]

# Breakpoints match ml/data_processing.py AQI_CATEGORY_BINS / FOG_CATEGORY_BINS
AQI_RISK_BINS = [0, 20, 40, 60, 80, 150]
FOG_RISK_BINS = [0, 0.3, 0.7, 1.2, 5.0]
RISK_POINTS = [0, 25, 50, 75, 100]


def aqi_to_risk(aqi: float) -> float:
    """Map raw AQI to a 0-100 risk score via this dataset's own AQI
    quantile breakpoints (see module docstring)."""
    aqi = max(0.0, min(AQI_RISK_BINS[-1], aqi))
    risk_points = RISK_POINTS + [100]
    return float(_interp(aqi, AQI_RISK_BINS, risk_points))


def fog_to_risk(fog_amount: float) -> float:
    """Map fog_amount to a 0-100 risk score via this dataset's own fog
    quantile breakpoints (see module docstring)."""
    fog_amount = max(0.0, min(FOG_RISK_BINS[-1], fog_amount))
    risk_points = RISK_POINTS + [100]
    return round(float(_interp(fog_amount, FOG_RISK_BINS, risk_points)), 2)


def _interp(x, xp, fp):
    # simple linear interpolation without requiring numpy at call sites
    for i in range(len(xp) - 1):
        if xp[i] <= x <= xp[i + 1]:
            t = (x - xp[i]) / (xp[i + 1] - xp[i]) if xp[i + 1] != xp[i] else 0
            return fp[i] + t * (fp[i + 1] - fp[i])
    return fp[-1]


def risk_score_to_category(score: float) -> str:
    for i in range(len(RISK_CATEGORY_BINS) - 1):
        lo, hi = RISK_CATEGORY_BINS[i], RISK_CATEGORY_BINS[i + 1]
        if lo <= score <= hi:
            return RISK_CATEGORY_LABELS[i]
    return RISK_CATEGORY_LABELS[-1]


def calculate_airwise_risk(aqi: float, fog_amount: float) -> dict:
    """Compute the full AIRWISE risk breakdown for a given AQI + fog reading."""
    aqi_risk = round(aqi_to_risk(aqi), 2)
    fog_risk = round(fog_to_risk(fog_amount), 2)
    combined = round(AQI_RISK_WEIGHT * aqi_risk + FOG_RISK_WEIGHT * fog_risk, 2)
    category = risk_score_to_category(combined)

    if category == "LOW":
        advisory = "Conditions look favorable for travel."
    elif category == "MODERATE":
        advisory = "Consider a route with lower pollution and fog exposure if available."
    elif category == "HIGH":
        advisory = "Pollution and/or fog exposure is elevated. Prefer a lower-risk route where possible."
    else:
        advisory = "Environmental conditions indicate elevated travel risk. Reduce time outdoors where practical and prefer the lowest-risk route available."

    return {
        "aqi_input": aqi,
        "fog_input": fog_amount,
        "aqi_risk_component": aqi_risk,
        "fog_risk_component": fog_risk,
        "airwise_risk_score": combined,
        "risk_category": category,
        "advisory": advisory,
        "weights_used": {"aqi_weight": AQI_RISK_WEIGHT, "fog_weight": FOG_RISK_WEIGHT},
        "disclaimer": (
            "This AIRWISE risk score is a prototype environmental/travel "
            "indicator developed for this project. It is NOT a medical "
            "diagnosis and should not be used as medical advice."
        ),
    }
