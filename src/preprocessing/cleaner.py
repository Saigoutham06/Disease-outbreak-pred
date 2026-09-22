"""Deterministic data cleaning and preprocessing pipeline."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_DISEASE_CASES,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    COL_PREVIOUS_CASES,
    COL_LATITUDE,
    COL_LONGITUDE,
    ENVIRONMENTAL_COLUMNS
)


@dataclass
class CleaningMetadata:
    initial_rows: int
    cleaned_rows: int
    dropped_target_na_rows: int
    imputed_values: Dict[str, float] = field(default_factory=dict)
    deduplicated_rows: int = 0
    transformations_applied: List[str] = field(default_factory=list)


def clean_and_preprocess_data(
    df: pd.DataFrame,
    precomputed_imputers: Optional[Dict[str, float]] = None
) -> Tuple[pd.DataFrame, CleaningMetadata]:
    """
    Cleans DataFrame deterministically:
    1. Standardizes types and parses dates.
    2. Drops rows with missing or invalid target (COL_DISEASE_CASES) if present in training mode.
    3. Handles deduplication.
    4. Imputes missing environmental variables using median values (or precomputed values for inference).
    5. Fills or computes previous_cases lag if absent.
    """
    initial_rows = len(df)
    clean_df = df.copy()
    imputed_stats = dict(precomputed_imputers) if precomputed_imputers else {}
    transforms = []

    # 1. Parse date column
    if COL_DATE in clean_df.columns:
        clean_df[COL_DATE] = pd.to_datetime(clean_df[COL_DATE], errors="coerce")
        # Drop rows where date is entirely unparseable
        valid_date_mask = clean_df[COL_DATE].notna()
        if not valid_date_mask.all():
            dropped_dates = int((~valid_date_mask).sum())
            clean_df = clean_df[valid_date_mask].copy()
            transforms.append(f"Dropped {dropped_dates} rows with unparseable dates.")

    # 2. Location string normalization
    if COL_LOCATION in clean_df.columns:
        clean_df[COL_LOCATION] = clean_df[COL_LOCATION].astype(str).str.strip().str.title()

    # 3. Target variable cleaning
    dropped_target_na = 0
    if COL_DISEASE_CASES in clean_df.columns:
        clean_df[COL_DISEASE_CASES] = pd.to_numeric(clean_df[COL_DISEASE_CASES], errors="coerce")
        # We only drop target NA if we're training (i.e. precomputed_imputers is None)
        if precomputed_imputers is None:
            valid_target = clean_df[COL_DISEASE_CASES].notna() & (clean_df[COL_DISEASE_CASES] >= 0)
            dropped_target_na = int((~valid_target).sum())
            if dropped_target_na > 0:
                clean_df = clean_df[valid_target].copy()
                transforms.append(f"Dropped {dropped_target_na} rows with missing or negative target disease cases.")

    # 4. Deduplication by location and date
    dedup_count = 0
    if COL_LOCATION in clean_df.columns and COL_DATE in clean_df.columns:
        before_dedup = len(clean_df)
        # Average numerical metrics for duplicate location-date pairs
        agg_rules = {}
        for col in clean_df.columns:
            if col in [COL_LOCATION, COL_DATE]:
                continue
            if pd.api.types.is_numeric_dtype(clean_df[col]):
                agg_rules[col] = "mean"
            else:
                agg_rules[col] = "first"

        if agg_rules:
            clean_df = clean_df.groupby([COL_LOCATION, COL_DATE], as_index=False).agg(agg_rules)
            dedup_count = before_dedup - len(clean_df)
            if dedup_count > 0:
                transforms.append(f"Aggregated {dedup_count} duplicate location-date observations.")

    # 5. Sort chronologically by location and date
    if COL_LOCATION in clean_df.columns and COL_DATE in clean_df.columns:
        clean_df = clean_df.sort_values(by=[COL_LOCATION, COL_DATE]).reset_index(drop=True)
        transforms.append("Sorted records chronologically by location and date.")

    # 6. Environmental metrics casting & deterministic imputation
    for col in ENVIRONMENTAL_COLUMNS:
        if col in clean_df.columns:
            clean_df[col] = pd.to_numeric(clean_df[col], errors="coerce")
            missing_count = int(clean_df[col].isna().sum())
            
            if col not in imputed_stats:
                median_val = float(clean_df[col].median()) if clean_df[col].notna().any() else 0.0
                imputed_stats[col] = round(median_val, 2)
            
            fill_val = imputed_stats[col]
            if missing_count > 0:
                clean_df[col] = clean_df[col].fillna(fill_val)
                transforms.append(f"Imputed {missing_count} missing values in '{col}' with median {fill_val}.")

    # 7. Coordinates handling (forward fill per location if static)
    for coord_col in [COL_LATITUDE, COL_LONGITUDE]:
        if coord_col in clean_df.columns:
            clean_df[coord_col] = pd.to_numeric(clean_df[coord_col], errors="coerce")
            if COL_LOCATION in clean_df.columns:
                clean_df[coord_col] = clean_df.groupby(COL_LOCATION)[coord_col].transform(lambda s: s.ffill().bfill())

    # 8. Previous cases lag creation if not explicitly present
    if COL_PREVIOUS_CASES not in clean_df.columns and COL_DISEASE_CASES in clean_df.columns and COL_LOCATION in clean_df.columns:
        clean_df[COL_PREVIOUS_CASES] = clean_df.groupby(COL_LOCATION)[COL_DISEASE_CASES].shift(1)
        # For the first observation in each location, fill with current cases or 0
        clean_df[COL_PREVIOUS_CASES] = clean_df[COL_PREVIOUS_CASES].fillna(clean_df[COL_DISEASE_CASES]).fillna(0.0)
        transforms.append("Computed synthetic previous_cases lag indicator from historical sequence.")
    elif COL_PREVIOUS_CASES in clean_df.columns:
        clean_df[COL_PREVIOUS_CASES] = pd.to_numeric(clean_df[COL_PREVIOUS_CASES], errors="coerce").fillna(0.0)

    metadata = CleaningMetadata(
        initial_rows=initial_rows,
        cleaned_rows=len(clean_df),
        dropped_target_na_rows=dropped_target_na,
        imputed_values=imputed_stats,
        deduplicated_rows=dedup_count,
        transformations_applied=transforms
    )

    return clean_df, metadata
