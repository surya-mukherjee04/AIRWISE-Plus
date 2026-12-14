# AIRWISE+ — Future IoT Integration (ESP32)

This prototype ships in **DATASET mode**: the backend uses the trained
ML models over dataset-shaped/demo input. This document describes how
to wire up a physical ESP32 sensor node later, without changing the
app's core architecture.

## Target architecture

```
ESP32 (PM2.5/PM10 sensor, temp/humidity sensor, optical fog/visibility sensor)
   |
   |  Wi-Fi (HTTP POST, JSON)
   v
Backend API  ->  /api/iot/ingest   (NOT YET IMPLEMENTED — see below)
   |
   v
Database  (environmental_readings table, source="iot")
   |
   v
ML Prediction  (services/ml_service.py — same trained models, unchanged)
   |
   v
AIRWISE Risk Engine  (services/risk_engine.py — unchanged)
   |
   v
Mobile App  (same screens — GET /api/current-conditions would read the
             latest IoT-sourced reading instead of generating a demo one)
```

## What's already in place

- `database/models.py` — `EnvironmentalReading.source` already accepts
  `"iot"` as a value alongside `"dataset"` and `"demo"`.
- `config.py` — `APP_MODE` environment variable already toggles between
  `DATASET` and `IOT_LIVE` (the live branch just isn't implemented yet).
- The ML models and risk engine are sensor-source-agnostic: they only
  need PM2.5, PM10, NO2, temperature, humidity as numeric inputs,
  regardless of where those numbers came from.

## What to add when the ESP32 is ready

1. **New endpoint** `POST /api/iot/ingest` in a new `routes/iot.py`:
   accepts `{device_id, lat, lon, pm2_5, pm10, no2, temperature,
   humidity, timestamp}`, validates ranges (reuse patterns from
   `schemas.py`), and writes an `EnvironmentalReading` with
   `source="iot"`.
2. **Simple auth**: since this endpoint would be internet-facing, add
   a device API key/header check (e.g. a shared secret in an env var,
   compared with `secrets.compare_digest`) before accepting writes —
   don't hardcode the key in ESP32 firmware source control; use the
   device's own secure storage or a build-time secret.
3. **Update `GET /api/current-conditions`** to prefer the most recent
   `iot`-sourced reading near the requested lat/lon (within some
   radius and time window) when `APP_MODE=IOT_LIVE`, falling back to
   the current demo/dataset behavior if no recent IoT reading exists.
4. **ESP32 firmware** (not included in this prototype — hardware not
   yet available per the project brief): read sensors on a timer,
   POST JSON to `/api/iot/ingest` over Wi-Fi, retry with backoff on
   failure, and keep a small local buffer if offline.

## Why this wasn't built now

Section 16 of the spec explicitly scopes physical ESP32 integration as
a *future* step ("Later I will connect an ESP32..."), and section 23
requires that every current button perform a real action — so this
prototype's `/api/current-conditions` always returns a working demo
reading via the trained models rather than a stub `/api/iot/ingest`
endpoint with no hardware ever calling it.
