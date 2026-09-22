"""Tests for Phase 5, 6, and 7: Training, Persistence, and Standalone Inference."""

import pytest
import pandas as pd
import numpy as np
from src.data.schema import COL_DATE, COL_LOCATION, COL_DISEASE_CASES, COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY
from src.features.builder import build_features
from src.features.selector import prepare_dataset_splits
from src.models.trainer import train_and_evaluate_models
from src.models.persistence import save_model, load_model
from src.inference.predictor import Predictor


@pytest.fixture
def synthetic_training_df():
    # 40 observations across 2 locations
    np.random.seed(42)
    rows = []
    for loc in ["Hyderabad", "Warangal"]:
        for d in range(1, 21):
            temp = 25.0 + (d % 10)
            rain = 5.0 + (d % 5) * 4
            hum = 55.0 + (d % 8) * 3
            # Deterministic case formula with small noise
            cases = int(max(0, 2 * temp + 0.5 * rain + (hum / 10) - 40 + np.random.randint(-2, 3)))
            rows.append({
                COL_DATE: f"2026-01-{d:02d}",
                COL_LOCATION: loc,
                COL_TEMPERATURE: temp,
                COL_RAINFALL: rain,
                COL_HUMIDITY: hum,
                COL_DISEASE_CASES: cases
            })
    return pd.DataFrame(rows)


def test_train_and_evaluate_and_persist(synthetic_training_df, tmp_path):
    feat_df, artifacts = build_features(synthetic_training_df)
    splits = prepare_dataset_splits(feat_df, artifacts, test_size=0.2)
    
    package = train_and_evaluate_models(splits, artifacts)
    assert package.best_algorithm in ["Linear Regression", "Random Forest Regressor"]
    assert len(package.candidate_comparisons) == 2
    assert "rmse" in package.test_metrics
    assert len(package.feature_importances) > 0

    # Test persistence
    saved_path = save_model(package, filename="test_model.joblib")
    assert saved_path.exists()

    loaded_package = load_model(str(saved_path))
    assert loaded_package.model_id == package.model_id
    assert loaded_package.best_algorithm == package.best_algorithm


def test_predictor_standalone_inference(synthetic_training_df):
    feat_df, artifacts = build_features(synthetic_training_df)
    splits = prepare_dataset_splits(feat_df, artifacts, test_size=0.2)
    package = train_and_evaluate_models(splits, artifacts)
    
    predictor = Predictor(package)
    input_sample = {
        COL_DATE: "2026-02-15",
        COL_LOCATION: "Hyderabad",
        COL_TEMPERATURE: 30.0,
        COL_RAINFALL: 15.0,
        COL_HUMIDITY: 65.0,
        "previous_cases": 25.0
    }
    
    result = predictor.predict(input_sample)
    assert result.predicted_cases >= 0.0
    assert result.risk_category in ["Low", "Moderate", "High"]
    assert result.model_name == package.best_algorithm
    assert "academic predictive analytics prototype" in result.disclaimer
