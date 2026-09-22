"""Objective model evaluation metrics for regression and classification tasks."""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional
import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


@dataclass
class RegressionMetrics:
    mae: float
    rmse: float
    r2: float

    def to_dict(self) -> Dict[str, float]:
        return asdict(self)


@dataclass
class ClassificationMetrics:
    accuracy: float
    precision_weighted: float
    recall_weighted: float
    f1_weighted: float
    confusion_matrix: List[List[int]]
    classes: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> RegressionMetrics:
    """Computes MAE, RMSE, and R-squared for regression predictions."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    mae = float(mean_absolute_error(y_t, y_p))
    # Scikit-learn root_mean_squared_error or sqrt of MSE
    mse = float(mean_squared_error(y_t, y_p))
    rmse = float(np.sqrt(mse))
    
    # Handle constant or zero variance edge case for R2
    if np.var(y_t) == 0:
        r2 = 1.0 if np.allclose(y_t, y_p) else 0.0
    else:
        r2 = float(r2_score(y_t, y_p))

    return RegressionMetrics(
        mae=round(mae, 3),
        rmse=round(rmse, 3),
        r2=round(r2, 4)
    )


def evaluate_classification(y_true: np.ndarray, y_pred: np.ndarray, labels: Optional[List[str]] = None) -> ClassificationMetrics:
    """Computes accuracy, precision, recall, F1, and confusion matrix for classification."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)
    if labels is None:
        classes = sorted(list(set(y_t) | set(y_p)))
    else:
        classes = labels

    acc = float(accuracy_score(y_t, y_p))
    prec = float(precision_score(y_t, y_p, average="weighted", zero_division=0))
    rec = float(recall_score(y_t, y_p, average="weighted", zero_division=0))
    f1 = float(f1_score(y_t, y_p, average="weighted", zero_division=0))
    cm = confusion_matrix(y_t, y_p, labels=classes).tolist()

    return ClassificationMetrics(
        accuracy=round(acc, 4),
        precision_weighted=round(prec, 4),
        recall_weighted=round(rec, 4),
        f1_weighted=round(f1, 4),
        confusion_matrix=cm,
        classes=classes
    )
