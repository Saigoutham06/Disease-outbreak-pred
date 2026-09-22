"""Tests for FastAPI HTTP endpoints."""

import io
import pytest
from fastapi.testclient import TestClient
from api.app import app
from src.gateway.resolver import gateway_router


@pytest.fixture
def client():
    # Clear any residual dynamic state before each test
    gateway_router.clear_dynamic_dataset()
    return TestClient(app)


def test_api_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_api_context_default_mock(client):
    res = client.get("/api/context")
    assert res.status_code == 200
    data = res.json()
    assert data["source_type"] == "mock_fallback"
    assert not data["fallback_used"]


def test_api_analysis(client):
    res = client.get("/api/analysis")
    assert res.status_code == 200
    data = res.json()
    assert "kpis" in data
    assert "time_series" in data
    assert len(data["time_series"]) > 0


def test_api_model_info(client):
    res = client.get("/api/model/info")
    assert res.status_code == 200
    data = res.json()
    assert "best_algorithm" in data
    assert "test_metrics" in data


def test_api_predict(client):
    payload = {
        "location": "Hyderabad",
        "temperature": 29.5,
        "rainfall": 15.0,
        "humidity": 75.0,
        "previous_cases": 20.0
    }
    res = client.post("/api/predict", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["predicted_cases"] >= 0
    assert data["risk_category"] in ["Low", "Moderate", "High"]
    assert "academic predictive analytics prototype" in data["disclaimer"]


def test_api_upload_dynamic_lifecycle(client):
    csv_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-06-01,Kothagudem,33.0,12.0,70.0,40
2026-06-02,Kothagudem,34.0,10.0,68.0,42
2026-06-03,Kothagudem,32.5,15.0,75.0,48
2026-06-04,Kothagudem,35.0,8.0,65.0,38
2026-06-05,Kothagudem,33.5,14.0,72.0,45
2026-06-06,Kothagudem,34.5,11.0,69.0,44
"""
    files = {"file": ("kothagudem.csv", io.BytesIO(csv_bytes), "text/csv")}
    upload_res = client.post("/api/upload", files=files)
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["source_type"] == "user_upload"
    assert upload_data["dataset_name"] == "kothagudem.csv"

    # Context should now be dynamic
    ctx_res = client.get("/api/context")
    assert ctx_res.json()["source_type"] == "user_upload"

    # Predict should use dynamic model
    pred_res = client.post("/api/predict", json={
        "location": "Kothagudem",
        "temperature": 33.0,
        "rainfall": 12.0,
        "humidity": 70.0
    })
    assert pred_res.status_code == 200
    assert pred_res.json()["source_type"] == "user_upload"

    # Clear dynamic dataset
    clear_res = client.post("/api/clear")
    assert clear_res.status_code == 200
    assert client.get("/api/context").json()["source_type"] == "mock_fallback"
