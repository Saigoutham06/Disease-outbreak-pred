"""Tests for Phase 8, 9, 10, 11: Dynamic Gateway, Mock Provider, and Provider Precedence."""

import io
import pytest
import pandas as pd
from src.gateway.contracts import SourceType, PredictionRequest
from src.gateway.mock_provider import MockProvider
from src.gateway.dynamic_provider import DynamicProvider
from src.gateway.resolver import GatewayResolver
from src.data.loader import DataIngestionError


@pytest.fixture
def custom_user_csv_bytes():
    # Distinct dataset with high temperatures and specific case counts (e.g. 100 to 200)
    csv_data = """date,location,temperature,rainfall,humidity,disease_cases
2026-05-01,Adilabad,42.0,2.0,35.0,120
2026-05-02,Adilabad,43.5,0.0,30.0,140
2026-05-03,Adilabad,41.0,5.0,40.0,115
2026-05-04,Adilabad,44.0,0.0,28.0,160
2026-05-05,Adilabad,42.5,1.0,32.0,135
2026-05-06,Adilabad,43.0,0.0,29.0,150
2026-05-07,Adilabad,45.0,0.0,25.0,180
2026-05-08,Adilabad,41.5,4.0,38.0,130
"""
    return csv_data.encode("utf-8")


def test_path_b_mock_provider_baseline():
    """TEST PATH B: When no user data is supplied, baseline mock mode is active."""
    resolver = GatewayResolver()
    ctx = resolver.get_context()
    assert ctx.source_type == SourceType.MOCK_FALLBACK
    assert not ctx.fallback_used
    assert "Baseline" in ctx.source_label

    analysis = resolver.get_analysis()
    assert analysis.kpis.total_cases > 0
    assert analysis.kpis.locations_count == 5

    pred = resolver.predict(PredictionRequest(
        location="Hyderabad",
        temperature=28.0,
        rainfall=10.0,
        humidity=70.0
    ))
    assert pred.source_type == SourceType.MOCK_FALLBACK
    assert pred.predicted_cases >= 0


def test_path_a_dynamic_user_upload(custom_user_csv_bytes):
    """TEST PATH A: Valid user upload routes to DynamicProvider and updates all contracts."""
    resolver = GatewayResolver()
    ctx = resolver.set_dynamic_dataset(custom_user_csv_bytes, filename="adilabad_heat.csv")
    
    assert resolver.active_source_type == SourceType.USER_UPLOAD
    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "adilabad_heat.csv"
    assert ctx.row_count == 8
    assert ctx.locations_list == ["Adilabad"]

    analysis = resolver.get_analysis()
    assert analysis.context.source_type == SourceType.USER_UPLOAD
    assert analysis.kpis.locations_count == 1
    assert analysis.kpis.average_temperature > 40.0  # From custom dataset

    pred = resolver.predict(PredictionRequest(
        location="Adilabad",
        temperature=43.0,
        rainfall=1.0,
        humidity=30.0
    ))
    assert pred.source_type == SourceType.USER_UPLOAD


def test_path_c_dynamic_failure_handling():
    """TEST PATH C: Corrupt / unsupported upload is rejected and records error."""
    resolver = GatewayResolver()
    with pytest.raises(DataIngestionError):
        resolver.set_dynamic_dataset(b"not a csv", filename="corrupt.csv")


def test_path_d_source_integrity_precedence(custom_user_csv_bytes):
    """TEST PATH D: Dynamic data output != Mock output. Dynamic strictly takes precedence."""
    resolver = GatewayResolver()
    mock_analysis = resolver.get_analysis()
    mock_total = mock_analysis.kpis.total_cases
    mock_locs = mock_analysis.kpis.locations_count

    # Activate dynamic dataset
    resolver.set_dynamic_dataset(custom_user_csv_bytes, filename="adilabad_heat.csv")
    dynamic_analysis = resolver.get_analysis()
    dynamic_total = dynamic_analysis.kpis.total_cases
    dynamic_locs = dynamic_analysis.kpis.locations_count

    # Critical Assertion: Dynamic output must NOT match Mock output
    assert dynamic_total != mock_total
    assert dynamic_locs != mock_locs
    assert dynamic_analysis.context.source_type == SourceType.USER_UPLOAD
    assert dynamic_locs == 1
    assert mock_locs == 5

    # Clearing resets back to mock
    resolver.clear_dynamic_dataset()
    cleared_analysis = resolver.get_analysis()
    assert cleared_analysis.context.source_type == SourceType.MOCK_FALLBACK
    assert cleared_analysis.kpis.locations_count == 5
