"""V3 Semantic Understanding Engine — multi-factor evidence-based column and domain inference."""

import re
from typing import Dict, List, Optional, Tuple
import pandas as pd
from src.v3.contracts import (
    ConfidenceLevel,
    ColumnProfile,
    ColumnSemantics,
    DatasetProfile,
    SemanticRole
)


# Normalized token dictionaries for role matching
ROLE_TOKENS: Dict[SemanticRole, List[str]] = {
    SemanticRole.TARGET_CASES: [
        "cases", "disease_cases", "confirmed_cases", "infections", 
        "outbreak_cases", "patient_count", "cases_count", "new_cases", "total_cases"
    ],
    SemanticRole.SECONDARY_CLINICAL: [
        "deaths", "fatalities", "mortality", "hospitalized", "recovered", "admissions", "severe_cases"
    ],
    SemanticRole.DISEASE_NAME: [
        "disease", "condition", "pathogen", "diagnosis", "disease_name", "infection_type", "illness"
    ],
    SemanticRole.TEMPERATURE: [
        "temp", "temperature", "temp_c", "temperature_c", "air_temp", "surface_temp", "mean_temp", "t2m"
    ],
    SemanticRole.RAINFALL: [
        "rainfall", "rain", "preci", "precipitation", "precip", "rainfall_mm", "precipitation_mm", "tp"
    ],
    SemanticRole.HUMIDITY: [
        "humidity", "relative_humidity", "rh", "humidity_percent", "rh_pct", "hum"
    ],
    SemanticRole.PREVIOUS_CASES: [
        "previous_cases", "prev_cases", "lag_cases", "prior_cases", "cases_lag", "lag_1"
    ],
    SemanticRole.LATITUDE: [
        "latitude", "lat", "y_coord", "lat_deg"
    ],
    SemanticRole.LONGITUDE: [
        "longitude", "lon", "lng", "x_coord", "lon_deg"
    ],
    SemanticRole.STATE: [
        "state", "state_ut", "province", "admin1", "region_name"
    ],
    SemanticRole.DISTRICT: [
        "district", "district_name", "county", "admin2"
    ],
    SemanticRole.CITY: [
        "city", "town", "urban_center", "city_name"
    ],
    SemanticRole.LOCATION: [
        "location", "area", "zone", "place", "site", "station"
    ],
    SemanticRole.DATE: [
        "date", "timestamp", "observation_date", "record_date", "time", "datetime"
    ],
    SemanticRole.YEAR: [
        "year", "yr", "observation_year"
    ],
    SemanticRole.MONTH: [
        "month", "mon", "observation_month", "mo"
    ],
    SemanticRole.DAY: [
        "day", "observation_day", "dom"
    ],
    SemanticRole.WEEK: [
        "week", "epi_week", "epidemiological_week", "wk"
    ],
    SemanticRole.ENVIRONMENTAL_OTHER: [
        "lai", "leaf_area_index", "ndvi", "evi", "vegetation_index", "wind_speed", "solar_radiation"
    ],
    SemanticRole.IDENTIFIER: [
        "id", "identifier", "row_id", "index", "code", "p_id"
    ]
}


def _clean_token(name: str) -> str:
    """Normalizes column name to lowercase alphanumeric token with underscores."""
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9_]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s


def infer_column_semantics(col_name: str, profile: ColumnProfile) -> ColumnSemantics:
    """
    Infers the semantic role of a column using multi-factor evidence:
    - Token / alias matches
    - Value ranges (min, max, mean)
    - Cardinality and uniqueness
    - Data type
    """
    token = _clean_token(col_name)
    evidence: List[str] = []
    
    # 0. Check for index/unnamed artifact
    if token.startswith("unnamed") or token in ["index", "level_0"]:
        return ColumnSemantics(
            source_name=col_name,
            semantic_role=SemanticRole.METADATA,
            confidence=ConfidenceLevel.HIGH,
            evidence=[f"Header '{col_name}' matches standard serial index/unnamed file artifact"],
            transformation_needed="DROP_METADATA"
        )

    # 1. Exact or stem token matching
    candidate_matches: List[Tuple[SemanticRole, float, str]] = []

    for role, aliases in ROLE_TOKENS.items():
        for alias in aliases:
            if token == alias:
                candidate_matches.append((role, 1.0, f"Exact header match with known alias '{alias}'"))
            elif token.startswith(f"{alias}_") or token.endswith(f"_{alias}"):
                candidate_matches.append((role, 0.8, f"Compound header token contains '{alias}'"))

    # 2. Refine based on value range and distribution evidence
    best_role = SemanticRole.UNKNOWN
    best_conf = ConfidenceLevel.LOW
    best_score = 0.0

    if candidate_matches:
        # Sort by match score
        candidate_matches.sort(key=lambda x: x[1], reverse=True)
        top_role, top_score, top_ev = candidate_matches[0]
        evidence.append(top_ev)
        best_role = top_role

        # Validate with numeric / physical boundaries
        if top_role in [SemanticRole.LATITUDE, SemanticRole.LONGITUDE]:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if top_role == SemanticRole.LATITUDE and -90.0 <= profile.min_value <= 90.0 and -90.0 <= profile.max_value <= 90.0:
                    evidence.append(f"Numeric range [{profile.min_value}, {profile.max_value}] is valid for Latitude (-90 to +90)")
                    best_conf = ConfidenceLevel.HIGH
                elif top_role == SemanticRole.LONGITUDE and -180.0 <= profile.min_value <= 180.0 and -180.0 <= profile.max_value <= 180.0:
                    evidence.append(f"Numeric range [{profile.min_value}, {profile.max_value}] is valid for Longitude (-180 to +180)")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    evidence.append(f"Range [{profile.min_value}, {profile.max_value}] outside expected coordinate bounds")
                    best_conf = ConfidenceLevel.MEDIUM
            else:
                best_conf = ConfidenceLevel.MEDIUM

        elif top_role == SemanticRole.YEAR:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if 1900 <= profile.min_value <= 2100 and 1900 <= profile.max_value <= 2100:
                    evidence.append(f"Numeric values [{profile.min_value}, {profile.max_value}] strictly within calendar years (1900-2100)")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    best_conf = ConfidenceLevel.LOW
            else:
                best_conf = ConfidenceLevel.MEDIUM

        elif top_role == SemanticRole.MONTH:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if 1 <= profile.min_value and profile.max_value <= 12:
                    evidence.append(f"Numeric values [{profile.min_value}, {profile.max_value}] strictly within calendar months (1-12)")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    best_conf = ConfidenceLevel.LOW
            else:
                # Could be month names (Jan, Feb, etc.)
                best_conf = ConfidenceLevel.HIGH if profile.inferred_type == "string" else ConfidenceLevel.MEDIUM

        elif top_role == SemanticRole.DAY:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if 1 <= profile.min_value and profile.max_value <= 31:
                    evidence.append(f"Numeric values [{profile.min_value}, {profile.max_value}] strictly within calendar days (1-31)")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    best_conf = ConfidenceLevel.LOW

        elif top_role == SemanticRole.TARGET_CASES:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if profile.min_value >= 0:
                    evidence.append(f"Non-negative numeric distribution (min: {profile.min_value}, max: {profile.max_value}) typical of case counts")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    evidence.append(f"Negative values found (min: {profile.min_value}); suspicious for epidemiological incidence")
                    best_conf = ConfidenceLevel.MEDIUM
            else:
                best_conf = ConfidenceLevel.LOW

        elif top_role == SemanticRole.TEMPERATURE:
            if profile.inferred_type == "numeric" and profile.min_value is not None:
                if 250.0 <= profile.min_value <= 350.0 and 260.0 <= profile.max_value <= 350.0:
                    evidence.append(f"Temperature values [{profile.min_value}, {profile.max_value}] clearly indicate Kelvin scale")
                    best_conf = ConfidenceLevel.HIGH
                elif -40.0 <= profile.min_value <= 60.0 and -40.0 <= profile.max_value <= 60.0:
                    evidence.append(f"Temperature values [{profile.min_value}, {profile.max_value}] consistent with Celsius scale")
                    best_conf = ConfidenceLevel.HIGH
                else:
                    best_conf = ConfidenceLevel.MEDIUM

        elif top_role in [SemanticRole.DISTRICT, SemanticRole.STATE, SemanticRole.CITY, SemanticRole.LOCATION]:
            if profile.inferred_type == "string" or profile.unique_count < profile.total_count:
                evidence.append(f"Categorical attribute with {profile.unique_count} distinct regions/entities")
                best_conf = ConfidenceLevel.HIGH
            else:
                best_conf = ConfidenceLevel.MEDIUM
        else:
            best_conf = ConfidenceLevel.HIGH if top_score == 1.0 else ConfidenceLevel.MEDIUM

    else:
        # No keyword match. Check if this could be an unrecognized string or numeric
        if profile.inferred_type == "numeric":
            evidence.append(f"Unmatched numeric column with range [{profile.min_value}, {profile.max_value}]")
            best_role = SemanticRole.UNKNOWN
            best_conf = ConfidenceLevel.AMBIGUOUS
        else:
            evidence.append(f"Unmatched categorical column with {profile.unique_count} distinct string values")
            best_role = SemanticRole.UNKNOWN
            best_conf = ConfidenceLevel.AMBIGUOUS

    # Canonical target mapping if appropriate
    canonical_target = None
    if best_role == SemanticRole.TARGET_CASES:
        canonical_target = "disease_cases"
    elif best_role in [SemanticRole.LOCATION, SemanticRole.DISTRICT, SemanticRole.CITY]:
        canonical_target = "location"
    elif best_role == SemanticRole.TEMPERATURE:
        canonical_target = "temperature"
    elif best_role == SemanticRole.RAINFALL:
        canonical_target = "rainfall"
    elif best_role == SemanticRole.HUMIDITY:
        canonical_target = "humidity"
    elif best_role == SemanticRole.PREVIOUS_CASES:
        canonical_target = "previous_cases"
    elif best_role == SemanticRole.DATE:
        canonical_target = "date"
    elif best_role == SemanticRole.LATITUDE:
        canonical_target = "latitude"
    elif best_role == SemanticRole.LONGITUDE:
        canonical_target = "longitude"

    return ColumnSemantics(
        source_name=col_name,
        semantic_role=best_role,
        confidence=best_conf,
        evidence=evidence,
        canonical_target=canonical_target
    )


def understand_all_columns(profile: DatasetProfile) -> Dict[str, ColumnSemantics]:
    """Inspects all columns in the dataset profile and infers their semantic definitions."""
    return {
        col_name: infer_column_semantics(col_name, col_profile)
        for col_name, col_profile in profile.columns.items()
    }
