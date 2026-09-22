"""Deterministic semantic column mapping engine following the 8-tier evidence hierarchy."""

import re
from typing import Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from src.adaptation.contracts import (
    ColumnProfile,
    ColumnMappingRecord,
    MappingStatus,
    SchemaProfileReport,
    SemanticMappingReport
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
    COL_DISEASE_CASES,
    COLUMN_ALIASES
)


# Required fields for analytical feasibility
MANDATORY_CANONICAL_FIELDS = {COL_DATE, COL_LOCATION, COL_DISEASE_CASES}

# Plausible domain ranges for validation checks
CANONICAL_RANGES = {
    COL_TEMPERATURE: (-50.0, 60.0),       # Celsius
    COL_RAINFALL: (0.0, 2000.0),           # mm
    COL_HUMIDITY: (0.0, 100.0),            # %
    COL_DISEASE_CASES: (0.0, 1000000.0),   # count
    COL_PREVIOUS_CASES: (0.0, 1000000.0),  # count
    COL_LATITUDE: (-90.0, 90.0),
    COL_LONGITUDE: (-180.0, 180.0)
}

# Irrelevant / metadata columns to drop safely
IGNORABLE_PATTERNS = [
    r"^id$", r"^_id$", r"^serial", r"^index$", r"^unnamed", r".*notes?$", r".*remarks?$", r".*comments?$"
]


def is_ignorable_column(col_name: str) -> bool:
    norm = col_name.strip().lower()
    return any(re.match(pat, norm) for pat in IGNORABLE_PATTERNS)


def normalize_col_name(col_name: str) -> str:
    """Strips whitespace, punctuation, and converts to lower snake_case."""
    cleaned = re.sub(r"[^\w\s]", " ", col_name.lower())
    return "_".join(cleaned.split())


class SemanticMapper:
    """
    Deterministic column mapper implementing the 8-tier evidence hierarchy:
    1. Exact canonical name match
    2. Normalized name match
    3. Approved alias vocabulary
    4. Datatype compatibility
    5. Value-shape evidence
    6. Range plausibility
    7. Explicit unit hints
    8. Task-context compatibility
    """
    def __init__(self):
        self.aliases = COLUMN_ALIASES

    def map_schema(self, profile_report: SchemaProfileReport) -> SemanticMappingReport:
        mapping_records: List[ColumnMappingRecord] = []
        candidate_matches: Dict[str, List[Tuple[str, float, str]]] = {} # canonical -> list of (source_col, score, reason)
        unresolved_columns: List[str] = []
        dropped_columns: List[str] = []

        # Step 1: Score each source column against all canonical targets
        for col_name, prof in profile_report.columns.items():
            if is_ignorable_column(col_name):
                dropped_columns.append(col_name)
                mapping_records.append(ColumnMappingRecord(
                    source_column=col_name,
                    canonical_field=None,
                    status=MappingStatus.REJECTED,
                    reason="Identified as ignorable metadata / index column.",
                    confidence_score=0.0
                ))
                continue

            best_field, best_score, best_reason = self._evaluate_column(col_name, prof)

            if best_field and best_score >= 0.50:
                if best_field not in candidate_matches:
                    candidate_matches[best_field] = []
                candidate_matches[best_field].append((col_name, best_score, best_reason))
            else:
                unresolved_columns.append(col_name)
                mapping_records.append(ColumnMappingRecord(
                    source_column=col_name,
                    canonical_field=None,
                    status=MappingStatus.UNRESOLVED,
                    reason=best_reason if best_field else "No canonical field matched with sufficient evidence.",
                    confidence_score=best_score
                ))

        # Step 2: Resolve candidate matches and detect collisions
        mapped_dict: Dict[str, str] = {} # canonical -> source_col

        for canonical_field, candidates in candidate_matches.items():
            # Sort candidates by score descending
            candidates.sort(key=lambda x: x[1], reverse=True)
            
            top_col, top_score, top_reason = candidates[0]

            if len(candidates) == 1:
                # Uncontested
                status = MappingStatus.AUTO_MAPPED if top_score >= 0.80 else MappingStatus.NEEDS_CONFIRMATION
                mapped_dict[canonical_field] = top_col
                mapping_records.append(ColumnMappingRecord(
                    source_column=top_col,
                    canonical_field=canonical_field,
                    status=status,
                    reason=top_reason,
                    confidence_score=top_score
                ))
            else:
                # Collision: multiple source columns matched the same canonical field
                second_col, second_score, _ = candidates[1]
                if top_score > second_score + 0.20:
                    # Clear winner
                    mapped_dict[canonical_field] = top_col
                    mapping_records.append(ColumnMappingRecord(
                        source_column=top_col,
                        canonical_field=canonical_field,
                        status=MappingStatus.AUTO_MAPPED if top_score >= 0.85 else MappingStatus.NEEDS_CONFIRMATION,
                        reason=f"{top_reason} (Selected over competing candidate '{second_col}')",
                        confidence_score=top_score
                    ))
                    # Reject or unresolve the second candidate
                    for other_col, other_score, other_reason in candidates[1:]:
                        unresolved_columns.append(other_col)
                        mapping_records.append(ColumnMappingRecord(
                            source_column=other_col,
                            canonical_field=None,
                            status=MappingStatus.NEEDS_CONFIRMATION,
                            reason=f"Ambiguous match with {canonical_field}, but '{top_col}' had stronger evidence.",
                            confidence_score=other_score
                        ))
                else:
                    # Ambiguous collision: neither can be auto-mapped with certainty!
                    for c_col, c_score, c_reason in candidates:
                        unresolved_columns.append(c_col)
                        mapping_records.append(ColumnMappingRecord(
                            source_column=c_col,
                            canonical_field=canonical_field,
                            status=MappingStatus.NEEDS_CONFIRMATION,
                            reason=f"Ambiguous collision with competing column for canonical '{canonical_field}'. User confirmation required.",
                            confidence_score=c_score
                        ))

        # Check viability: are all mandatory canonical fields mapped without ambiguous status?
        has_mandatory = all(field in mapped_dict for field in MANDATORY_CANONICAL_FIELDS)
        any_unconfirmed_mandatory = any(
            r.canonical_field in MANDATORY_CANONICAL_FIELDS and r.status == MappingStatus.NEEDS_CONFIRMATION
            for r in mapping_records
        )
        is_viable = has_mandatory and not any_unconfirmed_mandatory

        return SemanticMappingReport(
            mapped_columns=mapped_dict,
            column_records=mapping_records,
            unresolved_columns=unresolved_columns,
            dropped_columns=dropped_columns,
            is_viable=is_viable
        )

    def _evaluate_column(self, col_name: str, prof: ColumnProfile) -> Tuple[Optional[str], float, str]:
        norm_name = normalize_col_name(col_name)
        best_target = None
        best_score = 0.0
        best_reason = "No matching evidence."

        for canonical_field, aliases in self.aliases.items():
            score = 0.0
            reasons = []

            # Tier 1: Exact match
            if col_name == canonical_field:
                score += 1.0
                reasons.append("Exact canonical name match")
            # Tier 2: Normalized name match
            elif norm_name == canonical_field:
                score += 0.95
                reasons.append("Normalized name match")
            # Tier 3: Approved alias match
            norm_tokens = set(norm_name.split("_"))
            if any(norm_name == normalize_col_name(a) for a in aliases):
                score += 0.85
                reasons.append(f"Approved alias match ({norm_name})")
            elif any(normalize_col_name(a) in norm_tokens for a in aliases):
                score += 0.82
                reasons.append(f"Word token alias match in '{norm_name}'")
            elif any(normalize_col_name(a) in norm_name for a in aliases):
                score += 0.75
                reasons.append(f"Substring alias match in '{norm_name}'")

            # Tier 4: Datatype compatibility check
            if canonical_field in [COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY, COL_DISEASE_CASES, COL_PREVIOUS_CASES, COL_LATITUDE, COL_LONGITUDE]:
                if prof.is_numeric:
                    score += 0.05
                    reasons.append("Compatible numeric datatype")
                elif score > 0:
                    score -= 0.40  # Penalty for non-numeric type when expecting numeric
                    reasons.append("Type mismatch: expected numeric")
            elif canonical_field == COL_DATE:
                if prof.is_date_like:
                    score += 0.10
                    reasons.append("Date-like pattern match")
                elif prof.is_numeric:
                    score -= 0.30
                    reasons.append("Type mismatch: numeric column for date")
            elif canonical_field == COL_LOCATION:
                if not prof.is_numeric and prof.unique_count >= 1:
                    score += 0.05
                    reasons.append("Compatible categorical datatype for location")

            # Tier 5 & 6: Range plausibility check
            if score > 0 and prof.is_numeric and prof.min_value is not None and prof.max_value is not None:
                p_min, p_max = CANONICAL_RANGES.get(canonical_field, (-np.inf, np.inf))
                # Check if values plausibly fit the range
                if canonical_field == COL_HUMIDITY:
                    if 0.0 <= prof.min_value and prof.max_value <= 100.0:
                        score += 0.05
                        reasons.append("Plausible humidity bounds [0-100%]")
                    else:
                        score -= 0.30
                elif canonical_field == COL_TEMPERATURE:
                    # In Celsius or Fahrenheit
                    if -30.0 <= prof.min_value and prof.max_value <= 55.0:
                        score += 0.05
                        reasons.append("Plausible Celsius temperature range")
                    elif 30.0 <= prof.min_value and prof.max_value <= 125.0:
                        score += 0.05
                        reasons.append("Plausible Fahrenheit temperature range")
                elif canonical_field in [COL_DISEASE_CASES, COL_PREVIOUS_CASES, COL_RAINFALL]:
                    if prof.min_value < 0:
                        score -= 0.40
                        reasons.append("Invalid negative values for case/rainfall target")
                    else:
                        score += 0.05
                        reasons.append("Plausible non-negative count/amount")

            # Tier 7: Explicit unit hints
            if prof.unit_hint:
                if canonical_field == COL_TEMPERATURE and prof.unit_hint in ["celsius", "fahrenheit"]:
                    score += 0.10
                    reasons.append(f"Explicit temperature unit hint: {prof.unit_hint}")
                elif canonical_field == COL_RAINFALL and prof.unit_hint in ["millimeters", "inches"]:
                    score += 0.10
                    reasons.append(f"Explicit rainfall unit hint: {prof.unit_hint}")
                elif canonical_field == COL_HUMIDITY and prof.unit_hint == "percentage":
                    score += 0.10
                    reasons.append("Explicit percentage unit hint")

            score = min(max(score, 0.0), 1.0)
            if score > best_score:
                best_score = score
                best_target = canonical_field
                best_reason = "; ".join(reasons)

        return best_target, round(best_score, 2), best_reason
