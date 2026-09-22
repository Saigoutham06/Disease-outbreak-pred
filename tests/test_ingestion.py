"""Tests for Phase 2: Data Ingestion, Schema Handling, and Profiling."""

import io
import pytest
import pandas as pd
from src.data.loader import load_dataset, DataIngestionError
from src.data.schema import detect_and_map_columns, standardize_dataframe, COL_DATE, COL_LOCATION, COL_DISEASE_CASES
from src.data.profiler import profile_dataset


@pytest.fixture
def clean_csv_bytes():
    csv_data = """Date,City,Temperature,Rainfall,Humidity,Disease_Cases
2026-01-01,Hyderabad,28.5,12.0,65.0,45
2026-01-02,Hyderabad,29.0,8.5,62.0,48
2026-01-01,Warangal,27.0,15.2,70.0,30
2026-01-02,Warangal,27.5,10.0,68.0,32
"""
    return csv_data.encode("utf-8")


@pytest.fixture
def missing_values_csv_bytes():
    csv_data = """date,location,temperature,rainfall,disease_cases
2026-01-01,Hyderabad,28.5,,45
2026-01-02,Hyderabad,,8.5,48
2026-01-03,Hyderabad,30.0,0.0,
"""
    return csv_data.encode("utf-8")


def test_load_dataset_csv_success(clean_csv_bytes):
    df, meta = load_dataset(clean_csv_bytes, filename="cases.csv")
    assert not df.empty
    assert len(df) == 4
    assert meta["format"] == "csv"


def test_load_dataset_unsupported_format():
    with pytest.raises(DataIngestionError, match="Unsupported file format"):
        load_dataset(b"some content", filename="data.txt")


def test_schema_mapping_and_standardization(clean_csv_bytes):
    df, _ = load_dataset(clean_csv_bytes, filename="cases.csv")
    schema_res = detect_and_map_columns(df)
    assert schema_res.is_valid
    assert COL_DATE in schema_res.mapped_columns
    assert COL_LOCATION in schema_res.mapped_columns
    assert COL_DISEASE_CASES in schema_res.mapped_columns

    std_df = standardize_dataframe(df, schema_res.mapped_columns)
    assert COL_DATE in std_df.columns
    assert COL_LOCATION in std_df.columns
    assert COL_DISEASE_CASES in std_df.columns


def test_schema_missing_required_columns():
    df = pd.DataFrame({"random_col": [1, 2, 3], "another_col": ["a", "b", "c"]})
    schema_res = detect_and_map_columns(df)
    assert not schema_res.is_valid
    assert len(schema_res.missing_required) > 0


def test_profiler_reports_health(clean_csv_bytes, missing_values_csv_bytes):
    df_clean, _ = load_dataset(clean_csv_bytes, "cases.csv")
    profile_clean = profile_dataset(df_clean)
    assert profile_clean.is_valid_schema
    assert profile_clean.total_rows == 4
    assert profile_clean.locations_count == 2
    assert profile_clean.date_range is not None

    df_missing, _ = load_dataset(missing_values_csv_bytes, "missing.csv")
    profile_missing = profile_dataset(df_missing)
    assert profile_missing.is_valid_schema
    assert profile_missing.column_summaries["rainfall"]["missing_count"] == 1
    assert profile_missing.column_summaries["temperature"]["missing_count"] == 1
