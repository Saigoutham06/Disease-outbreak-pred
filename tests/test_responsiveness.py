"""Tests for API and Gateway Responsiveness, Non-blocking Event Loop, and Lazy Analytics."""

import asyncio
import io
import time
import pytest
from fastapi.testclient import TestClient
from api.app import app
from src.gateway.resolver import gateway_router
from src.gateway.contracts import SourceType


@pytest.fixture
def client():
    gateway_router.clear_dynamic_dataset()
    return TestClient(app)


def test_analytics_not_eagerly_generated_on_upload(client):
    """Criterion 2: Analytics are not eagerly generated during upload activation."""
    csv_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-06-01,Warangal,33.0,12.0,70.0,40
2026-06-02,Warangal,34.0,10.0,68.0,42
2026-06-03,Warangal,32.5,15.0,75.0,48
2026-06-04,Warangal,35.0,8.0,65.0,38
2026-06-05,Warangal,33.5,14.0,72.0,45
2026-06-06,Warangal,34.5,11.0,69.0,44
"""
    files = {"file": ("warangal.csv", io.BytesIO(csv_bytes), "text/csv")}
    res = client.post("/api/upload", files=files)
    assert res.status_code == 200

    # Ensure dynamic provider is active
    dp = gateway_router._dynamic_provider
    assert dp is not None
    # Crucial assertion: _analysis must be None prior to any /api/analysis call
    assert dp._analysis is None, "Analytics payload was eagerly generated during upload!"


def test_lazy_analytics_correctness(client):
    """Criterion 3 & 4: /api/analysis computes lazily and dynamic uploaded data is authoritative."""
    csv_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-06-01,Nizamabad,30.0,20.0,80.0,50
2026-06-02,Nizamabad,31.0,15.0,75.0,55
2026-06-03,Nizamabad,29.0,25.0,85.0,60
2026-06-04,Nizamabad,32.0,10.0,70.0,45
2026-06-05,Nizamabad,30.5,18.0,78.0,52
2026-06-06,Nizamabad,31.5,12.0,72.0,48
"""
    files = {"file": ("nizamabad.csv", io.BytesIO(csv_bytes), "text/csv")}
    upload_res = client.post("/api/upload", files=files)
    assert upload_res.status_code == 200

    # Now request /api/analysis
    analysis_res = client.get("/api/analysis")
    assert analysis_res.status_code == 200
    data = analysis_res.json()

    # Dynamic data correctness
    assert data["context"]["source_type"] == "user_upload"
    assert data["context"]["dataset_name"] == "nizamabad.csv"
    assert data["kpis"]["total_cases"] == 310  # 50 + 55 + 60 + 45 + 52 + 48
    assert data["kpis"]["max_cases_single_day"] == 60
    assert len(data["time_series"]) == 6
    assert len(data["location_summaries"]) == 1
    assert data["location_summaries"][0]["location"].lower() == "nizamabad"

    # Verify cached on provider
    dp = gateway_router._dynamic_provider
    assert dp._analysis is not None


def test_no_stale_analytics_on_dataset_switch(client):
    """Criterion 6: No stale analytics remain after switching datasets."""
    ds1_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-01-01,CityA,20.0,5.0,50.0,10
2026-01-02,CityA,21.0,6.0,52.0,12
2026-01-03,CityA,22.0,4.0,48.0,14
2026-01-04,CityA,20.5,5.5,51.0,11
2026-01-05,CityA,21.5,6.5,53.0,13
2026-01-06,CityA,22.5,4.5,49.0,15
"""
    client.post("/api/upload", files={"file": ("dataset_a.csv", io.BytesIO(ds1_bytes), "text/csv")})
    res_a = client.get("/api/analysis").json()
    assert res_a["context"]["dataset_name"] == "dataset_a.csv"
    assert res_a["kpis"]["total_cases"] == 75

    ds2_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-07-01,CityB,35.0,0.0,40.0,100
2026-07-02,CityB,36.0,0.0,38.0,120
2026-07-03,CityB,37.0,0.0,35.0,140
2026-07-04,CityB,35.5,0.0,39.0,110
2026-07-05,CityB,36.5,0.0,37.0,130
2026-07-06,CityB,37.5,0.0,36.0,150
"""
    client.post("/api/upload", files={"file": ("dataset_b.csv", io.BytesIO(ds2_bytes), "text/csv")})
    res_b = client.get("/api/analysis").json()
    assert res_b["context"]["dataset_name"] == "dataset_b.csv"
    assert res_b["kpis"]["total_cases"] == 750  # Must reflect Dataset B, never Dataset A
    assert res_b["location_summaries"][0]["location"].lower() == "cityb"


def test_mock_fallback_correctness(client):
    """Criterion 5: Mock fallback remains correct when cleared or on failure."""
    # 1. Clear dataset returns to baseline mock
    client.post("/api/clear")
    ctx = client.get("/api/context").json()
    assert ctx["source_type"] == "mock_fallback"
    assert ctx["fallback_used"] is False

    analysis = client.get("/api/analysis").json()
    assert analysis["context"]["source_type"] == "mock_fallback"

    # 2. Upload incompatible dataset -> 422 rejected, enters degraded fallback
    bad_bytes = b"not,a,valid,disease,dataset\n1,2,3,4,5\n"
    res = client.post("/api/upload", files={"file": ("bad.csv", io.BytesIO(bad_bytes), "text/csv")})
    assert res.status_code == 422

    ctx_after_fail = client.get("/api/context").json()
    assert ctx_after_fail["source_type"] == "mock_fallback"
    assert ctx_after_fail["fallback_used"] is True
    assert "Fallback Mock Mode" in ctx_after_fail["source_label"]


@pytest.mark.anyio
async def test_upload_does_not_block_asyncio_event_loop():
    """Criterion 1: Upload activation executes off the event loop without starving concurrent tasks."""
    from httpx import AsyncClient, ASGITransport
    transport = ASGITransport(app=app)

    heartbeat_ticks = 0
    stop_event = asyncio.Event()

    async def heartbeat():
        nonlocal heartbeat_ticks
        while not stop_event.is_set():
            await asyncio.sleep(0.005)
            heartbeat_ticks += 1

    hb_task = asyncio.create_task(heartbeat())

    csv_bytes = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-06-01,Warangal,33.0,12.0,70.0,40
2026-06-02,Warangal,34.0,10.0,68.0,42
2026-06-03,Warangal,32.5,15.0,75.0,48
2026-06-04,Warangal,35.0,8.0,65.0,38
2026-06-05,Warangal,33.5,14.0,72.0,45
2026-06-06,Warangal,34.5,11.0,69.0,44
"""
    files = {"file": ("warangal_async.csv", io.BytesIO(csv_bytes), "text/csv")}

    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.post("/api/upload", files=files)
        assert res.status_code == 200

    stop_event.set()
    await hb_task

    # If the event loop was blocked, heartbeat_ticks would be 0 or 1.
    # With non-blocking thread offloading, heartbeat ticks fire repeatedly during upload.
    assert heartbeat_ticks >= 3, f"Event loop was starved! Only {heartbeat_ticks} heartbeats fired."
