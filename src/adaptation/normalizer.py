"""Type and unit normalization engine for safe, deterministic representations."""

import re
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from src.adaptation.contracts import (
    NormalizationRecord,
    NormalizationReport,
    ColumnProfile
)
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


def fahrenheit_to_celsius(f_val: float) -> float:
    return round((f_val - 32.0) * 5.0 / 9.0, 2)


def inches_to_mm(in_val: float) -> float:
    return round(in_val * 25.4, 2)


class TypeAndUnitNormalizer:
    """
    Safely converts compatible types and units into canonical representations.
    Logs every applied conversion in NormalizationReport.
    """
    def normalize(
        self,
        df: pd.DataFrame,
        mapping: Dict[str, str], # canonical -> source_col
        column_profiles: Dict[str, ColumnProfile]
    ) -> Tuple[pd.DataFrame, NormalizationReport]:
        normalized_df = df.copy()
        report = NormalizationReport()

        for canonical_field, source_col in mapping.items():
            if source_col not in normalized_df.columns:
                continue

            prof = column_profiles.get(source_col)
            series = normalized_df[source_col]

            # 1. Type Normalization for Numeric Fields
            if canonical_field in [COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY, COL_DISEASE_CASES, COL_PREVIOUS_CASES, COL_LATITUDE, COL_LONGITUDE]:
                if not pd.api.types.is_numeric_dtype(series):
                    try:
                        clean_str = series.astype(str).str.replace("%", "").str.replace(",", "").str.strip()
                        coerced = pd.to_numeric(clean_str, errors="coerce")
                        normalized_df[source_col] = coerced
                        report.conversions_applied.append(NormalizationRecord(
                            source_column=source_col,
                            canonical_field=canonical_field,
                            transform_type="string_to_numeric",
                            details=f"Converted string values in '{source_col}' to float."
                        ))
                    except Exception as e:
                        report.conversion_failures.append(f"Failed to coerce '{source_col}' to numeric: {str(e)}")

            # 2. Type Normalization for Date Fields
            if canonical_field == COL_DATE:
                try:
                    parsed_dates = pd.to_datetime(series, errors="coerce")
                    normalized_df[source_col] = parsed_dates
                    report.conversions_applied.append(NormalizationRecord(
                        source_column=source_col,
                        canonical_field=canonical_field,
                        transform_type="string_to_datetime",
                        details=f"Parsed string dates in '{source_col}' to datetime."
                    ))
                except Exception as e:
                    report.conversion_failures.append(f"Failed to parse dates in '{source_col}': {str(e)}")

            # 3. Unit Normalization for Temperature
            if canonical_field == COL_TEMPERATURE:
                unit_hint = prof.unit_hint if prof else None
                # Check for explicit Fahrenheit hint or column name
                if unit_hint == "fahrenheit" or re.search(r"\(°?f\)|_f\b|fahrenheit", source_col.lower()):
                    try:
                        normalized_df[source_col] = normalized_df[source_col].apply(
                            lambda x: fahrenheit_to_celsius(float(x)) if pd.notna(x) else x
                        )
                        report.conversions_applied.append(NormalizationRecord(
                            source_column=source_col,
                            canonical_field=canonical_field,
                            transform_type="fahrenheit_to_celsius",
                            details=f"Converted temperature from Fahrenheit to Celsius in '{source_col}'."
                        ))
                    except Exception as e:
                        report.conversion_failures.append(f"Failed to convert Fahrenheit to Celsius: {str(e)}")
                elif unit_hint is None and prof and prof.min_value is not None:
                    # Detect potential unlabelled Fahrenheit (e.g. min > 65 and max > 105)
                    if prof.min_value >= 65.0 and prof.max_value >= 90.0:
                        report.warnings.append(
                            f"Column '{source_col}' values appear to be in Fahrenheit ({prof.min_value}° to {prof.max_value}°), "
                            "but unit is not explicitly confirmed. Retaining as-is to avoid silent guessing."
                        )

            # 4. Unit Normalization for Rainfall
            if canonical_field == COL_RAINFALL:
                unit_hint = prof.unit_hint if prof else None
                if unit_hint == "inches" or re.search(r"\(in\)|_in\b|inches", source_col.lower()):
                    try:
                        normalized_df[source_col] = normalized_df[source_col].apply(
                            lambda x: inches_to_mm(float(x)) if pd.notna(x) else x
                        )
                        report.conversions_applied.append(NormalizationRecord(
                            source_column=source_col,
                            canonical_field=canonical_field,
                            transform_type="inches_to_mm",
                            details=f"Converted rainfall from inches to mm in '{source_col}'."
                        ))
                    except Exception as e:
                        report.conversion_failures.append(f"Failed to convert inches to mm: {str(e)}")

        return normalized_df, report
