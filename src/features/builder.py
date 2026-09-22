"""Feature engineering for temporal, environmental, and spatial signals."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    COL_PREVIOUS_CASES,
    COL_DISEASE_CASES
)


FEATURE_TEMP = "temperature"
FEATURE_RAIN = "rainfall"
FEATURE_HUMIDITY = "humidity"
FEATURE_PREV_CASES = "previous_cases"
FEATURE_MONTH = "month"
FEATURE_DAY_OF_WEEK = "day_of_week"
FEATURE_TEMP_HUMIDITY_INDEX = "temp_humidity_index"
FEATURE_HIGH_RAIN_FLAG = "high_rain_flag"

CORE_NUMERIC_FEATURES = [
    FEATURE_TEMP,
    FEATURE_RAIN,
    FEATURE_HUMIDITY,
    FEATURE_PREV_CASES,
    FEATURE_MONTH,
    FEATURE_DAY_OF_WEEK,
    FEATURE_TEMP_HUMIDITY_INDEX,
    FEATURE_HIGH_RAIN_FLAG
]


@dataclass
class FeaturePipelineArtifacts:
    feature_names: List[str]
    location_vocabulary: List[str] = field(default_factory=list)
    scaler_means: Dict[str, float] = field(default_factory=dict)
    scaler_stds: Dict[str, float] = field(default_factory=dict)


def build_features(
    df: pd.DataFrame,
    artifacts: Optional[FeaturePipelineArtifacts] = None
) -> Tuple[pd.DataFrame, FeaturePipelineArtifacts]:
    """
    Constructs analytical and ML features deterministically.
    If artifacts is provided (inference mode), applies the saved vocabulary and feature set.
    """
    feat_df = df.copy()

    # 1. Temporal features
    if COL_DATE in feat_df.columns:
        dates = pd.to_datetime(feat_df[COL_DATE], errors="coerce")
        feat_df[FEATURE_MONTH] = dates.dt.month.fillna(1).astype(int)
        feat_df[FEATURE_DAY_OF_WEEK] = dates.dt.dayofweek.fillna(0).astype(int)
    else:
        feat_df[FEATURE_MONTH] = 1
        feat_df[FEATURE_DAY_OF_WEEK] = 0

    # 2. Environmental interaction features
    temp = pd.to_numeric(feat_df[COL_TEMPERATURE], errors="coerce").fillna(25.0) if COL_TEMPERATURE in feat_df.columns else pd.Series(25.0, index=feat_df.index)
    rain = pd.to_numeric(feat_df[COL_RAINFALL], errors="coerce").fillna(0.0) if COL_RAINFALL in feat_df.columns else pd.Series(0.0, index=feat_df.index)
    hum = pd.to_numeric(feat_df[COL_HUMIDITY], errors="coerce").fillna(50.0) if COL_HUMIDITY in feat_df.columns else pd.Series(50.0, index=feat_df.index)
    prev = pd.to_numeric(feat_df[COL_PREVIOUS_CASES], errors="coerce").fillna(0.0) if COL_PREVIOUS_CASES in feat_df.columns else pd.Series(0.0, index=feat_df.index)

    feat_df[FEATURE_TEMP] = temp
    feat_df[FEATURE_RAIN] = rain
    feat_df[FEATURE_HUMIDITY] = hum
    feat_df[FEATURE_PREV_CASES] = prev

    # Combined heat-humidity index (simplified proxy for mosquito breeding climate)
    feat_df[FEATURE_TEMP_HUMIDITY_INDEX] = np.round((temp * hum) / 100.0, 2)
    # Heavy rainfall flag (> 25mm indicates high stagnation/breeding potential)
    feat_df[FEATURE_HIGH_RAIN_FLAG] = (rain > 25.0).astype(int)

    # 3. Location one-hot encoding
    if artifacts is None:
        # Training mode: build vocabulary
        if COL_LOCATION in feat_df.columns:
            locs = sorted(feat_df[COL_LOCATION].dropna().astype(str).unique().tolist())
        else:
            locs = []
        location_vocab = locs
    else:
        # Inference mode: use existing vocabulary
        location_vocab = artifacts.location_vocabulary

    for loc in location_vocab:
        col_name = f"loc_{loc.lower().replace(' ', '_')}"
        if COL_LOCATION in feat_df.columns:
            feat_df[col_name] = (feat_df[COL_LOCATION].astype(str) == loc).astype(int)
        else:
            feat_df[col_name] = 0

    # Build final list of feature columns
    loc_cols = [f"loc_{loc.lower().replace(' ', '_')}" for loc in location_vocab]
    all_feature_cols = CORE_NUMERIC_FEATURES + loc_cols

    pipeline_artifacts = FeaturePipelineArtifacts(
        feature_names=all_feature_cols,
        location_vocabulary=location_vocab
    )

    return feat_df, pipeline_artifacts
