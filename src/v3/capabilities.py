"""V3 Analytical Capability Discovery & Multi-Disease Understanding."""

from typing import Dict, List, Tuple
import pandas as pd
from src.v3.contracts import (
    CapabilityReport,
    CapabilityType,
    ColumnSemantics,
    MultiDiseaseStatus,
    SemanticRole,
    SpatialStructure,
    TemporalStructure
)


def discover_capabilities(
    df: pd.DataFrame,
    semantics: Dict[str, ColumnSemantics],
    temporal: TemporalStructure,
    spatial: SpatialStructure
) -> Tuple[CapabilityReport, MultiDiseaseStatus]:
    """
    Evaluates what analytical capabilities the dataset can legitimately support
    based purely on evidenced features, without fabricating claims.
    """
    supported: List[CapabilityType] = []
    unsupported: List[CapabilityType] = []
    justifications: Dict[str, str] = {}

    # 1. Descriptive Analytics (always supported if rows > 0)
    if len(df) > 0:
        supported.append(CapabilityType.DESCRIPTIVE_ANALYTICS)
        justifications[CapabilityType.DESCRIPTIVE_ANALYTICS.value] = f"Dataset contains {len(df)} records across {len(df.columns)} columns."
    else:
        unsupported.append(CapabilityType.DESCRIPTIVE_ANALYTICS)
        justifications[CapabilityType.DESCRIPTIVE_ANALYTICS.value] = "Dataset contains zero rows."

    # 2. Temporal Analysis
    has_target = any(s.semantic_role == SemanticRole.TARGET_CASES for s in semantics.values())
    if temporal.has_temporal_data and has_target:
        supported.append(CapabilityType.TEMPORAL_ANALYSIS)
        justifications[CapabilityType.TEMPORAL_ANALYSIS.value] = f"Temporal series detected spanning {temporal.span_days or 0} days with target incidence."
    else:
        unsupported.append(CapabilityType.TEMPORAL_ANALYSIS)
        justifications[CapabilityType.TEMPORAL_ANALYSIS.value] = "Requires valid temporal dimensions and target case counts."

    # 3. Geospatial Analysis
    if spatial.has_spatial_data:
        supported.append(CapabilityType.GEOSPATIAL_ANALYSIS)
        justifications[CapabilityType.GEOSPATIAL_ANALYSIS.value] = f"Spatial granularity '{spatial.primary_granularity.value}' detected with {spatial.unique_locations_count} distinct zones."
    else:
        unsupported.append(CapabilityType.GEOSPATIAL_ANALYSIS)
        justifications[CapabilityType.GEOSPATIAL_ANALYSIS.value] = "No spatial administrative or coordinate attributes detected."

    # 4. Environmental Analysis
    env_roles = [SemanticRole.TEMPERATURE, SemanticRole.RAINFALL, SemanticRole.HUMIDITY, SemanticRole.ENVIRONMENTAL_OTHER]
    found_env = [col for col, s in semantics.items() if s.semantic_role in env_roles]
    if found_env:
        supported.append(CapabilityType.ENVIRONMENTAL_ANALYSIS)
        justifications[CapabilityType.ENVIRONMENTAL_ANALYSIS.value] = f"Environmental covariates present: {', '.join(found_env)}."
    else:
        unsupported.append(CapabilityType.ENVIRONMENTAL_ANALYSIS)
        justifications[CapabilityType.ENVIRONMENTAL_ANALYSIS.value] = "No temperature, rainfall, or humidity indicators present."

    # 5. Multi-Disease Status & Disease Stratification
    disease_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.DISEASE_NAME]
    multi_disease_status = MultiDiseaseStatus.NOT_APPLICABLE

    if disease_cols:
        d_col = disease_cols[0]
        unique_diseases = df[d_col].dropna().astype(str).str.strip().unique().tolist()
        if len(unique_diseases) > 1:
            multi_disease_status = MultiDiseaseStatus.MULTI_DISEASE
            supported.append(CapabilityType.DISEASE_STRATIFICATION)
            justifications[CapabilityType.DISEASE_STRATIFICATION.value] = (
                f"Multi-pathogen panel detected ({len(unique_diseases)} diseases: {', '.join(unique_diseases[:4])}...)."
            )
        else:
            multi_disease_status = MultiDiseaseStatus.SINGLE_DISEASE
            justifications[CapabilityType.DISEASE_STRATIFICATION.value] = f"Single condition dataset ('{unique_diseases[0] if unique_diseases else 'N/A'}')."
    else:
        unsupported.append(CapabilityType.DISEASE_STRATIFICATION)
        justifications[CapabilityType.DISEASE_STRATIFICATION.value] = "No explicit disease dimension found."

    # 6. Machine Learning Regression & Classification
    if has_target and temporal.has_temporal_data and spatial.has_spatial_data:
        supported.append(CapabilityType.REGRESSION_MODELING)
        supported.append(CapabilityType.CLASSIFICATION_MODELING)
        justifications[CapabilityType.REGRESSION_MODELING.value] = "Satisfies core spatio-temporal epidemiological regression contract."
        justifications[CapabilityType.CLASSIFICATION_MODELING.value] = "Supports dynamic risk stratification into Low, Moderate, and High tiers."
    else:
        unsupported.append(CapabilityType.REGRESSION_MODELING)
        unsupported.append(CapabilityType.CLASSIFICATION_MODELING)
        justifications[CapabilityType.REGRESSION_MODELING.value] = "Lacks required triad (target cases + temporal dimension + spatial dimension)."
        justifications[CapabilityType.CLASSIFICATION_MODELING.value] = "Cannot classify risk without continuous case counts."

    # 7. Outbreak Early Warning
    if temporal.has_temporal_data and (temporal.span_days or 0) >= 14 and has_target:
        supported.append(CapabilityType.OUTBREAK_EARLY_WARNING)
        justifications[CapabilityType.OUTBREAK_EARLY_WARNING.value] = f"Longitudinal surveillance series of {temporal.span_days} days allows outbreak momentum modeling."
    else:
        unsupported.append(CapabilityType.OUTBREAK_EARLY_WARNING)
        justifications[CapabilityType.OUTBREAK_EARLY_WARNING.value] = "Surveillance duration too short or insufficient longitudinal records."

    report = CapabilityReport(
        supported_capabilities=supported,
        unsupported_capabilities=unsupported,
        capability_justifications=justifications
    )

    return report, multi_disease_status
