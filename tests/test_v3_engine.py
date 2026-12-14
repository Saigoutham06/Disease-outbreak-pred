"""Tests for V3 Autonomous Dataset Understanding Engine components."""

import numpy as np
import pandas as pd
import pytest
from src.v3.contracts import (
    CapabilityType,
    ConfidenceLevel,
    MultiDiseaseStatus,
    SemanticRole,
    SpatialGranularity,
    TemporalGranularity
)
from src.v3.engine import V3DatasetUnderstandingEngine
from src.v3.profiler import profile_dataset
from src.v3.semantic import infer_column_semantics, understand_all_columns
from src.v3.temporal import analyze_temporal_structure
from src.v3.spatial import analyze_spatial_structure
from src.v3.units import analyze_units
from src.v3.quality import assess_data_quality
from src.v3.capabilities import discover_capabilities
from src.v3.model_contract import ModelContractEngine


def test_profiler_basic():
    df = pd.DataFrame({
        "a": [1, 2, 3, None, 5],
        "b": ["x", "y", "z", "w", "v"],
        "c": [295.5, 301.2, 298.0, 305.4, 299.1]
    })
    profile = profile_dataset(df, filename="test.csv")
    assert profile.total_rows == 5
    assert profile.total_columns == 3
    assert profile.columns["a"].null_count == 1
    assert profile.columns["a"].inferred_type == "numeric"
    assert profile.columns["b"].inferred_type == "string"
    assert profile.columns["c"].min_value == 295.5


def test_semantic_understanding_roles():
    profile = profile_dataset(pd.DataFrame({
        "Temp": [298.0, 301.0],
        "preci": [12.5, 4.0],
        "Cases": [25, 40],
        "district": ["Adilabad", "Hyderabad"],
        "day": [1, 2],
        "mon": [5, 6],
        "year": [2025, 2025],
        "LAI": [1.2, 1.8],
        "Unnamed: 0": [0, 1]
    }))
    semantics = understand_all_columns(profile)
    assert semantics["Temp"].semantic_role == SemanticRole.TEMPERATURE
    assert semantics["preci"].semantic_role == SemanticRole.RAINFALL
    assert semantics["Cases"].semantic_role == SemanticRole.TARGET_CASES
    assert semantics["district"].semantic_role == SemanticRole.DISTRICT
    assert semantics["day"].semantic_role == SemanticRole.DAY
    assert semantics["mon"].semantic_role == SemanticRole.MONTH
    assert semantics["year"].semantic_role == SemanticRole.YEAR
    assert semantics["Unnamed: 0"].semantic_role == SemanticRole.METADATA


def test_temporal_composite_synthesis():
    df = pd.DataFrame({
        "year": [2025, 2025, 2025],
        "mon": ["Jan", "Feb", "Mar"],
        "day": [15, 16, 17]
    })
    profile = profile_dataset(df)
    semantics = understand_all_columns(profile)
    temporal, synthesized = analyze_temporal_structure(df, semantics)
    
    assert temporal.has_temporal_data is True
    assert temporal.is_composite is True
    assert temporal.granularity == TemporalGranularity.COMPOSITE
    assert synthesized is not None
    assert synthesized.iloc[0] == "2025-01-15"
    assert synthesized.iloc[1] == "2025-02-16"
    assert synthesized.iloc[2] == "2025-03-17"


def test_spatial_hierarchy_resolution():
    df = pd.DataFrame({
        "state_ut": ["Telangana", "Telangana"],
        "district": ["Hyderabad", "Warangal"],
        "Latitude": [17.385, 17.968],
        "Longitude": [78.486, 79.594]
    })
    profile = profile_dataset(df)
    semantics = understand_all_columns(profile)
    spatial = analyze_spatial_structure(df, semantics)

    assert spatial.has_spatial_data is True
    assert spatial.primary_granularity == SpatialGranularity.DISTRICT
    assert spatial.location_column == "district"
    assert spatial.hierarchy == ["state_ut", "district"]
    assert spatial.coordinates_valid is True


def test_unit_detection_kelvin_and_inches():
    df = pd.DataFrame({
        "Temp": [295.2, 302.4, 308.1],
        "rainfall_in": [0.5, 1.2, 0.0],
        "relative_humidity": [0.45, 0.72, 0.60]
    })
    profile = profile_dataset(df)
    semantics = understand_all_columns(profile)
    units = analyze_units(semantics, profile.columns)

    unit_map = {u.column_name: u for u in units}
    assert unit_map["Temp"].detected_unit == "Kelvin"
    assert unit_map["Temp"].conversion_required is True

    assert unit_map["rainfall_in"].detected_unit == "Inches"
    assert unit_map["rainfall_in"].conversion_required is True

    assert unit_map["relative_humidity"].detected_unit == "Fraction (0.0-1.0)"
    assert unit_map["relative_humidity"].conversion_required is True


def test_capability_discovery_and_multi_disease():
    df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=20, freq="D"),
        "location": ["Zone_A"] * 20,
        "cases": np.random.randint(5, 50, size=20),
        "temperature": np.random.uniform(22.0, 32.0, size=20),
        "Disease": ["Dengue"] * 10 + ["Malaria"] * 10
    })
    profile = profile_dataset(df)
    semantics = understand_all_columns(profile)
    temporal, _ = analyze_temporal_structure(df, semantics)
    spatial = analyze_spatial_structure(df, semantics)
    caps, multi_status = discover_capabilities(df, semantics, temporal, spatial)

    assert CapabilityType.TEMPORAL_ANALYSIS in caps.supported_capabilities
    assert CapabilityType.GEOSPATIAL_ANALYSIS in caps.supported_capabilities
    assert CapabilityType.REGRESSION_MODELING in caps.supported_capabilities
    assert CapabilityType.DISEASE_STRATIFICATION in caps.supported_capabilities
    assert multi_status == MultiDiseaseStatus.MULTI_DISEASE
