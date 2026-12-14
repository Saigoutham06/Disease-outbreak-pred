"""V3 Dataset Profiler — deep statistical and schema inspection."""

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from src.v3.contracts import ColumnProfile, DatasetProfile


def profile_dataset(df: pd.DataFrame, filename: str = "dataset.csv") -> DatasetProfile:
    """
    Performs comprehensive structural and statistical profiling on an input DataFrame.
    Does not mutate the DataFrame.
    """
    total_rows, total_cols = df.shape
    duplicate_rows = int(df.duplicated().sum())
    memory_usage = int(df.memory_usage(deep=True).sum())

    col_profiles: Dict[str, ColumnProfile] = {}

    for col in df.columns:
        series = df[col]
        total_cnt = len(series)
        null_cnt = int(series.isna().sum())
        null_pct = round((null_cnt / total_cnt * 100.0) if total_cnt > 0 else 0.0, 2)
        unique_cnt = int(series.nunique(dropna=True))

        # Sample values (up to 5 non-null, json-serializable representations)
        non_null_samples = series.dropna().head(5).tolist()
        sample_vals = [
            str(x) if isinstance(x, (pd.Timestamp, np.datetime64)) else x 
            for x in non_null_samples
        ]

        # Inferred type
        min_v, max_v, mean_v, std_v = None, None, None, None

        if pd.api.types.is_numeric_dtype(series):
            inferred_type = "numeric"
            valid_num = series.dropna()
            if not valid_num.empty:
                min_v = round(float(valid_num.min()), 3)
                max_v = round(float(valid_num.max()), 3)
                mean_v = round(float(valid_num.mean()), 3)
                std_v = round(float(valid_num.std()), 3) if len(valid_num) > 1 else 0.0
        elif pd.api.types.is_datetime64_any_dtype(series):
            inferred_type = "datetime"
        elif pd.api.types.is_bool_dtype(series):
            inferred_type = "boolean"
        else:
            # Check if strings can be coerced to numeric or datetime
            inferred_type = "string"
            valid_non_empty = series.dropna().astype(str).str.strip()
            # If all valid are digits or floats
            num_coerced = pd.to_numeric(series, errors="coerce")
            if num_coerced.notna().sum() > 0.8 * total_cnt and total_cnt > 0:
                inferred_type = "numeric"
                valid_num = num_coerced.dropna()
                min_v = round(float(valid_num.min()), 3)
                max_v = round(float(valid_num.max()), 3)
                mean_v = round(float(valid_num.mean()), 3)
                std_v = round(float(valid_num.std()), 3) if len(valid_num) > 1 else 0.0

        col_profiles[str(col)] = ColumnProfile(
            source_name=str(col),
            inferred_type=inferred_type,
            total_count=total_cnt,
            null_count=null_cnt,
            null_percentage=null_pct,
            unique_count=unique_cnt,
            sample_values=sample_vals,
            min_value=min_v,
            max_value=max_v,
            mean_value=mean_v,
            std_value=std_v
        )

    return DatasetProfile(
        source_filename=filename,
        total_rows=total_rows,
        total_columns=total_cols,
        columns=col_profiles,
        duplicate_rows_count=duplicate_rows,
        memory_usage_bytes=memory_usage
    )
