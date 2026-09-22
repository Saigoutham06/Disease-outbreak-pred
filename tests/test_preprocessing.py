"""Tests for Phase 3: Data Validation and Preprocessing."""

import pytest
import pandas as pd
import numpy as np
from src.data.schema import COL_DATE, COL_LOCATION, COL_DISEASE_CASES, COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY
from src.preprocessing.validator import validate_records
from src.preprocessing.cleaner import clean_and_preprocess_data


@pytest.fixture
def raw_sample_df():
    return pd.DataFrame({
        COL_DATE: ["2026-01-01", "2026-01-02", "2026-01-02", "2026-01-03", "2026-01-04"],
        COL_LOCATION: ["hyderabad", "Hyderabad ", "Hyderabad", "warangal", "warangal"],
        COL_TEMPERATURE: [28.0, np.nan, 29.0, 31.0, 150.0],  # 150 is out of bounds
        COL_RAINFALL: [10.0, 5.0, 5.0, -10.0, 0.0],          # -10 is out of bounds
        COL_HUMIDITY: [60.0, 65.0, 65.0, 70.0, 110.0],       # 110 is out of bounds
        COL_DISEASE_CASES: [50, 55, 55, -5, np.nan]          # -5 is invalid, nan is missing
    })


def test_validator_detects_out_of_bounds(raw_sample_df):
    report = validate_records(raw_sample_df)
    assert not report.is_valid  # because of negative disease cases
    assert COL_DISEASE_CASES in report.out_of_bounds_counts
    assert COL_TEMPERATURE in report.out_of_bounds_counts
    assert COL_RAINFALL in report.out_of_bounds_counts
    assert COL_HUMIDITY in report.out_of_bounds_counts


def test_cleaner_imputes_and_deduplicates(raw_sample_df):
    clean_df, meta = clean_and_preprocess_data(raw_sample_df)
    
    # Negative cases and NaN cases should have been dropped for training
    assert len(clean_df) == 2  # rows 0 and the deduplicated pair of row 1 & 2
    assert meta.dropped_target_na_rows == 2
    assert meta.deduplicated_rows == 1
    
    # Missing temperature should have been imputed
    assert not clean_df[COL_TEMPERATURE].isna().any()
    assert COL_TEMPERATURE in meta.imputed_values
    
    # Locations normalized to Title Case
    assert set(clean_df[COL_LOCATION].unique()) == {"Hyderabad"}


def test_cleaner_preserves_precomputed_imputers_for_inference():
    inference_df = pd.DataFrame({
        COL_DATE: ["2026-02-01"],
        COL_LOCATION: ["Hyderabad"],
        COL_TEMPERATURE: [np.nan],
        COL_RAINFALL: [np.nan],
        COL_HUMIDITY: [np.nan]
    })
    imputers = {COL_TEMPERATURE: 27.5, COL_RAINFALL: 12.0, COL_HUMIDITY: 64.0}
    clean_df, meta = clean_and_preprocess_data(inference_df, precomputed_imputers=imputers)
    
    assert float(clean_df[COL_TEMPERATURE].iloc[0]) == 27.5
    assert float(clean_df[COL_RAINFALL].iloc[0]) == 12.0
    assert float(clean_df[COL_HUMIDITY].iloc[0]) == 64.0
