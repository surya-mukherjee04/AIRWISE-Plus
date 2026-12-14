"""
database/models.py
===================
AIRWISE+ Database Schema (SQLAlchemy ORM)

Prototype default is SQLite (zero setup, see config.DATABASE_URL). The
same models work unchanged against PostgreSQL by changing DATABASE_URL.

Tables:
    environmental_readings  - raw/demo sensor readings (dataset or IoT source)
    predictions             - saved AQI/fog model predictions
    route_requests          - user origin/destination search requests
    route_scores            - per-route computed scores for a request
    risk_scores             - AIRWISE risk score snapshots
"""

import datetime
from sqlalchemy import (
    Column, Integer, Float, String, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


def utcnow():
    return datetime.datetime.utcnow()


class EnvironmentalReading(Base):
    """A single environmental reading — either sampled from the dataset,
    entered in demo mode, or (future) pushed by an ESP32 device."""
    __tablename__ = "environmental_readings"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(20), default="dataset")  # dataset | demo | iot
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    pm2_5 = Column(Float, nullable=False)
    pm10 = Column(Float, nullable=False)
    no2 = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    aqi = Column(Float, nullable=True)          # measured/dataset AQI if known
    fog_amount = Column(Float, nullable=True)   # measured/dataset fog if known
    recorded_at = Column(DateTime, default=utcnow)
    created_at = Column(DateTime, default=utcnow)


class Prediction(Base):
    """A saved AQI or fog model prediction (audit trail / history)."""
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    prediction_type = Column(String(10), nullable=False)  # 'aqi' | 'fog'
    input_features = Column(JSON, nullable=False)
    predicted_value = Column(Float, nullable=False)
    category = Column(String(20), nullable=True)  # for fog: LOW/MODERATE/HIGH/VERY HIGH
    model_type = Column(String(30), nullable=True)  # RandomForest | XGBoost
    created_at = Column(DateTime, default=utcnow)


class RiskScore(Base):
    """AIRWISE environmental risk score snapshot."""
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)
    aqi_value = Column(Float, nullable=False)
    fog_value = Column(Float, nullable=False)
    aqi_risk_component = Column(Float, nullable=False)
    fog_risk_component = Column(Float, nullable=False)
    airwise_risk_score = Column(Float, nullable=False)
    risk_category = Column(String(20), nullable=False)  # LOW/MODERATE/HIGH/VERY HIGH
    created_at = Column(DateTime, default=utcnow)


class RouteRequest(Base):
    """A user's origin -> destination route search."""
    __tablename__ = "route_requests"

    id = Column(Integer, primary_key=True, index=True)
    origin_lat = Column(Float, nullable=False)
    origin_lon = Column(Float, nullable=False)
    dest_lat = Column(Float, nullable=False)
    dest_lon = Column(Float, nullable=False)
    origin_label = Column(String(255), nullable=True)
    dest_label = Column(String(255), nullable=True)
    routing_source = Column(String(20), default="demo")  # osrm | demo
    created_at = Column(DateTime, default=utcnow)

    scores = relationship("RouteScore", back_populates="request", cascade="all, delete-orphan")


class RouteScore(Base):
    """A single candidate route's computed score, tied to a RouteRequest."""
    __tablename__ = "route_scores"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("route_requests.id"), nullable=False)
    route_label = Column(String(10), nullable=False)  # 'A', 'B', 'C'...
    distance_km = Column(Float, nullable=False)
    duration_min = Column(Float, nullable=False)
    geometry = Column(JSON, nullable=True)  # list of [lat, lon] points

    avg_aqi_exposure = Column(Float, nullable=False)
    aqi_exposure_level = Column(String(20), nullable=False)
    fog_risk_level = Column(String(20), nullable=False)
    traffic_factor = Column(Float, nullable=False)   # 0-1, higher = worse
    energy_efficiency = Column(String(20), nullable=False)  # POOR/MODERATE/GOOD

    pollution_score = Column(Float, nullable=False)
    fog_score = Column(Float, nullable=False)
    traffic_score = Column(Float, nullable=False)
    energy_score = Column(Float, nullable=False)
    total_route_score = Column(Float, nullable=False)  # lower = better

    is_recommended = Column(Integer, default=0)  # 1 = recommended (SQLite has no bool)
    recommendation_label = Column(String(20), nullable=False)  # BEST ROUTE / AVOID / OK
    explanation = Column(Text, nullable=True)

    created_at = Column(DateTime, default=utcnow)

    request = relationship("RouteRequest", back_populates="scores")
