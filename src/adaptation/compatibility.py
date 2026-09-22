"""Model feature compatibility engine validating adapted datasets against model requirements."""

from typing import List, Set
from src.adaptation.contracts import (
    CompatibilityReport,
    CompatibilityStatus
)
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_DISEASE_CASES,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    COL_PREVIOUS_CASES
)


MANDATORY_MODEL_FEATURES: List[str] = [
    COL_DATE,
    COL_LOCATION,
    COL_DISEASE_CASES
]

ENVIRONMENTAL_FEATURES: List[str] = [
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY
]


class FeatureCompatibilityEngine:
    """
    Evaluates whether an adapted canonical dataset satisfies the feature contract
    required by the V1 ML model and analytical pipeline.
    """
    def evaluate(self, available_canonical_fields: List[str]) -> CompatibilityReport:
        avail_set: Set[str] = set(available_canonical_fields)
        missing_mandatory = [f for f in MANDATORY_MODEL_FEATURES if f not in avail_set]
        missing_env = [f for f in ENVIRONMENTAL_FEATURES if f not in avail_set]
        
        diagnostics = []

        if missing_mandatory:
            diagnostics.append(
                f"Missing mandatory core features required for predictive modeling: {', '.join(missing_mandatory)}."
            )
            return CompatibilityReport(
                status=CompatibilityStatus.INCOMPLETE,
                required_features=MANDATORY_MODEL_FEATURES,
                available_features=list(available_canonical_fields),
                missing_features=missing_mandatory,
                diagnostic_messages=diagnostics
            )

        if missing_env:
            diagnostics.append(
                f"Dataset lacks some environmental features ({', '.join(missing_env)}). "
                "Baseline environmental imputation will be applied by V1 preprocessor."
            )

        return CompatibilityReport(
            status=CompatibilityStatus.COMPATIBLE,
            required_features=MANDATORY_MODEL_FEATURES,
            available_features=list(available_canonical_fields),
            missing_features=[],
            diagnostic_messages=diagnostics
        )
