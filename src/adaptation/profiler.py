"""Schema profiling engine inspecting raw dataset characteristics."""

import re
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from src.adaptation.contracts import ColumnProfile, SchemaProfileReport


UNIT_HINT_PATTERNS = {
    "fahrenheit": [r"\(°?f\)", r"_f\b", r"fahrenheit", r"temp_f", r"deg\s*f"],
    "celsius": [r"\(°?c\)", r"_c\b", r"celsius", r"temp_c", r"deg\s*c"],
    "inches": [r"\(in\)", r"\(inches\)", r"_in\b", r"inches"],
    "millimeters": [r"\(mm\)", r"_mm\b", r"mm\b", r"rainfall_mm", r"precip_mm"],
    "percentage": [r"\(%\)", r"pct", r"percent", r"_percentage"]
}

DATE_PATTERNS = [
    r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}",
    r"^\d{1,2}[-/]\d{1,2}[-/]\d{4}",
    r"^[A-Za-z]{3,9}\s+\d{1,2},\s+\d{4}"
]


def extract_unit_hint(column_name: str) -> Optional[str]:
    """Detects explicit unit hints in column headers (e.g., 'Temp (deg F)', 'Rainfall (mm)')."""
    norm = column_name.lower().strip()
    for unit, patterns in UNIT_HINT_PATTERNS.items():
        for pat in patterns:
            if re.search(pat, norm):
                return unit
    return None


def is_date_like_series(series: pd.Series) -> bool:
    """Heuristic check to determine if a non-null series behaves like date/time."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return True
    
    # Check sample of non-null string values
    sample = series.dropna().astype(str).head(10)
    if sample.empty:
        return False

    matches = 0
    for val in sample:
        v_str = val.strip()
        if any(re.match(pat, v_str) for pat in DATE_PATTERNS):
            matches += 1

    if matches >= len(sample) * 0.7:
        return True

    # Try quick parsing sample
    try:
        parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
        if parsed.notna().sum() >= len(sample) * 0.7:
            return True
    except Exception:
        pass

    return False


def profile_schema(df: pd.DataFrame) -> SchemaProfileReport:
    """
    Produces a detailed, non-mutating schema profile of the raw uploaded dataset.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    dup_count = int(df.duplicated().sum())

    column_profiles: Dict[str, ColumnProfile] = {}
    date_candidates: List[str] = []
    location_candidates: List[str] = []
    target_candidates: List[str] = []

    for col in df.columns:
        series = df[col]
        null_count = int(series.isna().sum())
        null_pct = round((null_count / total_rows * 100), 2) if total_rows > 0 else 0.0
        unique_cnt = int(series.nunique(dropna=True))
        samples = series.dropna().head(5).tolist()

        is_num = pd.api.types.is_numeric_dtype(series)
        min_v, max_v, mean_v = None, None, None

        if is_num:
            num_clean = series.dropna()
            if not num_clean.empty:
                min_v = float(num_clean.min())
                max_v = float(num_clean.max())
                mean_v = round(float(num_clean.mean()), 2)
        else:
            # Check if strings are actually numeric representations like '32.4' or '75%'
            try:
                coerced = pd.to_numeric(
                    series.dropna().astype(str).str.replace("%", "").str.replace(",", "").str.strip(),
                    errors="coerce"
                )
                if coerced.notna().sum() >= len(series.dropna()) * 0.8 and not series.dropna().empty:
                    is_num = True
                    min_v = float(coerced.min())
                    max_v = float(coerced.max())
                    mean_v = round(float(coerced.mean()), 2)
            except Exception:
                pass

        date_like = is_date_like_series(series)
        unit_hint = extract_unit_hint(str(col))

        norm_col = str(col).lower().replace(" ", "_").replace("-", "_")

        # Coordinate likeness
        coord_like = False
        if is_num and min_v is not None and max_v is not None:
            if "lat" in norm_col and -90.0 <= min_v and max_v <= 90.0:
                coord_like = True
            elif ("lon" in norm_col or "lng" in norm_col) and -180.0 <= min_v and max_v <= 180.0:
                coord_like = True

        column_profiles[str(col)] = ColumnProfile(
            source_column=str(col),
            dtype=str(series.dtype),
            null_count=null_count,
            null_percentage=null_pct,
            unique_count=unique_cnt,
            sample_values=samples,
            min_value=min_v,
            max_value=max_v,
            mean_value=mean_v,
            is_numeric=is_num,
            is_date_like=date_like,
            is_coordinate_like=coord_like,
            unit_hint=unit_hint
        )

        # Categorize candidates
        if date_like or any(k in norm_col for k in ["date", "time", "day", "month", "year"]):
            date_candidates.append(str(col))
        
        if not is_num and any(k in norm_col for k in ["loc", "city", "district", "region", "state", "place", "area", "zone"]):
            location_candidates.append(str(col))

        if is_num and any(k in norm_col for k in ["case", "disease", "outbreak", "count", "patient", "target", "infected"]):
            target_candidates.append(str(col))

    return SchemaProfileReport(
        row_count=total_rows,
        column_count=total_cols,
        columns=column_profiles,
        duplicate_count=dup_count,
        date_candidate_columns=date_candidates,
        location_candidate_columns=location_candidates,
        target_candidate_columns=target_candidates
    )
