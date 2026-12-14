"""Tests for SMOP V5 Etiological & Pathogen Surveillance Intelligence (EPSI)."""

import pytest
from fastapi.testclient import TestClient
from api.app import app
from src.v5.pathogen import PathogenRegistry, PathogenIntelligenceEngine


@pytest.fixture
def client():
    return TestClient(app)


def test_pathogen_registry_loading():
    """Verify that local biological pathogen knowledge base loads properly."""
    records = PathogenRegistry.load()
    assert len(records) >= 8
    ids = [r["id"] for r in records]
    assert "dengue" in ids
    assert "malaria" in ids
    assert "covid19" in ids
    assert "cholera" in ids
    assert "nipah" in ids
    assert "novel_pathogen_x" in ids


def test_pathogen_query_matching():
    """Verify intelligent matching from filenames or disease keywords."""
    p_dengue = PathogenRegistry.find_by_query("kolkata_dengue_2022.csv")
    assert p_dengue["id"] == "dengue"
    assert "Aedes" in p_dengue["primary_vector"]

    p_covid = PathogenRegistry.find_by_query("sars_cov2_surveillance.xlsx")
    assert p_covid["id"] == "covid19"
    assert p_covid["baseline_r0"]["max"] >= 3.0

    p_unknown = PathogenRegistry.find_by_query("unidentified_outbreak_cluster.csv")
    assert p_unknown["id"] == "novel_pathogen_x"


def test_pathogen_intelligence_endpoint(client):
    """Verify GET /api/pathogen/intelligence on active dataset."""
    res = client.get("/api/pathogen/intelligence")
    assert res.status_code == 200
    data = res.json()
    assert "pathogen" in data
    assert "empirical_rt" in data
    assert "growth_rate_per_day" in data
    assert "anomaly_detected" in data
    assert "alert_title" in data
    assert "alert_message" in data
    assert "epidemiological_summary" in data


def test_pathogen_transmission_anomaly_detection():
    """Verify that anomalous transmission surges trigger CRITICAL alerts."""
    # Rapid exponential surge: 10 -> 20 -> 50 -> 150 -> 400 cases in 5 days
    surge_series = [
        {"date": "2026-08-01", "cases": 10},
        {"date": "2026-08-02", "cases": 20},
        {"date": "2026-08-03", "cases": 50},
        {"date": "2026-08-04", "cases": 150},
        {"date": "2026-08-05", "cases": 400},
    ]

    intel = PathogenIntelligenceEngine.analyze("dengue_outbreak.csv", surge_series)
    assert intel.empirical_rt > 2.5
    assert intel.anomaly_detected is True
    assert intel.anomaly_severity == "CRITICAL"
    assert "ANOMALOUS TRANSMISSION ACCELERATION" in intel.alert_title
    assert intel.doubling_time_days is not None
    assert intel.doubling_time_days < 5.0  # Fast doubling


def test_pathogen_controlled_transmission():
    """Verify that decelerating caseload exhibits sub-1.0 reproduction number."""
    # Contracting outbreak: 100 -> 80 -> 60 -> 40 -> 20 cases
    controlled_series = [
        {"date": "2026-08-01", "cases": 100},
        {"date": "2026-08-02", "cases": 80},
        {"date": "2026-08-03", "cases": 60},
        {"date": "2026-08-04", "cases": 40},
        {"date": "2026-08-05", "cases": 20},
    ]

    intel = PathogenIntelligenceEngine.analyze("malaria_data.csv", controlled_series)
    assert intel.empirical_rt < 1.0
    assert intel.anomaly_detected is False
    assert "Decelerating" in intel.alert_title


def test_pathogen_registry_endpoint(client):
    """Verify GET /api/pathogen/registry returns biological pathogen profiles."""
    res = client.get("/api/pathogen/registry")
    assert res.status_code == 200
    records = res.json()
    assert isinstance(records, list)
    assert len(records) >= 8
    first = records[0]
    assert "id" in first
    assert "name" in first
    assert "min" in first["baseline_r0"]
    assert "max" in first["baseline_r0"]


def test_pathogen_intelligence_explicit_pathogen_id(client):
    """Verify GET /api/pathogen/intelligence?pathogen_id=nipah overrides filename matching."""
    res = client.get("/api/pathogen/intelligence?pathogen_id=nipah")
    assert res.status_code == 200
    data = res.json()
    assert data["pathogen"]["id"] == "nipah"


def test_pathogen_weekly_time_series_delta_t():
    """Verify weekly time series computes delta_t in real calendar days instead of row count."""
    weekly_series = [
        {"date": "2026-08-01", "cases": 100},
        {"date": "2026-08-08", "cases": 120},
        {"date": "2026-08-15", "cases": 180},
        {"date": "2026-08-22", "cases": 240},
    ]
    intel = PathogenIntelligenceEngine.analyze("covid19_weekly.csv", weekly_series)
    # Over 14 calendar days between window midpoints, doubling (110 -> 210) gives r ~ 0.046/day, Rt ~ 1.24
    # If treated as 2 consecutive days, r would be ~ 0.32/day and Rt > 2.6.
    assert intel.empirical_rt < 1.5
    assert intel.growth_rate_per_day < 0.1
