"""Canonical data schema and column mapping definitions."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import pandas as pd


# Canonical column names
COL_DATE = "date"
COL_LOCATION = "location"
COL_LATITUDE = "latitude"
COL_LONGITUDE = "longitude"
COL_TEMPERATURE = "temperature"
COL_RAINFALL = "rainfall"
COL_HUMIDITY = "humidity"
COL_PREVIOUS_CASES = "previous_cases"
COL_DISEASE_CASES = "disease_cases"

COLUMN_ALIASES: Dict[str, List[str]] = {
    COL_DATE: ["date", "timestamp", "record_date", "observation_date", "day", "time", "recorded_date"],
    COL_LOCATION: ["location", "city", "district", "region", "area", "zone", "state", "outbreak_city", "city_name", "district_name"],
    COL_LATITUDE: ["latitude", "lat", "y_coord"],
    COL_LONGITUDE: ["longitude", "lon", "lng", "x_coord"],
    COL_TEMPERATURE: ["temperature", "temp", "avg_temperature", "temp_c", "temperature_c", "daily_temp", "temp_f", "daily_temp_c"],
    COL_RAINFALL: ["rainfall", "rain", "precipitation", "rainfall_mm", "precip_mm", "precipitation_mm"],
    COL_HUMIDITY: ["humidity", "relative_humidity", "humidity_percent", "rh", "humidity_pct"],
    COL_PREVIOUS_CASES: ["previous_cases", "prev_cases", "lag_cases", "prior_cases", "cases_lag_1", "prior_count"],
    COL_DISEASE_CASES: ["disease_cases", "cases", "total_cases", "outbreak_cases", "confirmed_cases", "target", "infection_count", "infections", "patient_count", "cases_count"]
}

# Required columns for the minimal core predictive/analytical pipeline
REQUIRED_COLUMNS: List[str] = [
    COL_DATE,
    COL_LOCATION,
    COL_DISEASE_CASES
]

# Environmental feature columns
ENVIRONMENTAL_COLUMNS: List[str] = [
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY
]


@dataclass
class SchemaDetectionResult:
    is_valid: bool
    mapped_columns: Dict[str, str] = field(default_factory=dict)
    missing_required: List[str] = field(default_factory=list)
    unrecognized_columns: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


def detect_and_map_columns(df: pd.DataFrame) -> SchemaDetectionResult:
    """
    Inspects DataFrame columns and maps them to canonical names based on recognized aliases.
    Matches are case-insensitive and stripped of whitespace and underscores/hyphens.
    """
    mapped: Dict[str, str] = {}
    reverse_map: Dict[str, str] = {}
    normalized_cols = {col: col.strip().lower().replace(" ", "_").replace("-", "_") for col in df.columns}

    # Match each canonical column to the best available source column
    for canonical, aliases in COLUMN_ALIASES.items():
        for orig_col, norm_col in normalized_cols.items():
            if orig_col in reverse_map:
                continue
            if norm_col in [a.lower() for a in aliases]:
                mapped[canonical] = orig_col
                reverse_map[orig_col] = canonical
                break

    missing_req = [col for col in REQUIRED_COLUMNS if col not in mapped]
    unrecognized = [col for col in df.columns if col not in reverse_map]
    errors = []

    if missing_req:
        errors.append(f"Missing required columns for analysis/modeling: {', '.join(missing_req)}")

    return SchemaDetectionResult(
        is_valid=len(missing_req) == 0,
        mapped_columns=mapped,
        missing_required=missing_req,
        unrecognized_columns=unrecognized,
        errors=errors
    )


def standardize_dataframe(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    """
    Renames mapped source columns to canonical column names, preserving any unrecognized columns.
    """
    rename_dict = {orig: canonical for canonical, orig in mapping.items()}
    return df.rename(columns=rename_dict).copy()
