"""V2 Adaptation contracts, enums, and structured reports."""

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class MappingStatus(str, Enum):
    AUTO_MAPPED = "AUTO_MAPPED"
    NEEDS_CONFIRMATION = "NEEDS_CONFIRMATION"
    UNRESOLVED = "UNRESOLVED"
    REJECTED = "REJECTED"


class CompatibilityStatus(str, Enum):
    COMPATIBLE = "COMPATIBLE"
    INCOMPLETE = "INCOMPLETE"
    AMBIGUOUS = "AMBIGUOUS"
    INVALID = "INVALID"
    UNSUPPORTED = "UNSUPPORTED"


@dataclass
class ColumnProfile:
    source_column: str
    dtype: str
    null_count: int
    null_percentage: float
    unique_count: int
    sample_values: List[Any]
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    is_numeric: bool = False
    is_date_like: bool = False
    is_coordinate_like: bool = False
    unit_hint: Optional[str] = None


@dataclass
class SchemaProfileReport:
    row_count: int
    column_count: int
    columns: Dict[str, ColumnProfile]
    duplicate_count: int
    date_candidate_columns: List[str]
    location_candidate_columns: List[str]
    target_candidate_columns: List[str]
    unsupported_columns: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ColumnMappingRecord:
    source_column: str
    canonical_field: Optional[str]
    status: MappingStatus
    reason: str
    confidence_score: float

    def to_dict(self) -> Dict[str, Any]:
        res = asdict(self)
        res["status"] = self.status.value
        return res


@dataclass
class SemanticMappingReport:
    mapped_columns: Dict[str, str]  # canonical_field -> source_column
    column_records: List[ColumnMappingRecord]
    unresolved_columns: List[str]
    dropped_columns: List[str]
    is_viable: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mapped_columns": self.mapped_columns,
            "column_records": [r.to_dict() for r in self.column_records],
            "unresolved_columns": self.unresolved_columns,
            "dropped_columns": self.dropped_columns,
            "is_viable": self.is_viable
        }


@dataclass
class NormalizationRecord:
    source_column: str
    canonical_field: str
    transform_type: str
    details: str


@dataclass
class NormalizationReport:
    conversions_applied: List[NormalizationRecord] = field(default_factory=list)
    conversion_failures: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CompatibilityReport:
    status: CompatibilityStatus
    required_features: List[str]
    available_features: List[str]
    missing_features: List[str]
    diagnostic_messages: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        res = asdict(self)
        res["status"] = self.status.value
        return res


@dataclass
class AdaptationLineage:
    source_filename: str
    raw_row_count: int
    raw_column_count: int
    clean_row_count: int
    clean_column_count: int
    mappings: Dict[str, str]
    transformations: List[str]
    dropped_columns: Dict[str, str]
    compatibility: CompatibilityReport
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        res = asdict(self)
        res["compatibility"] = self.compatibility.to_dict()
        return res
