"""Dataset profiler for data quality, completeness, and schema characteristics."""

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional
import pandas as pd
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_DISEASE_CASES,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    detect_and_map_columns,
    standardize_dataframe
)


@dataclass
class ColumnSummary:
    name: str
    dtype: str
    missing_count: int
    missing_pct: float
    unique_count: int
    stats: Optional[Dict[str, float]] = None


@dataclass
class DatasetProfile:
    total_rows: int
    total_columns: int
    columns: List[str]
    column_summaries: Dict[str, Dict[str, Any]]
    date_range: Optional[Dict[str, str]] = None
    locations_count: int = 0
    locations_list: List[str] = field(default_factory=list)
    duplicate_rows: int = 0
    is_valid_schema: bool = False
    missing_required_columns: List[str] = field(default_factory=list)
    schema_mapping: Dict[str, str] = field(default_factory=dict)
    data_quality_status: str = "PASS"  # "PASS", "WARNING", "FAIL"
    quality_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def profile_dataset(df: pd.DataFrame) -> DatasetProfile:
    """
    Computes a comprehensive profile of a DataFrame, detecting schema mapping,
    temporal bounds, geographic distribution, missing values, and data health.
    """
    schema_result = detect_and_map_columns(df)
    std_df = standardize_dataframe(df, schema_result.mapped_columns)

    total_rows = len(std_df)
    total_cols = len(std_df.columns)
    dup_count = int(std_df.duplicated().sum())

    col_summaries: Dict[str, Dict[str, Any]] = {}
    quality_notes: List[str] = []

    for col in std_df.columns:
        series = std_df[col]
        missing_count = int(series.isna().sum())
        missing_pct = round((missing_count / total_rows * 100), 2) if total_rows > 0 else 0.0
        unique_cnt = int(series.nunique(dropna=True))

        stats: Optional[Dict[str, float]] = None
        if pd.api.types.is_numeric_dtype(series):
            clean_series = series.dropna()
            if not clean_series.empty:
                stats = {
                    "min": float(clean_series.min()),
                    "max": float(clean_series.max()),
                    "mean": round(float(clean_series.mean()), 2),
                    "std": round(float(clean_series.std()), 2) if len(clean_series) > 1 else 0.0
                }

        col_summaries[col] = {
            "dtype": str(series.dtype),
            "missing_count": missing_count,
            "missing_pct": missing_pct,
            "unique_count": unique_cnt,
            "stats": stats
        }

        if missing_pct > 30.0:
            quality_notes.append(f"Column '{col}' has high missingness ({missing_pct}%).")

    # Date profiling
    date_range = None
    if COL_DATE in std_df.columns:
        try:
            parsed_dates = pd.to_datetime(std_df[COL_DATE], errors="coerce")
            valid_dates = parsed_dates.dropna()
            if not valid_dates.empty:
                date_range = {
                    "start": valid_dates.min().strftime("%Y-%m-%d"),
                    "end": valid_dates.max().strftime("%Y-%m-%d"),
                    "valid_count": int(len(valid_dates)),
                    "unparseable_count": int(len(parsed_dates) - len(valid_dates))
                }
                if date_range["unparseable_count"] > 0:
                    quality_notes.append(f"{date_range['unparseable_count']} date records could not be parsed.")
        except Exception:
            quality_notes.append("Failed to evaluate date column range.")

    # Location profiling
    locations_count = 0
    locations_list = []
    if COL_LOCATION in std_df.columns:
        clean_locs = std_df[COL_LOCATION].dropna().astype(str).unique().tolist()
        locations_count = len(clean_locs)
        locations_list = sorted(clean_locs)[:50]  # cap preview list

    if dup_count > 0:
        quality_notes.append(f"Found {dup_count} duplicate row(s).")

    # Determine overall quality status
    if not schema_result.is_valid:
        data_quality_status = "FAIL"
        quality_notes.extend(schema_result.errors)
    elif quality_notes:
        data_quality_status = "WARNING"
    else:
        data_quality_status = "PASS"

    return DatasetProfile(
        total_rows=total_rows,
        total_columns=total_cols,
        columns=list(std_df.columns),
        column_summaries=col_summaries,
        date_range=date_range,
        locations_count=locations_count,
        locations_list=locations_list,
        duplicate_rows=dup_count,
        is_valid_schema=schema_result.is_valid,
        missing_required_columns=schema_result.missing_required,
        schema_mapping=schema_result.mapped_columns,
        data_quality_status=data_quality_status,
        quality_notes=quality_notes
    )
