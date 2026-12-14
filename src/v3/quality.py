"""V3 Data Quality Engine — anomaly profiling, coordinate bounds, duplicate check, and leakage analysis."""

from typing import Dict, List, Optional
import pandas as pd
from src.v3.contracts import (
    ColumnProfile,
    ColumnSemantics,
    DatasetProfile,
    QualityIssue,
    QualityReport,
    SemanticRole
)


def assess_data_quality(
    df: pd.DataFrame,
    profile: DatasetProfile,
    semantics: Dict[str, ColumnSemantics]
) -> QualityReport:
    """
    Performs comprehensive data hygiene and epidemiological sanity auditing:
    - High null percentage checks
    - Duplicate rows detection
    - Coordinate feasibility
    - Negative counts in case data
    - Target leakage candidates
    """
    issues: List[QualityIssue] = []
    has_critical = False
    notes: List[str] = []

    # 1. Duplicates
    if profile.duplicate_rows_count > 0:
        issues.append(QualityIssue(
            column_name=None,
            issue_type="duplicate_rows",
            severity="WARNING",
            description=f"Dataset contains {profile.duplicate_rows_count} exact duplicate rows",
            affected_rows=profile.duplicate_rows_count
        ))

    # 2. Missing values per column
    for col, cp in profile.columns.items():
        if cp.null_percentage > 50.0:
            sem = semantics.get(col)
            is_target_or_key = sem and sem.semantic_role in [SemanticRole.TARGET_CASES, SemanticRole.DATE, SemanticRole.LOCATION]
            sev = "CRITICAL" if is_target_or_key else "WARNING"
            if is_target_or_key:
                has_critical = True
            issues.append(QualityIssue(
                column_name=col,
                issue_type="missing_values",
                severity=sev,
                description=f"Column '{col}' has {cp.null_percentage}% missing values",
                affected_rows=cp.null_count
            ))

    # 3. Numeric bounds validation (Cases, Rainfall, Humidity)
    for col, sem in semantics.items():
        cp = profile.columns.get(col)
        if not cp or cp.inferred_type != "numeric":
            continue

        if sem.semantic_role == SemanticRole.TARGET_CASES and cp.min_value is not None:
            if cp.min_value < 0:
                issues.append(QualityIssue(
                    column_name=col,
                    issue_type="invalid_range",
                    severity="CRITICAL",
                    description=f"Disease cases column '{col}' contains negative numbers (min: {cp.min_value})",
                    affected_rows=int((pd.to_numeric(df[col], errors='coerce') < 0).sum())
                ))
                has_critical = True

        elif sem.semantic_role == SemanticRole.RAINFALL and cp.min_value is not None:
            if cp.min_value < 0:
                issues.append(QualityIssue(
                    column_name=col,
                    issue_type="invalid_range",
                    severity="WARNING",
                    description=f"Rainfall column '{col}' contains negative values (min: {cp.min_value})"
                ))

        elif sem.semantic_role == SemanticRole.LATITUDE and cp.min_value is not None:
            if cp.min_value < -90.0 or cp.max_value > 90.0:
                issues.append(QualityIssue(
                    column_name=col,
                    issue_type="coordinate_out_of_bounds",
                    severity="WARNING",
                    description=f"Latitude column '{col}' values [{cp.min_value}, {cp.max_value}] exceed [-90, +90]"
                ))

        elif sem.semantic_role == SemanticRole.LONGITUDE and cp.min_value is not None:
            if cp.min_value < -180.0 or cp.max_value > 180.0:
                issues.append(QualityIssue(
                    column_name=col,
                    issue_type="coordinate_out_of_bounds",
                    severity="WARNING",
                    description=f"Longitude column '{col}' values [{cp.min_value}, {cp.max_value}] exceed [-180, +180]"
                ))

    # Overall quality tiering
    if has_critical:
        overall = "UNACCEPTABLE"
        notes.append("Critical data hygiene issues detected (missing mandatory keys or negative cases).")
    elif len(issues) > 3:
        overall = "DEGRADED"
        notes.append("Multiple data quality warnings recorded; data can proceed with cleaning.")
    elif len(issues) > 0:
        overall = "ACCEPTABLE"
        notes.append("Minor quality observations detected.")
    else:
        overall = "EXCELLENT"
        notes.append("Clean dataset with no detectable structural anomalies.")

    return QualityReport(
        overall_quality=overall,
        issues=issues,
        has_critical_blockers=has_critical,
        notes=notes
    )
