"""Data gateway contracts and strongly-typed communication schemas."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    USER_UPLOAD = "user_upload"
    MOCK_FALLBACK = "mock_fallback"


class DatasetContext(BaseModel):
    source_type: SourceType
    source_label: str
    dataset_name: str
    row_count: int
    column_count: int
    date_range: Optional[Dict[str, Any]] = None
    location_count: int
    locations_list: List[str]
    missingness_summary: Dict[str, Any]
    data_quality_status: str
    quality_notes: List[str] = Field(default_factory=list)
    fallback_used: bool = False
    fallback_reason: Optional[str] = None
    adaptation_lineage: Optional[Dict[str, Any]] = None
    compatibility_status: Optional[str] = None


class OverviewKPIs(BaseModel):
    total_cases: int
    average_cases: float
    max_cases_single_day: int
    peak_date: Optional[str] = None
    peak_location: Optional[str] = None
    average_temperature: float
    average_rainfall: float
    average_humidity: float
    locations_count: int
    time_span_days: int


class TimeSeriesPoint(BaseModel):
    date: str
    cases: float
    temperature: Optional[float] = None
    rainfall: Optional[float] = None
    humidity: Optional[float] = None
    location: Optional[str] = None


class LocationSummary(BaseModel):
    location: str
    total_cases: int
    average_cases: float
    peak_cases: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class EnvironmentalCorrelation(BaseModel):
    variable: str
    correlation_with_cases: float


class AnalysisResponse(BaseModel):
    context: DatasetContext
    kpis: OverviewKPIs
    time_series: List[TimeSeriesPoint]
    location_summaries: List[LocationSummary]
    environmental_correlations: List[EnvironmentalCorrelation]


class PredictionRequest(BaseModel):
    location: str
    temperature: float = Field(..., ge=-50.0, le=60.0, description="Temperature in Celsius")
    rainfall: float = Field(..., ge=0.0, le=2000.0, description="Rainfall in mm")
    humidity: float = Field(..., ge=0.0, le=100.0, description="Relative humidity percentage")
    previous_cases: Optional[float] = Field(default=0.0, ge=0.0, description="Previous historical cases")
    date: Optional[str] = Field(default=None, description="Prediction target date ISO YYYY-MM-DD")


class PredictionResponse(BaseModel):
    predicted_cases: float
    risk_category: str
    model_name: str
    model_id: str
    trained_at: str
    source_type: SourceType
    fallback_used: bool
    evaluation_metrics: Dict[str, float]
    risk_thresholds: Dict[str, float]
    disclaimer: str


class ModelInfoResponse(BaseModel):
    model_id: str
    task: str
    best_algorithm: str
    trained_at: str
    source_type: SourceType
    test_metrics: Dict[str, float]
    candidate_comparisons: List[Dict[str, Any]]
    feature_importances: Dict[str, float]
    risk_thresholds: Dict[str, float]
