"""V3 Temporal Reasoning Engine — component synthesis, frequency, and date structure analysis."""

from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from src.v3.contracts import (
    ColumnSemantics,
    SemanticRole,
    TemporalGranularity,
    TemporalStructure
)


MONTH_NAME_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12
}


def analyze_temporal_structure(
    df: pd.DataFrame,
    semantics: Dict[str, ColumnSemantics]
) -> Tuple[TemporalStructure, Optional[pd.Series]]:
    """
    Analyzes temporal dimensions across the DataFrame.
    If composite components (year, month, day) are present, synthesizes a canonical date series.
    Returns (TemporalStructure, synthesized_date_series_or_None).
    """
    evidence: List[str] = []
    
    # 1. Check for dedicated date column
    date_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.DATE]
    if date_cols:
        primary_date_col = date_cols[0]
        parsed = pd.to_datetime(df[primary_date_col], errors="coerce")
        valid_dates = parsed.dropna()
        if not valid_dates.empty:
            min_d = str(valid_dates.min())[:10]
            max_d = str(valid_dates.max())[:10]
            span = int((valid_dates.max() - valid_dates.min()).days)
            evidence.append(f"Found dedicated date column '{primary_date_col}' with range [{min_d} to {max_d}]")
            
            # Detect cadence
            gran = TemporalGranularity.DAILY
            if span > 60 and len(valid_dates) < span / 3:
                gran = TemporalGranularity.WEEKLY
                
            return TemporalStructure(
                has_temporal_data=True,
                granularity=gran,
                is_composite=False,
                date_columns=[primary_date_col],
                synthesis_formula=None,
                min_date=min_d,
                max_date=max_d,
                span_days=span,
                evidence=evidence
            ), None

    # 2. Check for composite date components (year, month, day)
    year_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.YEAR]
    month_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.MONTH]
    day_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.DAY]
    week_cols = [col for col, s in semantics.items() if s.semantic_role == SemanticRole.WEEK]

    if year_cols and month_cols and day_cols:
        y_col, m_col, d_col = year_cols[0], month_cols[0], day_cols[0]
        evidence.append(f"Detected composite date fields: Year='{y_col}', Month='{m_col}', Day='{d_col}'")
        
        # Parse months (numeric or abbreviation)
        m_series = df[m_col].copy()
        if m_series.dtype == object or str(m_series.dtype).startswith("str"):
            # Check if strings like 'Jan', 'Feb' or numbers stored as strings
            m_series = m_series.astype(str).str.strip().str.lower()
            m_numeric = m_series.map(MONTH_NAME_MAP)
            # If map produced mostly nulls, try direct numeric coercion
            if m_numeric.isna().sum() > 0.5 * len(df):
                m_numeric = pd.to_numeric(df[m_col], errors="coerce").fillna(1).astype(int)
            else:
                m_numeric = m_numeric.fillna(1).astype(int)
        else:
            m_numeric = pd.to_numeric(df[m_col], errors="coerce").fillna(1).astype(int)

        y_numeric = pd.to_numeric(df[y_col], errors="coerce").fillna(2025).astype(int)
        d_numeric = pd.to_numeric(df[d_col], errors="coerce").fillna(1).astype(int)

        # Synthesize date strings
        try:
            date_strings = [
                f"{y:04d}-{max(1, min(12, m)):02d}-{max(1, min(31, d)):02d}"
                for y, m, d in zip(y_numeric, m_numeric, d_numeric)
            ]
            synthesized_dt = pd.to_datetime(date_strings, errors="coerce")
            valid_dt = synthesized_dt.dropna()
            
            min_d = str(valid_dt.min())[:10] if not valid_dt.empty else None
            max_d = str(valid_dt.max())[:10] if not valid_dt.empty else None
            span = int((valid_dt.max() - valid_dt.min()).days) if not valid_dt.empty else 0
            
            evidence.append(f"Successfully synthesized canonical dates spanning {min_d} to {max_d}")

            return TemporalStructure(
                has_temporal_data=True,
                granularity=TemporalGranularity.COMPOSITE,
                is_composite=True,
                date_columns=[y_col, m_col, d_col],
                synthesis_formula=f"ISO_DATE({y_col}, {m_col}, {d_col})",
                min_date=min_d,
                max_date=max_d,
                span_days=span,
                evidence=evidence
            ), pd.Series(date_strings, index=df.index)
        except Exception as e:
            evidence.append(f"Failed to synthesize dates from composite parts: {str(e)}")

    elif year_cols and week_cols:
        y_col, w_col = year_cols[0], week_cols[0]
        evidence.append(f"Detected Year-Week fields: Year='{y_col}', Week='{w_col}'")
        try:
            y_numeric = pd.to_numeric(df[y_col], errors="coerce").fillna(2025).astype(int)
            w_numeric = pd.to_numeric(df[w_col], errors="coerce").fillna(1).astype(int)
            # Create approximate weekly dates (Monday of each week)
            date_strings = [
                f"{y}-W{max(1, min(53, w)):02d}-1"
                for y, w in zip(y_numeric, w_numeric)
            ]
            synthesized_dt = pd.to_datetime(date_strings, format="%Y-W%W-%w", errors="coerce")
            valid_dt = synthesized_dt.dropna()
            min_d = str(valid_dt.min())[:10] if not valid_dt.empty else None
            max_d = str(valid_dt.max())[:10] if not valid_dt.empty else None
            span = int((valid_dt.max() - valid_dt.min()).days) if not valid_dt.empty else 0

            return TemporalStructure(
                has_temporal_data=True,
                granularity=TemporalGranularity.WEEKLY,
                is_composite=True,
                date_columns=[y_col, w_col],
                synthesis_formula=f"WEEKLY_DATE({y_col}, {w_col})",
                min_date=min_d,
                max_date=max_d,
                span_days=span,
                evidence=evidence
            ), pd.Series(date_strings, index=df.index)
        except Exception as e:
            evidence.append(f"Failed to synthesize weekly dates: {str(e)}")

    # No recognized temporal structure
    evidence.append("No unambiguous date or composite temporal fields found.")
    return TemporalStructure(
        has_temporal_data=False,
        granularity=TemporalGranularity.UNKNOWN,
        is_composite=False,
        date_columns=[],
        evidence=evidence
    ), None
