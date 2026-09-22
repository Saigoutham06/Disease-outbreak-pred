"""Data validation against logical, geographical, and epidemiological bounds."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import pandas as pd
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    COL_PREVIOUS_CASES,
    COL_DISEASE_CASES
)


@dataclass
class ValidationReport:
    is_valid: bool
    total_records: int
    invalid_record_count: int
    out_of_bounds_counts: Dict[str, int] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


def validate_records(df: pd.DataFrame) -> ValidationReport:
    """
    Validates logical ranges for environmental and case metrics.
    Ensures non-negative disease cases, plausible temperatures, rainfall, and humidities.
    """
    total_records = len(df)
    oob_counts: Dict[str, int] = {}
    warnings: List[str] = []
    errors: List[str] = []
    invalid_mask = pd.Series(False, index=df.index)

    # 1. Disease Cases check (must be non-negative)
    if COL_DISEASE_CASES in df.columns:
        neg_cases = df[COL_DISEASE_CASES] < 0
        neg_count = int(neg_cases.sum())
        if neg_count > 0:
            oob_counts[COL_DISEASE_CASES] = neg_count
            errors.append(f"Found {neg_count} record(s) with negative disease cases.")
            invalid_mask |= neg_cases

    # 2. Temperature check (-50C to +60C)
    if COL_TEMPERATURE in df.columns:
        temp = pd.to_numeric(df[COL_TEMPERATURE], errors="coerce")
        bad_temp = (temp < -50.0) | (temp > 60.0)
        bad_temp_cnt = int(bad_temp.sum())
        if bad_temp_cnt > 0:
            oob_counts[COL_TEMPERATURE] = bad_temp_cnt
            warnings.append(f"Found {bad_temp_cnt} temperature observation(s) outside realistic range (-50°C to 60°C).")
            invalid_mask |= bad_temp

    # 3. Rainfall check (>= 0 mm, < 2000 mm single-day extreme)
    if COL_RAINFALL in df.columns:
        rain = pd.to_numeric(df[COL_RAINFALL], errors="coerce")
        bad_rain = (rain < 0.0) | (rain > 2000.0)
        bad_rain_cnt = int(bad_rain.sum())
        if bad_rain_cnt > 0:
            oob_counts[COL_RAINFALL] = bad_rain_cnt
            warnings.append(f"Found {bad_rain_cnt} rainfall observation(s) outside realistic range (0 to 2000 mm).")
            invalid_mask |= bad_rain

    # 4. Humidity check (0% to 100%)
    if COL_HUMIDITY in df.columns:
        hum = pd.to_numeric(df[COL_HUMIDITY], errors="coerce")
        bad_hum = (hum < 0.0) | (hum > 100.0)
        bad_hum_cnt = int(bad_hum.sum())
        if bad_hum_cnt > 0:
            oob_counts[COL_HUMIDITY] = bad_hum_cnt
            warnings.append(f"Found {bad_hum_cnt} humidity observation(s) outside 0%-100% bounds.")
            invalid_mask |= bad_hum

    # 5. Geographic Coordinates check
    if COL_LATITUDE in df.columns and COL_LONGITUDE in df.columns:
        lat = pd.to_numeric(df[COL_LATITUDE], errors="coerce")
        lon = pd.to_numeric(df[COL_LONGITUDE], errors="coerce")
        bad_geo = (lat < -90.0) | (lat > 90.0) | (lon < -180.0) | (lon > 180.0)
        bad_geo_cnt = int(bad_geo.sum())
        if bad_geo_cnt > 0:
            oob_counts["coordinates"] = bad_geo_cnt
            warnings.append(f"Found {bad_geo_cnt} coordinate record(s) outside valid geographic latitude/longitude.")

    invalid_record_count = int(invalid_mask.sum())
    is_valid = len(errors) == 0

    return ValidationReport(
        is_valid=is_valid,
        total_records=total_records,
        invalid_record_count=invalid_record_count,
        out_of_bounds_counts=oob_counts,
        warnings=warnings,
        errors=errors
    )
