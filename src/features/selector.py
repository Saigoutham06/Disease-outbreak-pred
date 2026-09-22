"""Feature selection, target extraction, and dataset splitting."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from src.data.schema import COL_DISEASE_CASES
from src.features.builder import FeaturePipelineArtifacts


@dataclass
class DatasetSplits:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train_reg: pd.Series
    y_test_reg: pd.Series
    y_train_clf: pd.Series
    y_test_clf: pd.Series
    risk_thresholds: Dict[str, float] = field(default_factory=dict)


def compute_risk_categories(
    cases_series: pd.Series,
    low_thresh: Optional[float] = None,
    mod_thresh: Optional[float] = None
) -> Tuple[pd.Series, Dict[str, float]]:
    """
    Computes risk category series ('Low', 'Moderate', 'High').
    If thresholds are not provided, uses 33rd and 66th percentiles of cases.
    """
    if low_thresh is None or mod_thresh is None:
        p33 = float(np.percentile(cases_series.dropna(), 33.3))
        p66 = float(np.percentile(cases_series.dropna(), 66.7))
        low_thresh = max(round(p33, 1), 5.0)
        mod_thresh = max(round(p66, 1), low_thresh + 5.0)

    def assign_category(val: float) -> str:
        if pd.isna(val):
            return "Unknown"
        if val <= low_thresh:
            return "Low"
        elif val <= mod_thresh:
            return "Moderate"
        else:
            return "High"

    categories = cases_series.apply(assign_category)
    thresholds = {"low_max": low_thresh, "moderate_max": mod_thresh}
    return categories, thresholds


def prepare_dataset_splits(
    feature_df: pd.DataFrame,
    artifacts: FeaturePipelineArtifacts,
    test_size: float = 0.2,
    random_state: int = 42
) -> DatasetSplits:
    """
    Extracts feature matrix X according to artifacts.feature_names and separates
    regression target and derived classification target.
    """
    feature_cols = [c for c in artifacts.feature_names if c in feature_df.columns]
    X = feature_df[feature_cols].copy()
    y_reg = pd.to_numeric(feature_df[COL_DISEASE_CASES], errors="coerce").fillna(0.0)

    y_clf, thresholds = compute_risk_categories(y_reg)

    X_train, X_test, y_train_reg, y_test_reg, y_train_clf, y_test_clf = train_test_split(
        X, y_reg, y_clf, test_size=test_size, random_state=random_state
    )

    return DatasetSplits(
        X_train=X_train,
        X_test=X_test,
        y_train_reg=y_train_reg,
        y_test_reg=y_test_reg,
        y_train_clf=y_train_clf,
        y_test_clf=y_test_clf,
        risk_thresholds=thresholds
    )
