"""Comprehensive V2 test matrix covering adaptation, XLSX, routing, fallback, and recovery."""

import io
import pytest
import pandas as pd
from openpyxl import Workbook
from src.gateway.contracts import SourceType, PredictionRequest
from src.gateway.resolver import GatewayResolver
from src.data.loader import DataIngestionError


@pytest.fixture
def complex_xlsx_bytes():
    """Generates an in-memory XLSX file with different column names and order."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Outbreak_Data"
    # Header: different column names, different order, extra metadata
    ws.append(["Serial_Num", "Recorded_Date", "Outbreak_City", "Precipitation_mm", "Daily_Temp_C", "Humidity_Pct", "Infection_Count", "Supervisor_Comments"])
    
    # Rows
    for i in range(1, 15):
        ws.append([
            f"SN-{i:03d}",
            f"2026-08-{i:02d}",
            "Nalgonda",
            12.5 + (i % 4) * 5,
            31.0 + (i % 3),
            65.0 + (i % 5) * 2,
            30 + i * 2,
            f"Verified entry {i}"
        ])
    
    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)
    return stream.getvalue()


@pytest.fixture
def incompatible_missing_target_csv_bytes():
    """Dataset missing the required target disease cases."""
    csv_data = """Date,City,Temperature,Rainfall,Humidity,Hospital_Rating
2026-01-01,Hyderabad,28.5,12.0,65.0,4.5
2026-01-02,Hyderabad,29.0,8.5,62.0,4.8
"""
    return csv_data.encode("utf-8")


def test_v2_xlsx_adaptation_and_routing(complex_xlsx_bytes):
    """Test Case: Valid XLSX with variant names, non-standard order, and extra columns."""
    resolver = GatewayResolver()
    ctx = resolver.set_dynamic_dataset(complex_xlsx_bytes, filename="nalgonda_august.xlsx")

    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "nalgonda_august.xlsx"
    assert ctx.compatibility_status == "COMPATIBLE"
    assert ctx.adaptation_lineage is not None
    assert "date" in ctx.adaptation_lineage["mappings"]
    assert "location" in ctx.adaptation_lineage["mappings"]
    assert "disease_cases" in ctx.adaptation_lineage["mappings"]

    # Analysis check
    analysis = resolver.get_analysis()
    assert analysis.kpis.locations_count == 1
    assert "Nalgonda" in [l.location for l in analysis.location_summaries]

    # Predict check
    pred = resolver.predict(PredictionRequest(
        location="Nalgonda",
        temperature=32.0,
        rainfall=15.0,
        humidity=70.0
    ))
    assert pred.source_type == SourceType.USER_UPLOAD
    assert pred.predicted_cases >= 0


def test_v2_incompatible_dataset_rejected_without_silent_mock(incompatible_missing_target_csv_bytes):
    """Test Case: Incompatible dataset must stop with diagnostic; must NOT silently route to mock."""
    resolver = GatewayResolver()
    with pytest.raises(DataIngestionError) as exc_info:
        resolver.set_dynamic_dataset(incompatible_missing_target_csv_bytes, filename="no_cases.csv")
    
    assert "compatibility check failed" in str(exc_info.value).lower()
    
    # Active source should NOT pretend upload succeeded
    assert resolver.active_source_type == SourceType.MOCK_FALLBACK
    ctx = resolver.get_context()
    assert ctx.fallback_used
    assert "Dynamic processing failed" in ctx.source_label


def test_v2_fallback_and_recovery_non_sticky(complex_xlsx_bytes, incompatible_missing_target_csv_bytes):
    """Test Case: Dynamic failure enters visible fallback, and later valid upload restores dynamic mode."""
    resolver = GatewayResolver()
    
    # 1. Trigger failure
    with pytest.raises(DataIngestionError):
        resolver.set_dynamic_dataset(incompatible_missing_target_csv_bytes, filename="bad.csv")
    
    assert resolver.get_context().fallback_used
    
    # 2. Upload valid dataset -> dynamic mode must be restored (non-sticky fallback)
    resolver.set_dynamic_dataset(complex_xlsx_bytes, filename="good.xlsx")
    assert not resolver.get_context().fallback_used
    assert resolver.active_source_type == SourceType.USER_UPLOAD
    assert resolver.get_context().dataset_name == "good.xlsx"
