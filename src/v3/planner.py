"""V3 Adaptation Planner — inspectable, deterministic adaptation plan construction."""

from datetime import datetime
from typing import Dict, List, Optional, Set
from src.v3.contracts import (
    AdaptationPlan,
    ColumnSemantics,
    CompatibilityStatus,
    SemanticRole,
    SpatialStructure,
    TemporalStructure,
    TransformationStep,
    UnitFinding
)


def create_adaptation_plan(
    semantics: Dict[str, ColumnSemantics],
    temporal: TemporalStructure,
    spatial: SpatialStructure,
    units: List[UnitFinding],
    compatibility: CompatibilityStatus,
    compat_diagnostics: List[str]
) -> AdaptationPlan:
    """
    Constructs an explicit, deterministic transformation plan to adapt the dataset
    to the canonical representation required by V2 and V1.
    """
    steps: List[TransformationStep] = []
    plan_id = f"v3_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # 1. Unnamed or Index artifacts to drop
    for col, sem in semantics.items():
        if sem.semantic_role == SemanticRole.METADATA:
            steps.append(TransformationStep(
                step_type="DROP_METADATA",
                source_columns=[col],
                target_column=col,
                description=f"Remove serial metadata/index column '{col}'"
            ))

    # 2. Date synthesis
    if temporal.has_temporal_data and temporal.is_composite:
        steps.append(TransformationStep(
            step_type="SYNTHESIZE_DATE",
            source_columns=temporal.date_columns,
            target_column="date",
            description=f"Synthesize canonical ISO date from composite fields: {', '.join(temporal.date_columns)}",
            parameters={"formula": temporal.synthesis_formula}
        ))

    # 3. Unit conversions
    for u in units:
        if u.conversion_required and u.conversion_formula:
            steps.append(TransformationStep(
                step_type="CONVERT_UNIT",
                source_columns=[u.column_name],
                target_column=u.column_name,
                description=f"Convert '{u.column_name}' from {u.detected_unit} to {u.standard_unit}",
                parameters={
                    "formula": u.conversion_formula,
                    "from_unit": u.detected_unit,
                    "to_unit": u.standard_unit
                }
            ))

    # 4. Canonical Column Mapping
    # Spatial unit mapping
    if spatial.location_column and spatial.location_column not in ["location"]:
        steps.append(TransformationStep(
            step_type="MAP_COLUMN",
            source_columns=[spatial.location_column],
            target_column="location",
            description=f"Map primary spatial unit '{spatial.location_column}' ({spatial.primary_granularity.value}) to canonical 'location'"
        ))

    # Preserve higher-level administrative hierarchy columns without colliding with canonical location
    non_primary_hierarchy = [h for h in spatial.hierarchy if h != spatial.location_column and h in semantics]
    for idx, h_col in enumerate(non_primary_hierarchy):
        target_name = f"admin_hierarchy_{idx + 1}"
        steps.append(TransformationStep(
            step_type="MAP_COLUMN",
            source_columns=[h_col],
            target_column=target_name,
            description=f"Preserve administrative hierarchy field '{h_col}' as '{target_name}'"
        ))

    # Other canonical targets
    for col, sem in semantics.items():
        # Avoid overriding synthesized date or mapped location
        if sem.canonical_target and sem.canonical_target not in ["date", "location"] and col != sem.canonical_target:
            steps.append(TransformationStep(
                step_type="MAP_COLUMN",
                source_columns=[col],
                target_column=sem.canonical_target,
                description=f"Map source field '{col}' ({sem.semantic_role.value}) to canonical '{sem.canonical_target}'"
            ))

    is_executable = (compatibility in [CompatibilityStatus.COMPATIBLE, CompatibilityStatus.ADAPTABLE])

    rationale = (
        "Dataset satisfies model compatibility via explicit V3 adaptation transformations."
        if is_executable else
        "Dataset cannot be adapted for predictive modeling due to missing core features."
    )

    return AdaptationPlan(
        plan_id=plan_id,
        is_executable=is_executable,
        steps=steps,
        rationale=rationale,
        model_compatibility=compatibility,
        diagnostics=compat_diagnostics
    )
