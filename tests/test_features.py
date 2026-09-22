"""Tests for Phase 4: Feature Engineering and Dataset Splitting."""

import pytest
import pandas as pd
import numpy as np
from src.data.schema import COL_DATE, COL_LOCATION, COL_DISEASE_CASES, COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY
from src.features.builder import build_features, FeaturePipelineArtifacts
from src.features.selector import prepare_dataset_splits, compute_risk_categories


@pytest.fixture
def clean_features_df():
    return pd.DataFrame({
        COL_DATE: ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04", "2026-01-05"] * 4,
        COL_LOCATION: ["Hyderabad"] * 10 + ["Warangal"] * 10,
        COL_TEMPERATURE: np.linspace(25, 35, 20),
        COL_RAINFALL: np.linspace(0, 50, 20),
        COL_HUMIDITY: np.linspace(50, 85, 20),
        COL_DISEASE_CASES: [10, 15, 22, 35, 50, 55, 60, 45, 30, 20, 5, 8, 12, 18, 25, 30, 32, 28, 15, 10]
    })


def test_build_features_training_and_inference_parity(clean_features_df):
    feat_df, artifacts = build_features(clean_features_df)
    assert len(artifacts.location_vocabulary) == 2
    assert "loc_hyderabad" in artifacts.feature_names
    assert "loc_warangal" in artifacts.feature_names
    assert "temp_humidity_index" in feat_df.columns
    assert "month" in feat_df.columns

    # Test inference mode with single record
    single_input = pd.DataFrame({
        COL_DATE: ["2026-06-15"],
        COL_LOCATION: ["Hyderabad"],
        COL_TEMPERATURE: [32.0],
        COL_RAINFALL: [10.0],
        COL_HUMIDITY: [70.0]
    })
    inf_feat, _ = build_features(single_input, artifacts=artifacts)
    for col in artifacts.feature_names:
        assert col in inf_feat.columns
    assert inf_feat["loc_hyderabad"].iloc[0] == 1
    assert inf_feat["loc_warangal"].iloc[0] == 0


def test_dataset_splits_and_risk_thresholds(clean_features_df):
    feat_df, artifacts = build_features(clean_features_df)
    splits = prepare_dataset_splits(feat_df, artifacts, test_size=0.25)
    
    assert len(splits.X_train) == 15
    assert len(splits.X_test) == 5
    assert len(splits.y_train_reg) == 15
    assert set(splits.y_train_clf.unique()).issubset({"Low", "Moderate", "High"})
    assert "low_max" in splits.risk_thresholds
