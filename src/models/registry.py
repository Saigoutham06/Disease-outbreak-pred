"""Model architecture registry and task identifiers."""

from enum import Enum


class MLTask(str, Enum):
    REGRESSION = "regression"
    CLASSIFICATION = "classification"


class ModelAlgorithm(str, Enum):
    LINEAR_REGRESSION = "Linear Regression"
    RANDOM_FOREST_REGRESSOR = "Random Forest Regressor"
    LOGISTIC_REGRESSION = "Logistic Regression"
    RANDOM_FOREST_CLASSIFIER = "Random Forest Classifier"
