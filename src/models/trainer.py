"""Model training, candidate model comparison, and artifact bundling."""

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from src.models.registry import MLTask, ModelAlgorithm
from src.features.builder import FeaturePipelineArtifacts
from src.features.selector import DatasetSplits
from src.evaluation.metrics import RegressionMetrics, evaluate_regression, evaluate_classification


@dataclass
class CandidateModelResult:
    algorithm_name: str
    train_metrics: Dict[str, float]
    test_metrics: Dict[str, float]
    feature_importances: Dict[str, float] = field(default_factory=dict)


@dataclass
class TrainedModelPackage:
    model_id: str
    task: str
    best_algorithm: str
    trained_at: str
    feature_names: List[str]
    candidate_comparisons: List[Dict[str, Any]]
    test_metrics: Dict[str, float]
    feature_importances: Dict[str, float]
    risk_thresholds: Dict[str, float]
    pipeline_artifacts: Dict[str, Any]
    model_object: Any = field(default=None, repr=False)

    def to_summary_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id,
            "task": self.task,
            "best_algorithm": self.best_algorithm,
            "trained_at": self.trained_at,
            "feature_names": self.feature_names,
            "candidate_comparisons": self.candidate_comparisons,
            "test_metrics": self.test_metrics,
            "feature_importances": self.feature_importances,
            "risk_thresholds": self.risk_thresholds
        }


def train_and_evaluate_models(
    splits: DatasetSplits,
    pipeline_artifacts: FeaturePipelineArtifacts
) -> TrainedModelPackage:
    """
    Trains candidate regression models (Linear Regression and Random Forest Regressor),
    evaluates them on the holdout test set, compares their performance,
    and returns a packaged trained model with full transparency metadata.
    """
    candidates = [
        (ModelAlgorithm.LINEAR_REGRESSION.value, LinearRegression()),
        (ModelAlgorithm.RANDOM_FOREST_REGRESSOR.value, RandomForestRegressor(n_estimators=100, random_state=42))
    ]

    candidate_results: List[CandidateModelResult] = []
    fitted_models: Dict[str, Any] = {}

    for name, model in candidates:
        model.fit(splits.X_train, splits.y_train_reg)
        fitted_models[name] = model

        # Evaluate on train
        y_train_pred = model.predict(splits.X_train)
        train_metrics = evaluate_regression(splits.y_train_reg, y_train_pred).to_dict()

        # Evaluate on test
        y_test_pred = model.predict(splits.X_test)
        # Ensure non-negative case predictions
        y_test_pred = np.maximum(y_test_pred, 0.0)
        test_metrics = evaluate_regression(splits.y_test_reg, y_test_pred).to_dict()

        # Extract feature importances or standardized coefficients
        importances: Dict[str, float] = {}
        if hasattr(model, "feature_importances_"):
            raw_imp = model.feature_importances_
            importances = {
                feat: round(float(imp), 4)
                for feat, imp in zip(splits.X_train.columns, raw_imp)
            }
        elif hasattr(model, "coef_"):
            raw_coef = np.abs(model.coef_)
            total = np.sum(raw_coef) if np.sum(raw_coef) > 0 else 1.0
            importances = {
                feat: round(float(c / total), 4)
                for feat, c in zip(splits.X_train.columns, raw_coef)
            }

        # Sort feature importances descending
        sorted_importances = dict(sorted(importances.items(), key=lambda item: item[1], reverse=True))

        candidate_results.append(CandidateModelResult(
            algorithm_name=name,
            train_metrics=train_metrics,
            test_metrics=test_metrics,
            feature_importances=sorted_importances
        ))

    # Champion selection rule: lower test RMSE wins
    best_candidate = min(candidate_results, key=lambda c: c.test_metrics["rmse"])
    best_algorithm = best_candidate.algorithm_name
    best_model_obj = fitted_models[best_algorithm]

    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    model_id = f"smop_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    return TrainedModelPackage(
        model_id=model_id,
        task=MLTask.REGRESSION.value,
        best_algorithm=best_algorithm,
        trained_at=now_iso,
        feature_names=list(splits.X_train.columns),
        candidate_comparisons=[asdict(c) for c in candidate_results],
        test_metrics=best_candidate.test_metrics,
        feature_importances=best_candidate.feature_importances,
        risk_thresholds=splits.risk_thresholds,
        pipeline_artifacts=asdict(pipeline_artifacts),
        model_object=best_model_obj
    )
