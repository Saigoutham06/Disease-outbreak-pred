"""End-to-End lifecycle tests verifying dynamic data precedence and user journeys."""

import io
import pytest
from src.gateway.contracts import SourceType, PredictionRequest
from src.gateway.client import ui_client


@pytest.fixture
def custom_csv_bytes():
    return b"""date,location,temperature,rainfall,humidity,disease_cases
2026-07-01,Warangal,31.0,40.0,85.0,75
2026-07-02,Warangal,30.5,45.0,88.0,82
2026-07-03,Warangal,32.0,30.0,80.0,70
2026-07-04,Warangal,31.5,50.0,90.0,88
2026-07-05,Warangal,30.0,60.0,92.0,95
2026-07-06,Warangal,31.0,35.0,82.0,78
"""


def test_e2e_full_lifecycle(custom_csv_bytes):
    # Step 1: Initial baseline check
    ui_client.clear_dataset()
    init_ctx = ui_client.get_context()
    assert init_ctx.source_type == SourceType.MOCK_FALLBACK
    assert not init_ctx.fallback_used
    assert init_ctx.location_count == 5

    init_analysis = ui_client.get_analysis()
    assert init_analysis.kpis.locations_count == 5
    init_pred = ui_client.predict(PredictionRequest(
        location="Hyderabad",
        temperature=28.0,
        rainfall=10.0,
        humidity=70.0
    ))
    assert init_pred.source_type == SourceType.MOCK_FALLBACK

    # Step 2: Dynamic Upload
    new_ctx = ui_client.upload_dataset(custom_csv_bytes, filename="warangal_monsoon.csv")
    assert new_ctx.source_type == SourceType.USER_UPLOAD
    assert new_ctx.dataset_name == "warangal_monsoon.csv"
    assert new_ctx.row_count == 6

    # Step 3: Verify dynamic data drives all analysis
    dyn_analysis = ui_client.get_analysis()
    assert dyn_analysis.context.source_type == SourceType.USER_UPLOAD
    assert dyn_analysis.kpis.locations_count == 1
    assert dyn_analysis.kpis.average_rainfall > 40.0  # From warangal_monsoon

    # Step 4: Verify dynamic model inference
    dyn_pred = ui_client.predict(PredictionRequest(
        location="Warangal",
        temperature=31.0,
        rainfall=45.0,
        humidity=85.0
    ))
    assert dyn_pred.source_type == SourceType.USER_UPLOAD
    assert dyn_pred.predicted_cases > 50.0

    # Step 5: Reset to baseline
    ui_client.clear_dataset()
    cleared_ctx = ui_client.get_context()
    assert cleared_ctx.source_type == SourceType.MOCK_FALLBACK
    assert cleared_ctx.location_count == 5
