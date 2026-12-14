"""V3 Model Contract Engine — declarative contract evaluation for predictive modeling."""

from typing import Dict, List, Set, Tuple
from src.v3.contracts import (
    CompatibilityStatus,
    ModelContract,
    SemanticRole,
    SpatialStructure,
    TemporalStructure
)


# Standard V1 Epidemiological Regression Contract
V1_REGRESSION_CONTRACT = ModelContract(
    contract_id="v1_epidemiological_regression",
    target_role=SemanticRole.TARGET_CASES,
    mandatory_roles=[
        SemanticRole.DATE,
        SemanticRole.LOCATION,
        SemanticRole.TARGET_CASES
    ],
    optional_roles=[
        SemanticRole.TEMPERATURE,
        SemanticRole.RAINFALL,
        SemanticRole.HUMIDITY,
        SemanticRole.PREVIOUS_CASES
    ],
    description="V1 core multi-algorithm tournament (Linear Regression vs Random Forest Regressor) with spatio-temporal features"
)


class ModelContractEngine:
    """
    Evaluates whether a profiled dataset satisfies or can be adapted to satisfy
    the active machine learning model contract.
    """
    def __init__(self, contract: ModelContract = V1_REGRESSION_CONTRACT):
        self.contract = contract

    def evaluate(
        self,
        identified_roles: Set[SemanticRole],
        temporal: TemporalStructure,
        spatial: SpatialStructure
    ) -> Tuple[CompatibilityStatus, List[str]]:
        """
        Determines compatibility status and diagnostic rationale.
        """
        diagnostics: List[str] = []
        
        # 1. Target check
        has_target = self.contract.target_role in identified_roles
        if not has_target:
            diagnostics.append(f"Missing mandatory target '{self.contract.target_role.value}'.")

        # 2. Temporal check
        has_direct_date = SemanticRole.DATE in identified_roles
        can_synthesize_date = temporal.has_temporal_data and temporal.is_composite
        has_temporal = has_direct_date or can_synthesize_date
        if not has_temporal:
            diagnostics.append("Missing temporal dimension (neither date string nor composite year/month/day found).")

        # 3. Spatial check
        has_direct_loc = SemanticRole.LOCATION in identified_roles
        has_hierarchical_loc = spatial.has_spatial_data and spatial.location_column is not None
        has_spatial = has_direct_loc or has_hierarchical_loc
        if not has_spatial:
            diagnostics.append("Missing spatial dimension (no location, district, or city column identified).")

        # Overall status resolution
        if not has_target or not has_temporal or not has_spatial:
            diagnostics.append("Dataset does not satisfy minimum mandatory features for V1 regression modeling.")
            return CompatibilityStatus.INCOMPLETE, diagnostics

        # Check if adaptation is needed (e.g. composite date synthesis or hierarchical location mapping)
        needs_adaptation = can_synthesize_date or (not has_direct_loc and has_hierarchical_loc)
        
        # Check optional environmental features
        missing_optional = [r.value for r in self.contract.optional_roles if r not in identified_roles]
        if missing_optional:
            diagnostics.append(
                f"Optional environmental features not present: {', '.join(missing_optional)}. Baseline median imputation will apply."
            )

        if needs_adaptation:
            diagnostics.append("Dataset satisfies requirements via safe V3 autonomous adaptation transformations.")
            return CompatibilityStatus.ADAPTABLE, diagnostics

        diagnostics.append("Dataset directly satisfies the model contract requirements.")
        return CompatibilityStatus.COMPATIBLE, diagnostics
