"""
services/route_service.py
==========================
AIRWISE+ Route Retrieval + Smart Route Scoring (sections 5 & 22)

Two routing sources:
    1. OSRM (OpenStreetMap-based public routing server) — used when
       network access is available and DEMO_MODE is False.
    2. Synthetic demo-route generator — always available, no internet
       required. Used automatically when OSRM is unreachable/times out,
       or when DEMO_MODE=True (default for this prototype so the app
       "actually works" per rule 23 even without live connectivity).

IMPORTANT — spatial exposure honesty (rule 17):
    The dataset is concentrated around one geographic cluster and does
    NOT provide AQI/fog measurements for every road. This service does
    NOT pretend otherwise. Per-route "AQI exposure" and "fog risk" are
    produced by running the trained ML models with the CURRENT time
    features plus a small route-specific perturbation of the pollutant
    inputs (meant to represent "route B tends to run through a greener/
    less-congested corridor than route A" for demo purposes). This is
    clearly a simplification, not a claim of real per-road sensor
    coverage — the docstring and the API response both say so.

Traffic factor and energy efficiency are explicitly estimates (rule 22)
built from distance/duration, not measured fuel data.
"""

import os
import sys
import math
import random
import datetime
import httpx

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import settings
from services import ml_service
from services.risk_engine import fog_to_risk, aqi_to_risk

ROUTE_LABELS = ["A", "B", "C"]


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _fetch_osrm_routes(origin_lat, origin_lon, dest_lat, dest_lon):
    """Attempt to fetch real alternative routes from the public OSRM server.
    Returns a list of dicts with distance_km, duration_min, geometry — or
    None if unreachable/failed."""
    url = (
        f"{settings.OSRM_BASE_URL}/route/v1/driving/"
        f"{origin_lon},{origin_lat};{dest_lon},{dest_lat}"
        f"?alternatives=true&overview=full&geometries=geojson"
    )
    try:
        with httpx.Client(timeout=settings.ROUTING_TIMEOUT_SECONDS) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        if data.get("code") != "Ok" or not data.get("routes"):
            return None
        routes = []
        for r in data["routes"]:
            coords = r["geometry"]["coordinates"]  # [lon, lat] pairs
            geometry = [[c[1], c[0]] for c in coords]
            routes.append({
                "distance_km": round(r["distance"] / 1000, 2),
                "duration_min": round(r["duration"] / 60, 1),
                "geometry": geometry,
            })
        return routes
    except Exception as e:
        print(f"[route_service] OSRM fetch failed, falling back to demo routes: {e}")
        return None


def _generate_demo_routes(origin_lat, origin_lon, dest_lat, dest_lon, n_routes=2):
    """Generate n_routes plausible alternative routes with no internet
    dependency: straight-line base distance plus a detour factor and a
    midpoint jitter per route, so routes visibly differ (for demo mode)."""
    base_km = haversine_km(origin_lat, origin_lon, dest_lat, dest_lon)
    rng = random.Random(f"{origin_lat:.4f},{origin_lon:.4f}->{dest_lat:.4f},{dest_lon:.4f}")

    routes = []
    detour_factors = [1.15, 1.30, 1.45][:n_routes]
    for i, detour in enumerate(detour_factors):
        distance_km = round(base_km * detour, 2)
        avg_speed_kmph = rng.uniform(18, 32)  # urban traffic-adjusted speed
        duration_min = round(distance_km / avg_speed_kmph * 60, 1)

        mid_lat = (origin_lat + dest_lat) / 2 + rng.uniform(-0.01, 0.01) * (i + 1)
        mid_lon = (origin_lon + dest_lon) / 2 + rng.uniform(-0.01, 0.01) * (i + 1)
        geometry = [[origin_lat, origin_lon], [mid_lat, mid_lon], [dest_lat, dest_lon]]

        routes.append({
            "distance_km": distance_km,
            "duration_min": duration_min,
            "geometry": geometry,
        })
    return routes


def _estimate_route_environment(route: dict, route_index: int, base_hour: int, base_day: int, base_month: int):
    """Estimate per-route AQI exposure and fog risk using the trained models,
    perturbing inputs slightly per route to simulate differing corridors.
    See module docstring for the honesty caveat on spatial coverage."""
    rng = random.Random(f"env-{route_index}-{route['distance_km']}")

    # Base "current" pollutant levels (demo baseline; in IOT_LIVE mode these
    # would come from the latest ingested sensor reading instead).
    base_pm25 = 85.0
    base_pm10 = 140.0
    base_no2 = 35.0
    base_temp = 24.0
    base_humidity = 65.0

    # Longer/more congested-looking routes (more detour) get a mild pollution
    # penalty to reflect more time-in-traffic exposure; shorter/emptier
    # routes get a mild bonus. This is a demo heuristic, not measured data.
    detour_penalty = (route_index) * rng.uniform(8, 22)
    pm25 = max(5.0, base_pm25 + detour_penalty + rng.uniform(-5, 5))
    pm10 = max(10.0, base_pm10 + detour_penalty * 1.4 + rng.uniform(-8, 8))
    no2 = max(2.0, base_no2 + detour_penalty * 0.5 + rng.uniform(-3, 3))

    aqi_pred = ml_service.predict_aqi(
        pm2_5=pm25, pm10=pm10, no2=no2, temperature=base_temp, humidity=base_humidity,
        hour=base_hour, day=base_day, month=base_month,
    )
    fog_pred = ml_service.predict_fog(
        temperature=base_temp, humidity=base_humidity, pm2_5=pm25, pm10=pm10, no2=no2,
        aqi=aqi_pred["predicted_aqi"], hour=base_hour, day=base_day, month=base_month,
    )

    # Simulated traffic factor (0-1, higher=worse): scales with duration
    # relative to distance (slower average speed => more congestion), plus
    # small randomness. Clearly an estimate (rule 22).
    avg_speed = route["distance_km"] / (route["duration_min"] / 60) if route["duration_min"] > 0 else 30
    traffic_factor = max(0.05, min(1.0, 1 - (avg_speed / 40)))

    return {
        "avg_aqi_exposure": aqi_pred["predicted_aqi"],
        "aqi_category": aqi_pred["category"],
        "predicted_fog_amount": fog_pred["predicted_fog_amount"],
        "fog_category": fog_pred["category"],
        "traffic_factor": round(traffic_factor, 3),
    }


def _energy_efficiency_label(distance_km: float, duration_min: float, traffic_factor: float) -> str:
    """Estimate-only energy/fuel-efficiency label. NOT measured fuel data (rule 22)."""
    avg_speed = distance_km / (duration_min / 60) if duration_min > 0 else 0
    # Efficient mid-range urban speed ~25-40 kmph; too slow (traffic) or
    # too fast (highway, more distance) both reduce the simple efficiency proxy.
    if traffic_factor > 0.6 or distance_km > 15:
        return "POOR"
    elif traffic_factor > 0.35:
        return "MODERATE"
    else:
        return "GOOD"


def score_routes(origin_lat, origin_lon, dest_lat, dest_lon, origin_label=None, dest_label=None):
    """Main entry point: fetch/generate routes, estimate environment per
    route, compute transparent scores, and return the full comparison."""
    now = datetime.datetime.utcnow()

    routes = None
    routing_source = "demo"
    if not settings.DEMO_MODE:
        routes = _fetch_osrm_routes(origin_lat, origin_lon, dest_lat, dest_lon)
        if routes:
            routing_source = "osrm"

    if not routes:
        routes = _generate_demo_routes(origin_lat, origin_lon, dest_lat, dest_lon, n_routes=2)
        routing_source = "demo"

    # Normalize distance/energy sub-scores across the candidate set (0=best,1=worst)
    max_distance = max(r["distance_km"] for r in routes) or 1.0
    min_distance = min(r["distance_km"] for r in routes)

    scored = []
    for idx, route in enumerate(routes):
        env = _estimate_route_environment(route, idx, now.hour, now.day, now.month)
        energy_label = _energy_efficiency_label(route["distance_km"], route["duration_min"], env["traffic_factor"])

        pollution_subscore = aqi_to_risk(env["avg_aqi_exposure"]) / 100  # 0-1
        fog_subscore = fog_to_risk(env["predicted_fog_amount"]) / 100    # 0-1
        traffic_subscore = env["traffic_factor"]                         # 0-1
        distance_range = (max_distance - min_distance) or 1.0
        energy_subscore = (route["distance_km"] - min_distance) / distance_range  # 0-1, relative

        total_score = (
            settings.WEIGHT_POLLUTION * pollution_subscore
            + settings.WEIGHT_FOG * fog_subscore
            + settings.WEIGHT_TRAFFIC * traffic_subscore
            + settings.WEIGHT_ENERGY * energy_subscore
        )

        scored.append({
            "route_label": ROUTE_LABELS[idx] if idx < len(ROUTE_LABELS) else str(idx),
            "distance_km": route["distance_km"],
            "duration_min": route["duration_min"],
            "geometry": route["geometry"],
            "avg_aqi_exposure": env["avg_aqi_exposure"],
            "aqi_exposure_level": env["aqi_category"],
            "fog_risk_level": env["fog_category"],
            "traffic_factor": env["traffic_factor"],
            "energy_efficiency": energy_label,
            "pollution_score": round(pollution_subscore, 3),
            "fog_score": round(fog_subscore, 3),
            "traffic_score": round(traffic_subscore, 3),
            "energy_score": round(energy_subscore, 3),
            "total_route_score": round(total_score, 4),
        })

    # Lower total_route_score = better. Mark the best one recommended.
    best_idx = min(range(len(scored)), key=lambda i: scored[i]["total_route_score"])
    for i, r in enumerate(scored):
        if i == best_idx:
            r["is_recommended"] = True
            r["recommendation_label"] = "BEST ROUTE"
            r["explanation"] = (
                f"Route {r['route_label']} is recommended: lower combined pollution "
                f"({r['aqi_exposure_level']}), fog risk ({r['fog_risk_level']}), and "
                f"traffic/energy impact than the alternative(s), even though it may not "
                f"always be the shortest option."
            )
        else:
            worse_reasons = []
            if r["pollution_score"] > scored[best_idx]["pollution_score"]:
                worse_reasons.append("higher pollution exposure")
            if r["fog_score"] > scored[best_idx]["fog_score"]:
                worse_reasons.append("higher fog risk")
            if r["traffic_score"] > scored[best_idx]["traffic_score"]:
                worse_reasons.append("more traffic")
            if r["energy_score"] > scored[best_idx]["energy_score"]:
                worse_reasons.append("lower energy efficiency")
            reason_text = ", ".join(worse_reasons) if worse_reasons else "a higher combined risk score"
            r["is_recommended"] = False
            r["recommendation_label"] = "AVOID" if r["total_route_score"] > scored[best_idx]["total_route_score"] * 1.3 else "OK"
            r["explanation"] = f"Route {r['route_label']} scores worse due to: {reason_text}."

    return {
        "routing_source": routing_source,
        "origin": {"lat": origin_lat, "lon": origin_lon, "label": origin_label},
        "destination": {"lat": dest_lat, "lon": dest_lon, "label": dest_label},
        "weights_used": {
            "pollution": settings.WEIGHT_POLLUTION,
            "fog": settings.WEIGHT_FOG,
            "traffic": settings.WEIGHT_TRAFFIC,
            "energy": settings.WEIGHT_ENERGY,
        },
        "routes": scored,
        "note": (
            "Per-route AQI/fog exposure is estimated using the trained AIRWISE "
            "models with route-specific input perturbation, not per-road sensor "
            "coverage. Energy efficiency is a distance/time-based estimate, not "
            "measured fuel consumption."
        ),
    }
