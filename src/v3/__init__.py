"""SMOP V3 Autonomous Dataset Understanding & Compatibility Engine."""

from src.v3.contracts import (
    AdaptationPlan,
    CapabilityReport,
    CapabilityType,
    ColumnProfile,
    ColumnSemantics,
    CompatibilityStatus,
    ConfidenceLevel,
    DatasetProfile,
    ModelContract,
    MultiDiseaseStatus,
    QualityIssue,
    QualityReport,
    SemanticRole,
    SpatialGranularity,
    SpatialStructure,
    TemporalGranularity,
    TemporalStructure,
    TransformationStep,
    UnitFinding,
    V3UnderstandingResult
)
from src.v3.engine import V3DatasetUnderstandingEngine
from src.v3.profiler import profile_dataset
from src.v3.semantic import understand_all_columns
from src.v3.temporal import analyze_temporal_structure
from src.v3.spatial import analyze_spatial_structure
from src.v3.units import analyze_units
from src.v3.quality import assess_data_quality
from src.v3.capabilities import discover_capabilities
from src.v3.model_contract import ModelContractEngine, V1_REGRESSION_CONTRACT
from src.v3.planner import create_adaptation_plan
from src.v3.integration import enable_v3_adaptation, disable_v3_adaptation

__version__ = "3.0.0"

__all__ = [
    "V3DatasetUnderstandingEngine",
    "DatasetProfile",
    "ColumnProfile",
    "ColumnSemantics",
    "TemporalStructure",
    "SpatialStructure",
    "UnitFinding",
    "QualityReport",
    "QualityIssue",
    "CapabilityReport",
    "CapabilityType",
    "ModelContract",
    "AdaptationPlan",
    "TransformationStep",
    "V3UnderstandingResult",
    "SemanticRole",
    "SpatialGranularity",
    "TemporalGranularity",
    "ConfidenceLevel",
    "MultiDiseaseStatus",
    "CompatibilityStatus",
    "V1_REGRESSION_CONTRACT",
    "profile_dataset",
    "understand_all_columns",
    "analyze_temporal_structure",
    "analyze_spatial_structure",
    "analyze_units",
    "assess_data_quality",
    "discover_capabilities",
    "ModelContractEngine",
    "create_adaptation_plan",
    "enable_v3_adaptation",
    "disable_v3_adaptation"
]
