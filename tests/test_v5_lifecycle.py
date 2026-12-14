"""Tests for SMOP V5 Lifecycle: Disk Persistence, Activation, LRU Cache, and Surveillance Exports."""

import io
import os
import pytest
from fastapi.testclient import TestClient
from api.app import app
from src.v4.database import engine, Base, SessionLocal
from src.v4.models import User, Dataset, ProcessingRun, PredictionRun
from src.v4.user_resolver import user_gateway_manager, UserGatewayManager
from src.v4.service import DatasetService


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


def test_v5_dataset_disk_persistence_and_reactivation(client):
    """Verify that uploaded datasets are stored to disk and can be reactivated."""
    # 1. Register & login
    client.post("/api/auth/register", json={"email": "researcher@cdc.gov", "password": "password123", "full_name": "CDC Lead"})
    token = client.post("/api/auth/login", json={"email": "researcher@cdc.gov", "password": "password123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Upload first dataset (Kothagudem)
    csv1 = (
        "date,location,temperature,rainfall,humidity,disease_cases\n"
        "2026-06-01,Kothagudem,33.0,12.0,70.0,40\n"
        "2026-06-02,Kothagudem,34.0,10.0,68.0,42\n"
        "2026-06-03,Kothagudem,32.5,15.0,75.0,48\n"
        "2026-06-04,Kothagudem,35.0,8.0,65.0,38\n"
        "2026-06-05,Kothagudem,33.5,14.0,72.0,45\n"
        "2026-06-06,Kothagudem,34.5,11.0,69.0,44\n"
    ).encode("utf-8")

    res1 = client.post("/api/upload", files={"file": ("kothagudem_june.csv", io.BytesIO(csv1), "text/csv")}, headers=headers)
    assert res1.status_code == 200
    ds1_id = client.get("/api/datasets", headers=headers).json()["datasets"][0]["id"]

    # 3. Upload second dataset (Warangal)
    csv2 = (
        "date,location,temperature,rainfall,humidity,disease_cases\n"
        "2026-07-01,Warangal,30.0,20.0,80.0,100\n"
        "2026-07-02,Warangal,31.0,18.0,78.0,110\n"
        "2026-07-03,Warangal,32.0,15.0,75.0,120\n"
        "2026-07-04,Warangal,30.5,22.0,82.0,115\n"
        "2026-07-05,Warangal,31.5,19.0,79.0,125\n"
        "2026-07-06,Warangal,32.5,16.0,76.0,130\n"
    ).encode("utf-8")

    res2 = client.post("/api/upload", files={"file": ("warangal_july.csv", io.BytesIO(csv2), "text/csv")}, headers=headers)
    assert res2.status_code == 200

    # Verify Warangal is currently active
    ctx_warangal = client.get("/api/context", headers=headers).json()
    assert ctx_warangal["dataset_name"] == "warangal_july.csv"

    # 4. Reactivate Kothagudem from disk via POST /api/datasets/{id}/activate
    act_res = client.post(f"/api/datasets/{ds1_id}/activate", headers=headers)
    assert act_res.status_code == 200
    act_data = act_res.json()
    assert act_data["dataset_name"] == "kothagudem_june.csv"
    assert act_data["source_type"] == "user_upload"

    # Verify context is now Kothagudem without re-uploading bytes
    ctx_kothagudem = client.get("/api/context", headers=headers).json()
    assert ctx_kothagudem["dataset_name"] == "kothagudem_june.csv"

    # Verify database state
    datasets_list = client.get("/api/datasets", headers=headers).json()
    assert datasets_list["active_dataset_id"] == ds1_id


def test_v5_cross_user_activation_forbidden(client):
    """Verify that User B cannot activate User A's dataset."""
    client.post("/api/auth/register", json={"email": "alice@cdc.gov", "password": "password123"})
    token_a = client.post("/api/auth/login", json={"email": "alice@cdc.gov", "password": "password123"}).json()["access_token"]

    client.post("/api/auth/register", json={"email": "bob@cdc.gov", "password": "password123"})
    token_b = client.post("/api/auth/login", json={"email": "bob@cdc.gov", "password": "password123"}).json()["access_token"]

    csv_bytes = b"date,location,temperature,rainfall,humidity,disease_cases\n2026-01-01,CityX,25,10,60,20\n2026-01-02,CityX,26,12,62,22\n2026-01-03,CityX,27,11,61,24\n2026-01-04,CityX,28,13,63,26\n2026-01-05,CityX,29,14,64,28\n2026-01-06,CityX,30,15,65,30\n"
    client.post("/api/upload", files={"file": ("alice_data.csv", io.BytesIO(csv_bytes), "text/csv")}, headers={"Authorization": f"Bearer {token_a}"})
    alice_ds_id = client.get("/api/datasets", headers={"Authorization": f"Bearer {token_a}"}).json()["datasets"][0]["id"]

    # Bob attempts to activate Alice's dataset -> 404
    bob_res = client.post(f"/api/datasets/{alice_ds_id}/activate", headers={"Authorization": f"Bearer {token_b}"})
    assert bob_res.status_code == 404


def test_v5_bounded_lru_memory_cache(client):
    """Verify that UserGatewayManager bounds active providers and re-hydrates from disk."""
    custom_manager = UserGatewayManager(max_providers=2)
    csv_bytes = b"date,location,temperature,rainfall,humidity,disease_cases\n2026-01-01,City,25,10,60,20\n2026-01-02,City,26,12,62,22\n2026-01-03,City,27,11,61,24\n2026-01-04,City,28,13,63,26\n2026-01-05,City,29,14,64,28\n2026-01-06,City,30,15,65,30\n"

    # Add 3 user providers (capacity is 2)
    custom_manager.set_user_dataset(1, csv_bytes, "u1.csv")
    custom_manager.set_user_dataset(2, csv_bytes, "u2.csv")
    assert len(custom_manager._user_providers) == 2

    # Third user triggers eviction of User 1
    custom_manager.set_user_dataset(3, csv_bytes, "u3.csv")
    assert len(custom_manager._user_providers) == 2
    assert 1 not in custom_manager._user_providers
    assert 2 in custom_manager._user_providers
    assert 3 in custom_manager._user_providers


def test_v5_surveillance_export_bulletin(client):
    """Verify that surveillance bulletin exports generate valid HTML, CSV, and JSON."""
    # 1. Bulletin HTML
    html_res = client.get("/api/export/bulletin")
    assert html_res.status_code == 200
    assert "EPIDEMIOLOGICAL SURVEILLANCE BULLETIN" in html_res.text
    assert "@media print" in html_res.text
    assert "Priority District Surveillance Ranking" in html_res.text

    # 2. Surveillance CSV
    csv_res = client.get("/api/export/csv")
    assert csv_res.status_code == 200
    assert "date,location,cases,temperature,rainfall,humidity" in csv_res.text
    assert "attachment; filename=smop_surveillance_data.csv" in csv_res.headers["Content-Disposition"]

    # 3. Surveillance JSON
    json_res = client.get("/api/export/json")
    assert json_res.status_code == 200
    data = json_res.json()
    assert "metadata" in data
    assert "kpis" in data
    assert "pathogen_intelligence" in data
    assert "district_rankings" in data


def test_v5_delete_inactive_dataset_preserves_active(client):
    """Verify deleting an inactive archived dataset does not clear the active workspace."""
    client.post("/api/auth/register", json={"email": "deltest@cdc.gov", "password": "password123"})
    token = client.post("/api/auth/login", json={"email": "deltest@cdc.gov", "password": "password123"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    csv1 = (
        "date,location,temperature,rainfall,humidity,disease_cases\n"
        "2026-06-01,Alpha,33.0,12.0,70.0,40\n"
        "2026-06-02,Alpha,34.0,10.0,68.0,42\n"
        "2026-06-03,Alpha,32.5,15.0,75.0,48\n"
        "2026-06-04,Alpha,35.0,8.0,65.0,38\n"
        "2026-06-05,Alpha,33.5,14.0,72.0,45\n"
        "2026-06-06,Alpha,34.5,11.0,69.0,44\n"
    ).encode("utf-8")
    csv2 = csv1.replace(b"Alpha", b"Beta")

    client.post("/api/upload", files={"file": ("alpha.csv", io.BytesIO(csv1), "text/csv")}, headers=headers)
    ds_alpha_id = client.get("/api/datasets", headers=headers).json()["datasets"][0]["id"]

    client.post("/api/upload", files={"file": ("beta.csv", io.BytesIO(csv2), "text/csv")}, headers=headers)
    assert client.get("/api/context", headers=headers).json()["dataset_name"] == "beta.csv"

    # Delete inactive alpha.csv
    del_res = client.delete(f"/api/datasets/{ds_alpha_id}", headers=headers)
    assert del_res.status_code == 200

    # beta.csv must still be active
    ctx = client.get("/api/context", headers=headers).json()
    assert ctx["source_type"] == "user_upload"
    assert ctx["dataset_name"] == "beta.csv"


def test_v5_task_status_requires_auth_and_ownership(client):
    """Verify GET /api/tasks/{id} enforces authentication and per-user ownership."""
    client.post("/api/auth/register", json={"email": "owner@cdc.gov", "password": "password123"})
    token_owner = client.post("/api/auth/login", json={"email": "owner@cdc.gov", "password": "password123"}).json()["access_token"]
    owner_id = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_owner}"}).json()["id"]

    client.post("/api/auth/register", json={"email": "other@cdc.gov", "password": "password123"})
    token_other = client.post("/api/auth/login", json={"email": "other@cdc.gov", "password": "password123"}).json()["access_token"]

    csv_bytes = (
        b"date,location,temperature,rainfall,humidity,disease_cases\n"
        b"2026-01-01,CityX,25,10,60,20\n2026-01-02,CityX,26,12,62,22\n"
        b"2026-01-03,CityX,27,11,61,24\n2026-01-04,CityX,28,13,63,26\n"
        b"2026-01-05,CityX,29,14,64,28\n2026-01-06,CityX,30,15,65,30\n"
    )
    up_res = client.post(
        "/api/upload",
        files={"file": ("owner_task.csv", io.BytesIO(csv_bytes), "text/csv")},
        headers={"Authorization": f"Bearer {token_owner}"}
    )
    assert up_res.status_code == 200

    db = SessionLocal()
    try:
        run = db.query(ProcessingRun).filter(ProcessingRun.user_id == owner_id).first()
        assert run is not None
        task_id = run.id
    finally:
        db.close()

    # Unauthenticated -> 401
    assert client.get(f"/api/tasks/{task_id}").status_code == 401
    # Another user -> 404
    assert client.get(f"/api/tasks/{task_id}", headers={"Authorization": f"Bearer {token_other}"}).status_code == 404
    # Owner -> 200
    ok_res = client.get(f"/api/tasks/{task_id}", headers={"Authorization": f"Bearer {token_owner}"})
    assert ok_res.status_code == 200
    assert ok_res.json()["task_id"] == task_id


def test_v5_upload_exceeding_20mb_returns_413(client):
    """Verify uploads > 20 MB are rejected with HTTP 413 rather than HTTP 500."""
    oversized = b"0" * (20 * 1024 * 1024 + 1024)
    res = client.post("/api/upload", files={"file": ("huge.csv", io.BytesIO(oversized), "text/csv")})
    assert res.status_code == 413
