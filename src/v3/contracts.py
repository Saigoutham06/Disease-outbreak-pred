"""V3 Autonomous Dataset Understanding & Compatibility Engine — Core Contracts."""

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Union
import pandas as pd


class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    AMBIGUOUS = "AMBIGUOUS"


class SemanticRole(str, Enum):
    # Core target and dimension roles
    TARGET_CASES = "target_cases"
    SECONDARY_CLINICAL = "secondary_clinical"  # e.g., deaths, hospitalized
    LOCATION = "location"
    STATE = "state"
    DISTRICT = "district"
    CITY = "city"
    LATITUDE = "latitude"
    LONGITUDE = "longitude"
    DATE = "date"
    YEAR = "year"
    MONTH = "month"
    DAY = "day"
    WEEK = "week"
    DISEASE_NAME = "disease_name"
    
    # Environmental covariates
    TEMPERATURE = "temperature"
    RAINFALL = "rainfall"
    HUMIDITY = "humidity"
    PREVIOUS_CASES = "previous_cases"
    ENVIRONMENTAL_OTHER = "environmental_other"  # e.g., LAI, NDVI, wind speed
    
    # Metadata and structural roles
    IDENTIFIER = "identifier"
    METADATA = "metadata"
    UNKNOWN = "unknown"


class SpatialGranularity(str, Enum):
    COUNTRY = "country"
    STATE = "state"
    DISTRICT = "district"
    CITY = "city"
    POINT = "point"  # lat/lon coordinates
    FACILITY = "facility"
    UNKNOWN = "unknown"


class TemporalGranularity(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    COMPOSITE = "composite"  # year + month + day
    IRREGULAR = "irregular"
    UNKNOWN = "unknown"


class CapabilityType(str, Enum):
    DESCRIPTIVE_ANALYTICS = "DESCRIPTIVE_ANALYTICS"
    TEMPORAL_ANALYSIS = "TEMPORAL_ANALYSIS"
    GEOSPATIAL_ANALYSIS = "GEOSPATIAL_ANALYSIS"
    ENVIRONMENTAL_ANALYSIS = "ENVIRONMENTAL_ANALYSIS"
    DISEASE_STRATIFICATION = "DISEASE_STRATIFICATION"
    REGRESSION_MODELING = "REGRESSION_MODELING"
    CLASSIFICATION_MODELING = "CLASSIFICATION_MODELING"
    OUTBREAK_EARLY_WARNING = "OUTBREAK_EARLY_WARNING"


class MultiDiseaseStatus(str, Enum):
    SINGLE_DISEASE = "SINGLE_DISEASE"
    MULTI_DISEASE = "MULTI_DISEASE"
    MULTI_DISEASE_REQUIRES_SELECTION = "MULTI_DISEASE_REQUIRES_SELECTION"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class CompatibilityStatus(str, Enum):
    COMPATIBLE = "COMPATIBLE"
    ADAPTABLE = "ADAPTABLE"
    INCOMPLETE = "INCOMPLETE"
    INCOMPATIBLE = "INCOMPATIBLE"


@dataclass
class ColumnProfile:
    source_name: str
    inferred_type: str  # numeric, datetime, string, boolean
    total_count: int
    null_count: int
    null_percentage: float
    unique_count: int
    sample_values: List[Any] = field(default_factory=list)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    std_value: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DatasetProfile:
    source_filename: str
    total_rows: int
    total_columns: int
    columns: Dict[str, ColumnProfile]
    duplicate_rows_count: int
    memory_usage_bytes: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_filename": self.source_filename,
            "total_rows": self.total_rows,
            "total_columns": self.total_columns,
            "columns": {k: v.to_dict() for k, v in self.columns.items()},
            "duplicate_rows_count": self.duplicate_rows_count,
            "memory_usage_bytes": self.memory_usage_bytes
        }


@dataclass
class ColumnSemantics:
    source_name: str
    semantic_role: SemanticRole
    confidence: ConfidenceLevel
    evidence: List[str]
    detected_unit: Optional[str] = None
    transformation_needed: Optional[str] = None
    canonical_target: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_name": self.source_name,
            "semantic_role": self.semantic_role.value,
            "confidence": self.confidence.value,
            "evidence": self.evidence,
            "detected_unit": self.detected_unit,
            "transformation_needed": self.transformation_needed,
            "canonical_target": self.canonical_target
        }


@dataclass
class TemporalStructure:
    has_temporal_data: bool
    granularity: TemporalGranularity
    is_composite: bool  # e.g., year, month, day separated
    date_columns: List[str]  # e.g., ['date'] or ['year', 'mon', 'day']
    synthesis_formula: Optional[str] = None  # e.g., "pd.to_datetime(year, mon, day)"
    min_date: Optional[str] = None
    max_date: Optional[str] = None
    span_days: Optional[int] = None
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "has_temporal_data": self.has_temporal_data,
            "granularity": self.granularity.value,
            "is_composite": self.is_composite,
            "date_columns": self.date_columns,
            "synthesis_formula": self.synthesis_formula,
            "min_date": self.min_date,
            "max_date": self.max_date,
            "span_days": self.span_days,
            "evidence": self.evidence
        }


@dataclass
class SpatialStructure:
    has_spatial_data: bool
    primary_granularity: SpatialGranularity
    hierarchy: List[str]  # e.g., ['state_ut', 'district']
    location_column: Optional[str] = None
    latitude_column: Optional[str] = None
    longitude_column: Optional[str] = None
    unique_locations_count: int = 0
    unique_locations_sample: List[str] = field(default_factory=list)
    coordinates_valid: bool = False
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "has_spatial_data": self.has_spatial_data,
            "primary_granularity": self.primary_granularity.value,
            "hierarchy": self.hierarchy,
            "location_column": self.location_column,
            "latitude_column": self.latitude_column,
            "longitude_column": self.longitude_column,
            "unique_locations_count": self.unique_locations_count,
            "unique_locations_sample": self.unique_locations_sample,
            "coordinates_valid": self.coordinates_valid,
            "evidence": self.evidence
        }


@dataclass
class UnitFinding:
    column_name: str
    detected_unit: str  # e.g., 'Kelvin', 'Fahrenheit', 'inches', 'mm', 'Celsius'
    standard_unit: str  # e.g., 'Celsius', 'mm'
    conversion_required: bool
    conversion_formula: Optional[str] = None
    confidence: ConfidenceLevel = ConfidenceLevel.HIGH
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "column_name": self.column_name,
            "detected_unit": self.detected_unit,
            "standard_unit": self.standard_unit,
            "conversion_required": self.conversion_required,
            "conversion_formula": self.conversion_formula,
            "confidence": self.confidence.value,
            "evidence": self.evidence
        }


@dataclass
class QualityIssue:
    column_name: Optional[str]
    issue_type: str  # 'missing_values', 'outlier', 'duplicate_rows', 'invalid_range', 'coordinate_out_of_bounds'
    severity: str  # 'INFO', 'WARNING', 'CRITICAL'
    description: str
    affected_rows: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class QualityReport:
    overall_quality: str  # 'EXCELLENT', 'ACCEPTABLE', 'DEGRADED', 'UNACCEPTABLE'
    issues: List[QualityIssue] = field(default_factory=list)
    has_critical_blockers: bool = False
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_quality": self.overall_quality,
            "issues": [i.to_dict() for i in self.issues],
            "has_critical_blockers": self.has_critical_blockers,
            "notes": self.notes
        }


@dataclass
class CapabilityReport:
    supported_capabilities: List[CapabilityType]
    unsupported_capabilities: List[CapabilityType]
    capability_justifications: Dict[str, str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "supported_capabilities": [c.value for c in self.supported_capabilities],
            "unsupported_capabilities": [c.value for c in self.unsupported_capabilities],
            "capability_justifications": self.capability_justifications
        }


@dataclass
class ModelContract:
    contract_id: str
    target_role: SemanticRole
    mandatory_roles: List[SemanticRole]
    optional_roles: List[SemanticRole] = field(default_factory=list)
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "contract_id": self.contract_id,
            "target_role": self.target_role.value,
            "mandatory_roles": [r.value for r in self.mandatory_roles],
            "optional_roles": [r.value for r in self.optional_roles],
            "description": self.description
        }


@dataclass
class TransformationStep:
    step_type: str  # 'SYNTHESIZE_DATE', 'CONVERT_UNIT', 'MAP_COLUMN', 'DROP_METADATA', 'FILTER_DISEASE'
    source_columns: List[str]
    target_column: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AdaptationPlan:
    plan_id: str
    is_executable: bool
    steps: List[TransformationStep]
    rationale: str
    model_compatibility: CompatibilityStatus
    diagnostics: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "is_executable": self.is_executable,
            "steps": [s.to_dict() for s in self.steps],
            "rationale": self.rationale,
            "model_compatibility": self.model_compatibility.value,
            "diagnostics": self.diagnostics
        }


@dataclass
class V3UnderstandingResult:
    profile: DatasetProfile
    column_semantics: Dict[str, ColumnSemantics]
    temporal_structure: TemporalStructure
    spatial_structure: SpatialStructure
    unit_findings: List[UnitFinding]
    quality_report: QualityReport
    capabilities: CapabilityReport
    multi_disease_status: MultiDiseaseStatus
    adaptation_plan: AdaptationPlan
    canonical_df: Optional[pd.DataFrame] = None

    def to_summary_dict(self) -> Dict[str, Any]:
        return {
            "source_filename": self.profile.source_filename,
            "total_rows": self.profile.total_rows,
            "total_columns": self.profile.total_columns,
            "multi_disease_status": self.multi_disease_status.value,
            "temporal": self.temporal_structure.to_dict(),
            "spatial": self.spatial_structure.to_dict(),
            "units": [u.to_dict() for u in self.unit_findings],
            "quality": self.quality_report.to_dict(),
            "capabilities": self.capabilities.to_dict(),
            "adaptation_plan": self.adaptation_plan.to_dict(),
            "column_semantics": {k: v.to_dict() for k, v in self.column_semantics.items()}
        }
