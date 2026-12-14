"""Comprehensive integration tests verifying V3 generalization across diverse dataset structures."""

import io
import numpy as np
import pandas as pd
import pytest
from src.adaptation.pipeline import DatasetAdaptationPipeline
from src.gateway.resolver import gateway_router
from src.gateway.contracts import SourceType
from src.v3.engine import V3DatasetUnderstandingEngine
from src.v3.contracts import CompatibilityStatus, MultiDiseaseStatus


def generate_heterogeneous_dataset() -> pd.DataFrame:
    """
    Generates a realistic heterogeneous epidemiological surveillance dataset matching
    the reported real-world structure:
    'state_ut', 'district', 'Disease', 'Cases', 'Deaths', 'day', 'mon', 'year',
    'Latitude', 'Longitude', 'preci', 'LAI', 'Temp'
    with Kelvin temperatures, abbreviated headers, and composite dates.
    """
    n = 60
    years = [2025] * n
    months = np.random.choice(["Jan", "Feb", "Mar", "Apr", "May"], size=n)
    days = np.random.randint(1, 28, size=n)
    districts = np.random.choice(["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"], size=n)
    states = ["Telangana"] * n
    diseases = np.random.choice(["Dengue", "Malaria", "Chikungunya"], size=n)
    cases = np.random.randint(2, 85, size=n)
    deaths = np.random.randint(0, 4, size=n)
    # Kelvin temperatures around 295 - 310 K
    temp_kelvin = np.round(np.random.uniform(296.0, 310.0, size=n), 2)
    # Precipitation in mm
    preci = np.round(np.random.uniform(0.0, 45.0, size=n), 1)
    # Leaf Area Index (LAI)
    lai = np.round(np.random.uniform(0.5, 3.8, size=n), 2)
    lats = [17.385 if d == "Hyderabad" else 17.968 for d in districts]
    lons = [78.486 if d == "Hyderabad" else 79.594 for d in districts]

    return pd.DataFrame({
        "Unnamed: 0": list(range(n)),
        "state_ut": states,
        "district": districts,
        "Disease": diseases,
        "Cases": cases,
        "Deaths": deaths,
        "day": days,
        "mon": months,
        "year": years,
        "Latitude": lats,
        "Longitude": lons,
        "preci": preci,
        "LAI": lai,
        "Temp": temp_kelvin
    })


def test_v3_reported_heterogeneous_dataset():
    """Verifies that the exact reported problem dataset is understood and adapted successfully by V3."""
    raw_df = generate_heterogeneous_dataset()
    engine = V3DatasetUnderstandingEngine()
    result = engine.understand_and_adapt(raw_df, filename="idsp_surveillance_2025.csv")

    assert result.adaptation_plan.is_executable is True
    assert result.canonical_df is not None
    assert result.multi_disease_status == MultiDiseaseStatus.MULTI_DISEASE

    adapted = result.canonical_df
    # 1. Date was synthesized
    assert "date" in adapted.columns
    assert adapted["date"].str.match(r"^\d{4}-\d{2}-\d{2}$").all()

    # 2. Location was mapped from district
    assert "location" in adapted.columns
    assert set(adapted["location"].unique()).issubset({"Hyderabad", "Warangal", "Nizamabad", "Karimnagar"})

    # 3. Target cases mapped from Cases
    assert "disease_cases" in adapted.columns
    assert (adapted["disease_cases"] >= 0).all()

    # 4. Temperature was converted from Kelvin to Celsius (~22 to ~37 C)
    assert "temperature" in adapted.columns
    assert (adapted["temperature"] < 50.0).all()
    assert (adapted["temperature"] > 15.0).all()

    # 5. Rainfall was mapped from preci
    assert "rainfall" in adapted.columns

    # 6. Unnamed column was dropped
    assert "Unnamed: 0" not in adapted.columns


def test_v3_integration_with_v2_adaptation_pipeline():
    """Verifies that the V2 DatasetAdaptationPipeline receives V3-adapted data and succeeds cleanly."""
    raw_df = generate_heterogeneous_dataset()
    adapter = DatasetAdaptationPipeline()
    v2_res = adapter.adapt(raw_df, filename="idsp_surveillance.csv")

    assert v2_res.is_compatible is True
    assert v2_res.canonical_df is not None
    assert "date" in v2_res.canonical_df.columns
    assert "location" in v2_res.canonical_df.columns
    assert "disease_cases" in v2_res.canonical_df.columns

    # Verify lineage notes contain V3 autonomous transformations
    assert any("V3 Autonomous Date Synthesis" in t for t in v2_res.lineage.transformations)
    assert any("V3 Unit Normalization" in t for t in v2_res.lineage.transformations)


def test_v3_gateway_dynamic_upload_precedence():
    """Verifies end-to-end dynamic upload through the GatewayResolver with precedence over mock."""
    raw_df = generate_heterogeneous_dataset()
    csv_bytes = raw_df.to_csv(index=False).encode("utf-8")

    # Upload to gateway
    ctx = gateway_router.set_dynamic_dataset(csv_bytes, filename="real_world_upload.csv")

    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "real_world_upload.csv"
    assert ctx.fallback_used is False
    assert ctx.row_count == len(raw_df)

    # Verify analysis is served from the user upload
    analysis = gateway_router.get_analysis()
    assert analysis.context.source_type == SourceType.USER_UPLOAD
    assert analysis.kpis.total_cases > 0
    assert analysis.kpis.locations_count == raw_df["district"].nunique()

    # Verify inference uses model trained on uploaded dataset
    from src.gateway.contracts import PredictionRequest
    pred = gateway_router.predict(PredictionRequest(
        location="Hyderabad",
        temperature=28.0,
        rainfall=10.0,
        humidity=65.0,
        previous_cases=15.0
    ))
    assert pred.source_type == SourceType.USER_UPLOAD
    assert pred.predicted_cases >= 0.0

    # Clear upload and verify return to baseline mock
    gateway_router.clear_dynamic_dataset()
    cleared_ctx = gateway_router.get_context()
    assert cleared_ctx.source_type == SourceType.MOCK_FALLBACK


def test_v3_unsupported_non_epidemiological_dataset():
    """Verifies that a dataset with zero epidemiological or spatial features is rejected cleanly without guessing."""
    df_finance = pd.DataFrame({
        "stock_ticker": ["AAPL", "GOOGL", "MSFT"],
        "stock_price": [220.5, 175.2, 410.8],
        "volume": [1200000, 850000, 950000]
    })
    engine = V3DatasetUnderstandingEngine()
    res = engine.understand_and_adapt(df_finance, filename="stocks.csv")
    assert res.adaptation_plan.is_executable is False
    assert res.adaptation_plan.model_compatibility == CompatibilityStatus.INCOMPLETE


def test_v3_fahrenheit_and_inches_dataset():
    """Verifies adaptation of datasets using Fahrenheit and inches."""
    n = 25
    df = pd.DataFrame({
        "date": pd.date_range("2025-06-01", periods=n, freq="D"),
        "city": ["Houston"] * n,
        "confirmed_cases": np.random.randint(5, 50, size=n),
        "temp_f": [85.0, 88.5, 92.0, 78.5, 95.0] * 5,
        "rainfall_in": [0.2, 1.5, 0.0, 0.8, 2.1] * 5
    })
    engine = V3DatasetUnderstandingEngine()
    res = engine.understand_and_adapt(df, filename="houston_weather.csv")
    assert res.adaptation_plan.is_executable is True
    assert res.canonical_df is not None
    # 85 F is ~29.4 C
    assert res.canonical_df["temperature"].iloc[0] == pytest.approx(29.44, abs=0.5)
    # 0.2 in is ~5.08 mm
    assert res.canonical_df["rainfall"].iloc[0] == pytest.approx(5.08, abs=0.2)


def test_v3_shuffled_columns_and_extra_fields():
    """Verifies that arbitrary column ordering and extraneous metadata columns do not break the engine."""
    n = 30
    df = pd.DataFrame({
        "lab_notes": ["Sample batch A", "Batch B"] * 15,
        "rainfall": np.random.uniform(5.0, 25.0, size=n),
        "disease_cases": np.random.randint(10, 40, size=n),
        "sensor_id": [f"SNS_{i}" for i in range(n)],
        "date": pd.date_range("2025-03-01", periods=n, freq="D"),
        "temperature": np.random.uniform(22.0, 30.0, size=n),
        "location": ["Zone_East"] * n,
        "humidity": np.random.uniform(50.0, 80.0, size=n)
    })
    engine = V3DatasetUnderstandingEngine()
    res = engine.understand_and_adapt(df, filename="shuffled.csv")
    assert res.adaptation_plan.is_executable is True
    assert "location" in res.canonical_df.columns
    assert "date" in res.canonical_df.columns
    assert "disease_cases" in res.canonical_df.columns
    assert "sensor_id" in res.canonical_df.columns


def test_v3_single_disease_dataset():
    """Verifies correct recognition of single-disease surveillance records."""
    n = 20
    df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=n, freq="D"),
        "location": ["Austin"] * n,
        "disease_cases": np.random.randint(5, 30, size=n),
        "Disease": ["Influenza"] * n
    })
    engine = V3DatasetUnderstandingEngine()
    res = engine.understand_and_adapt(df, filename="single_disease.csv")
    assert res.multi_disease_status == MultiDiseaseStatus.SINGLE_DISEASE


def test_v3_excel_dynamic_upload():
    """Verifies dynamic upload of heterogeneous Excel (.xlsx) file into gateway."""
    raw_df = generate_heterogeneous_dataset()
    excel_buffer = io.BytesIO()
    raw_df.to_excel(excel_buffer, index=False, engine="openpyxl")
    excel_bytes = excel_buffer.getvalue()

    ctx = gateway_router.set_dynamic_dataset(excel_bytes, filename="surveillance_2025.xlsx")
    assert ctx.source_type == SourceType.USER_UPLOAD
    assert ctx.dataset_name == "surveillance_2025.xlsx"
    assert ctx.fallback_used is False

    # Cleanup
    gateway_router.clear_dynamic_dataset()

