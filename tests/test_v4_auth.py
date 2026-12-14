"""Tests for SMOP V4 Application Layer: Authentication, Multi-tenant Isolation, and History."""

import io
import pytest
from fastapi.testclient import TestClient
from api.app import app
from src.v4.database import engine, Base, SessionLocal
from src.v4.models import User, Dataset, ProcessingRun, PredictionRun
from src.v4.user_resolver import user_gateway_manager


@pytest.fixture(autouse=True)
def clean_db_and_resolver():
    """Ensure a clean database and reset resolver state before each test."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(PredictionRun).delete()
        db.query(ProcessingRun).delete()
        db.query(Dataset).delete()
        db.query(User).delete()
        db.commit()
    finally:
        db.close()
    
    user_gateway_manager.clear_all()
    yield
    user_gateway_manager.clear_all()


@pytest.fixture
def client():
    return TestClient(app)


def test_user_registration(client):
    payload = {
        "email": "researcher@lab.org",
        "password": "securepassword123",
        "full_name": "Dr. Smith"
    }
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == "researcher@lab.org"
    assert data["user"]["full_name"] == "Dr. Smith"
    assert "id" in data["user"]


def test_user_registration_duplicate_email(client):
    payload = {
        "email": "duplicate@lab.org",
        "password": "password123",
        "full_name": "First Register"
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    # Second register should fail with 409 Conflict
    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 409
    assert "already registered" in res2.json()["detail"]


def test_user_registration_invalid_password(client):
    payload = {
        "email": "short@lab.org",
        "password": "123",  # Under 6 chars
        "full_name": "Short Pwd"
    }
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code in [400, 422]


def test_user_login_success(client):
    client.post("/api/auth/register", json={
        "email": "user@test.org",
        "password": "mysecretpassword",
        "full_name": "Test User"
    })

    login_res = client.post("/api/auth/login", json={
        "email": "user@test.org",
        "password": "mysecretpassword"
    })
    assert login_res.status_code == 200
    data = login_res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "user@test.org"


def test_user_login_invalid_password(client):
    client.post("/api/auth/register", json={
        "email": "user@test.org",
        "password": "correctpassword",
        "full_name": "Test User"
    })

    login_res = client.post("/api/auth/login", json={
        "email": "user@test.org",
        "password": "wrongpassword"
    })
    assert login_res.status_code == 401
    assert "Invalid email or password" in login_res.json()["detail"]


def test_user_login_nonexistent_user(client):
    login_res = client.post("/api/auth/login", json={
        "email": "nobody@test.org",
        "password": "password"
    })
    assert login_res.status_code == 401


def test_auth_me_endpoint(client):
    # Register and login
    client.post("/api/auth/register", json={
        "email": "authme@test.org",
        "password": "password123",
        "full_name": "Auth Me"
    })
    token = client.post("/api/auth/login", json={
        "email": "authme@test.org",
        "password": "password123"
    }).json()["access_token"]

    # Valid token
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "authme@test.org"

    # Missing token
    unauth_res = client.get("/api/auth/me")
    assert unauth_res.status_code == 401

    # Invalid token
    invalid_res = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"})
    assert invalid_res.status_code == 401


def test_multi_tenant_workspace_isolation(client):
    """Verify that User A and User B have strictly isolated datasets and workspaces."""
    # 1. Register User A and User B
    client.post("/api/auth/register", json={"email": "usera@lab.org", "password": "password123", "full_name": "User A"})
    token_a = client.post("/api/auth/login", json={"email": "usera@lab.org", "password": "password123"}).json()["access_token"]

    client.post("/api/auth/register", json={"email": "userb@lab.org", "password": "password123", "full_name": "User B"})
    token_b = client.post("/api/auth/login", json={"email": "userb@lab.org", "password": "password123"}).json()["access_token"]

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 2. User A uploads a custom CSV dataset
    csv_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-06-01,Kothagudem,33.0,12.0,70.0,40
2026-06-02,Kothagudem,34.0,10.0,68.0,42
2026-06-03,Kothagudem,32.5,15.0,75.0,48
2026-06-04,Kothagudem,35.0,8.0,65.0,38
2026-06-05,Kothagudem,33.5,14.0,72.0,45
2026-06-06,Kothagudem,34.5,11.0,69.0,44
"""

    upload_res = client.post(
        "/api/upload",
        files={"file": ("usera_outbreak.csv", io.BytesIO(csv_bytes), "text/csv")},
        headers=headers_a
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["source_type"] == "user_upload"
    assert upload_data["dataset_name"] == "usera_outbreak.csv"

    # 3. User A lists datasets: sees 1 dataset
    datasets_a = client.get("/api/datasets", headers=headers_a).json()
    assert len(datasets_a["datasets"]) == 1
    assert datasets_a["datasets"][0]["filename"] == "usera_outbreak.csv"
    dataset_a_id = datasets_a["datasets"][0]["id"]

    # 4. User B lists datasets: sees 0 datasets (isolation!)
    datasets_b = client.get("/api/datasets", headers=headers_b).json()
    assert len(datasets_b["datasets"]) == 0
    assert datasets_b["active_dataset_id"] is None

    # 5. User B tries to delete User A's dataset: gets 404 (isolation!)
    del_res = client.delete(f"/api/datasets/{dataset_a_id}", headers=headers_b)
    assert del_res.status_code == 404

    # 6. User A inspects /api/context: active dataset is usera_outbreak.csv
    ctx_a = client.get("/api/context", headers=headers_a).json()
    assert ctx_a["source_type"] == "user_upload"
    assert ctx_a["dataset_name"] == "usera_outbreak.csv"

    # 7. User B inspects /api/context: default mock fallback (not User A's data!)
    ctx_b = client.get("/api/context", headers=headers_b).json()
    assert ctx_b["source_type"] == "mock_fallback"

    # 8. User A deletes their dataset
    del_res_a = client.delete(f"/api/datasets/{dataset_a_id}", headers=headers_a)
    assert del_res_a.status_code == 200

    # User A's context reverts to mock fallback
    ctx_a_reverted = client.get("/api/context", headers=headers_a).json()
    assert ctx_a_reverted["source_type"] == "mock_fallback"


def test_prediction_history_isolation(client):
    """Verify that predictions made by authenticated users are saved to their private history."""
    # Register & Login User A and User B
    client.post("/api/auth/register", json={"email": "pred_a@lab.org", "password": "password123"})
    token_a = client.post("/api/auth/login", json={"email": "pred_a@lab.org", "password": "password123"}).json()["access_token"]

    client.post("/api/auth/register", json={"email": "pred_b@lab.org", "password": "password123"})
    token_b = client.post("/api/auth/login", json={"email": "pred_b@lab.org", "password": "password123"}).json()["access_token"]

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A runs a prediction
    pred_payload = {
        "location": "Sector 4",
        "temperature": 28.0,
        "rainfall": 10.0,
        "humidity": 65.0,
        "previous_cases": 12.0
    }
    pred_res = client.post("/api/predict", json=pred_payload, headers=headers_a)
    assert pred_res.status_code == 200

    # User A checks history: 1 record
    history_a = client.get("/api/predictions/history", headers=headers_a).json()
    assert history_a["total_count"] == 1
    assert history_a["predictions"][0]["location"] == "Sector 4"

    # User B checks history: 0 records
    history_b = client.get("/api/predictions/history", headers=headers_b).json()
    assert history_b["total_count"] == 0
