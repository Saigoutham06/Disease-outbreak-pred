"""Tests for V2 Dynamic Dataset Adaptation Engine."""

import pytest
import pandas as pd
import numpy as np
from src.adaptation.profiler import profile_schema, extract_unit_hint
from src.adaptation.mapper import SemanticMapper
from src.adaptation.normalizer import TypeAndUnitNormalizer
from src.adaptation.compatibility import FeatureCompatibilityEngine
from src.adaptation.pipeline import DatasetAdaptationPipeline
from src.adaptation.contracts import MappingStatus, CompatibilityStatus


@pytest.fixture
def non_standard_raw_df():
    return pd.DataFrame({
        "Observation_Date": ["2026-03-01", "2026-03-02", "2026-03-03", "2026-03-04"],
        "District_Name": ["Karimnagar", "Karimnagar", "Warangal", "Warangal"],
        "Temp_Fahrenheit": ["86.0", "89.6", "91.4", "87.8"], # String numbers in Fahrenheit
        "Precipitation (inches)": ["0.5", "1.2", "0.0", "0.2"], # String numbers in inches
        "Relative_Humidity": ["65%", "70%", "60%", "58%"],     # Strings with percent sign
        "Reported_Outbreak_Cases": [42, 55, 38, 40],
        "Patient_Notes": ["note1", "note2", "note3", "note4"] # Irrelevant column
    })


def test_unit_hint_extraction():
    assert extract_unit_hint("Temp (deg F)") == "fahrenheit"
    assert extract_unit_hint("Precipitation (mm)") == "millimeters"
    assert extract_unit_hint("Rainfall (inches)") == "inches"
    assert extract_unit_hint("Humidity (%)") == "percentage"
    assert extract_unit_hint("City") is None


def test_schema_profiler(non_standard_raw_df):
    prof = profile_schema(non_standard_raw_df)
    assert prof.row_count == 4
    assert prof.column_count == 7
    assert "Observation_Date" in prof.date_candidate_columns
    assert "District_Name" in prof.location_candidate_columns
    assert "Reported_Outbreak_Cases" in prof.target_candidate_columns
    assert prof.columns["Temp_Fahrenheit"].unit_hint == "fahrenheit"


def test_semantic_mapper(non_standard_raw_df):
    prof = profile_schema(non_standard_raw_df)
    mapper = SemanticMapper()
    mapping_rep = mapper.map_schema(prof)

    assert mapping_rep.is_viable
    assert mapping_rep.mapped_columns["date"] == "Observation_Date"
    assert mapping_rep.mapped_columns["location"] == "District_Name"
    assert mapping_rep.mapped_columns["temperature"] == "Temp_Fahrenheit"
    assert mapping_rep.mapped_columns["rainfall"] == "Precipitation (inches)"
    assert mapping_rep.mapped_columns["humidity"] == "Relative_Humidity"
    assert mapping_rep.mapped_columns["disease_cases"] == "Reported_Outbreak_Cases"
    assert "Patient_Notes" in mapping_rep.dropped_columns


def test_type_and_unit_normalization(non_standard_raw_df):
    prof = profile_schema(non_standard_raw_df)
    mapper = SemanticMapper()
    mapping_rep = mapper.map_schema(prof)

    normalizer = TypeAndUnitNormalizer()
    norm_df, norm_rep = normalizer.normalize(
        non_standard_raw_df,
        mapping=mapping_rep.mapped_columns,
        column_profiles=prof.columns
    )

    # 86.0 F -> (86 - 32) * 5/9 = 30.0 C
    assert abs(float(norm_df["Temp_Fahrenheit"].iloc[0]) - 30.0) < 0.1
    # 0.5 inches -> 0.5 * 25.4 = 12.7 mm
    assert abs(float(norm_df["Precipitation (inches)"].iloc[0]) - 12.7) < 0.1
    # 65% -> 65.0
    assert float(norm_df["Relative_Humidity"].iloc[0]) == 65.0
    assert len(norm_rep.conversions_applied) > 0


def test_feature_compatibility_engine():
    comp = FeatureCompatibilityEngine()
    # Missing disease_cases
    rep_inc = comp.evaluate(["date", "location", "temperature"])
    assert rep_inc.status == CompatibilityStatus.INCOMPLETE
    assert "disease_cases" in rep_inc.missing_features

    # All mandatory features present
    rep_comp = comp.evaluate(["date", "location", "disease_cases", "temperature"])
    assert rep_comp.status == CompatibilityStatus.COMPATIBLE


def test_end_to_end_adaptation_pipeline(non_standard_raw_df):
    original_copy = non_standard_raw_df.copy(deep=True)
    pipeline = DatasetAdaptationPipeline()
    res = pipeline.adapt(non_standard_raw_df, filename="non_standard.csv")

    # Verify source file immutability: input dataframe was NOT altered
    pd.testing.assert_frame_equal(non_standard_raw_df, original_copy)

    assert res.is_compatible
    assert res.canonical_df is not None
    assert "date" in res.canonical_df.columns
    assert "location" in res.canonical_df.columns
    assert "temperature" in res.canonical_df.columns
    assert "rainfall" in res.canonical_df.columns
    assert "humidity" in res.canonical_df.columns
    assert "disease_cases" in res.canonical_df.columns
    assert res.lineage.source_filename == "non_standard.csv"
