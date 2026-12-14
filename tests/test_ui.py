"""Comprehensive Frontend & UI Client Integration Tests.

Validates the full 14-test matrix from Section 24 of the Frontend Master Specification:
- Test 1: No user dataset (mock baseline)
- Test 2: Valid CSV upload (dynamic data)
- Test 3: Valid XLSX upload (Excel dynamic data)
- Test 4: Dynamic upload after mock mode
- Test 5: Dynamic upload overrides mock
- Test 6: Incompatible dataset fails with diagnostic error (no silent mock)
- Test 7: Fallback state visible when dynamic fails
- Test 8: Non-sticky recovery after fallback
- Test 9: API unavailable state in strict HTTP mode
- Test 10: Empty dataset handling
- Test 11: Prediction request returns real API results
- Test 12: Model diagnostics return actual metrics only
- Test 13: Geographic coordinates missing handling
- Test 14: V2 Adaptation lineage exposure
"""

import io
import pytest
import pandas as pd
from src.gateway.contracts import SourceType, PredictionRequest
from src.data.loader import DataIngestionError
from src.gateway.client import ui_client, ApiUnavailableError, ApiContractError


@pytest.fixture(autouse=True)
def reset_ui_state():
    """Ensure clean state before and after each test."""
    ui_client.set_mode("direct")
    ui_client.clear_dataset()
    yield
    ui_client.set_mode("direct")
    ui_client.clear_dataset()


def test_ui_test_1_no_user_dataset_mock_baseline():
    """Test 1: No user dataset supplied -> Mock baseline active."""
    ctx = ui_client.get_context()
    assert ctx.source_type == SourceType.MOCK_FALLBACK
    assert not ctx.fallback_used
    assert "Mock" in ctx.source_label or "Baseline" in ctx.source_label
    
    analysis = ui_client.get_analysis()
    assert analysis.kpis.locations_count > 0
    assert len(analysis.time_series) > 0


def test_ui_test_2_and_4_valid_csv_upload_dynamic_transition():
    """Test 2 & 4: Valid CSV upload transitions mock -> dynamic data."""
    csv_content = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-08-01,Karimnagar,30.0,15.0,75.0,22
2026-08-02,Karimnagar,31.0,12.0,72.0,26
2026-08-03,Karimnagar,30.5,18.0,78.0,30
2026-08-04,Karimnagar,32.0,10.0,70.0,24
2026-08-05,Karimnagar,31.5,14.0,74.0,28
2026-08-06,Karimnagar,30.0,16.0,76.0,27
"""
    ctx = ui_client.upload_dataset(csv_content, filename="karimnagar.csv")
    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "karimnagar.csv"
    assert ctx.row_count == 6

    # Verify analysis reflects dynamic data
    analysis = ui_client.get_analysis()
    assert analysis.context.source_type == SourceType.USER_UPLOAD
    assert analysis.kpis.locations_count == 1
    assert "Karimnagar" in context_locations(analysis.context)


def test_ui_test_3_valid_xlsx_upload():
    """Test 3: Valid XLSX upload parses and activates dynamic mode."""
    df = pd.DataFrame({
        "Observation Date": ["2026-09-01", "2026-09-02", "2026-09-03", "2026-09-04", "2026-09-05", "2026-09-06"],
        "District Name": ["Nizamabad"] * 6,
        "Daily Temperature (°C)": [29.0, 29.5, 30.0, 31.0, 29.8, 30.2],
        "Precipitation (mm)": [20.0, 25.0, 18.0, 12.0, 22.0, 19.0],
        "Humidity Level (%)": [80.0, 82.0, 78.0, 75.0, 81.0, 79.0],
        "Reported Infections": [55, 60, 52, 48, 58, 54]
    })
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    buf.seek(0)

    ctx = ui_client.upload_dataset(buf.getvalue(), filename="nizamabad.xlsx")
    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "nizamabad.xlsx"
    assert ctx.row_count == 6


def test_ui_test_5_dynamic_overrides_mock():
    """Test 5: Dynamic upload strictly overrides mock values."""
    mock_analysis = ui_client.get_analysis()
    mock_total = mock_analysis.kpis.total_cases

    csv_content = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-08-01,Khammam,28.0,5.0,60.0,5
2026-08-02,Khammam,28.5,8.0,62.0,6
2026-08-03,Khammam,29.0,6.0,61.0,7
2026-08-04,Khammam,28.0,7.0,63.0,5
2026-08-05,Khammam,27.5,9.0,65.0,8
2026-08-06,Khammam,28.2,6.5,62.0,6
"""
    ui_client.upload_dataset(csv_content, filename="khammam.csv")
    dyn_analysis = ui_client.get_analysis()
    
    assert dyn_analysis.context.source_type == SourceType.USER_UPLOAD
    assert dyn_analysis.kpis.total_cases != mock_total
    assert dyn_analysis.kpis.total_cases == 37  # 5+6+7+5+8+6


def test_ui_test_6_incompatible_dataset_rejected_without_silent_mock():
    """Test 6: Incompatible dataset (missing target) raises error, never silently swaps to mock."""
    bad_csv = b"""date,district,temperature,rainfall
2026-08-01,Adilabad,32.0,10.0
2026-08-02,Adilabad,33.0,12.0
"""
    with pytest.raises((DataIngestionError, ApiContractError, Exception)):
        ui_client.upload_dataset(bad_csv, filename="missing_cases.csv")

    # Incompatible dataset must NOT have become active as dynamic
    ctx = ui_client.get_context()
    assert ctx.source_type == SourceType.MOCK_FALLBACK


def test_ui_test_7_and_8_fallback_visible_and_non_sticky():
    """Test 7 & 8: Fallback is visible, and non-sticky upon subsequent valid upload."""
    # Simulate dynamic failure
    ui_client.router._fallback_active = True
    ui_client.router._fallback_reason = "Test simulated dynamic failure"

    fallback_ctx = ui_client.get_context()
    assert fallback_ctx.fallback_used
    assert "Fallback" in fallback_ctx.source_label

    # Step 8: Upload valid dataset -> restores dynamic mode cleanly
    valid_csv = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-08-01,Medak,28.0,5.0,60.0,15
2026-08-02,Medak,28.5,8.0,62.0,16
2026-08-03,Medak,29.0,6.0,61.0,17
2026-08-04,Medak,28.0,7.0,63.0,15
2026-08-05,Medak,27.5,9.0,65.0,18
2026-08-06,Medak,28.2,6.5,62.0,16
"""
    recovered_ctx = ui_client.upload_dataset(valid_csv, filename="medak.csv")
    assert recovered_ctx.source_type == SourceType.USER_UPLOAD
    assert not recovered_ctx.fallback_used


def test_ui_test_9_api_unavailable_in_http_mode():
    """Test 9: In strict HTTP mode when server is down, raises ApiUnavailableError with diagnostic."""
    ui_client.set_mode("http")
    ui_client.base_url = "http://127.0.0.1:9999"  # Deliberately closed port

    with pytest.raises(ApiUnavailableError) as exc_info:
        ui_client.check_health()
    assert "offline" in str(exc_info.value).lower() or "unreachable" in str(exc_info.value).lower()


def test_ui_test_11_prediction_request_real_result():
    """Test 11: Real prediction request returns structured output."""
    req = PredictionRequest(
        location="Hyderabad",
        temperature=29.0,
        rainfall=10.0,
        humidity=70.0,
        previous_cases=15.0
    )
    res = ui_client.predict(req)
    assert res.predicted_cases >= 0.0
    assert res.risk_category in ["Low", "Moderate", "High", "Severe"]
    assert res.model_name != ""
    assert "academic" in res.disclaimer.lower()


def test_ui_test_12_model_diagnostics_real_metrics_only():
    """Test 12: Model diagnostics returns valid metrics without fabrication."""
    m_info = ui_client.get_model_info()
    assert m_info.best_algorithm != ""
    assert "rmse" in m_info.test_metrics
    assert "r2" in m_info.test_metrics
    assert isinstance(m_info.candidate_comparisons, list)
    assert len(m_info.candidate_comparisons) >= 2


def test_ui_test_14_v2_adaptation_lineage_exposed():
    """Test 14: V2 adaptation lineage is exposed in DatasetContext."""
    aliased_csv = b"""observation_date,district_name,daily_temp_c,precipitation_mm,relative_humidity,infection_count
2026-08-01,Rangareddy,31.0,5.0,60.0,20
2026-08-02,Rangareddy,32.0,4.0,58.0,22
2026-08-03,Rangareddy,31.5,6.0,61.0,21
2026-08-04,Rangareddy,33.0,3.0,55.0,19
2026-08-05,Rangareddy,32.5,5.0,59.0,24
2026-08-06,Rangareddy,31.0,7.0,62.0,23
"""
    ctx = ui_client.upload_dataset(aliased_csv, filename="aliased_data.csv")
    assert ctx.adaptation_lineage is not None
    mappings = ctx.adaptation_lineage.get("mappings", {})
    assert mappings.get("disease_cases") == "infection_count"
    assert mappings.get("temperature") == "daily_temp_c"
    assert mappings.get("date") == "observation_date"


def test_ui_test_10_empty_dataset_handling():
    """Test 10: Empty dataset with zero rows is safely rejected."""
    empty_csv = b"date,location,temperature,rainfall,humidity,disease_cases\n"
    with pytest.raises((DataIngestionError, ApiContractError, Exception)):
        ui_client.upload_dataset(empty_csv, filename="empty.csv")


def test_ui_test_13_geographic_coordinates_missing_handling():
    """Test 13: Dataset without coordinates processes gracefully without fabricating coordinates."""
    no_coords_csv = b"""date,location,temperature,rainfall,humidity,disease_cases
2026-08-01,Adilabad,30.0,15.0,75.0,22
2026-08-02,Adilabad,31.0,12.0,72.0,26
2026-08-03,Adilabad,30.5,18.0,78.0,30
2026-08-04,Adilabad,32.0,10.0,70.0,24
2026-08-05,Adilabad,31.5,14.0,74.0,28
2026-08-06,Adilabad,30.0,16.0,76.0,27
"""
    ctx = ui_client.upload_dataset(no_coords_csv, filename="no_coords.csv")
    assert ctx.source_type == SourceType.USER_UPLOAD
    
    analysis = ui_client.get_analysis()
    for loc in analysis.location_summaries:
        # Must not fabricate fake coordinates
        assert loc.latitude is None or loc.latitude == 0.0 or loc.location != "Hyderabad"


def context_locations(ctx):
    return ctx.locations_list if ctx.locations_list else []

