"""V3 Unit Reasoning Engine — evidence-backed unit detection and conversions."""

from typing import Dict, List, Optional, Tuple
import pandas as pd
from src.v3.contracts import (
    ColumnProfile,
    ColumnSemantics,
    ConfidenceLevel,
    SemanticRole,
    UnitFinding
)


def analyze_units(
    semantics: Dict[str, ColumnSemantics],
    profiles: Dict[str, ColumnProfile]
) -> List[UnitFinding]:
    """
    Evaluates numeric environmental columns to determine their physical units.
    Only recommends conversion when evidence (header + physical bounds) strictly supports it.
    """
    findings: List[UnitFinding] = []

    for col_name, sem in semantics.items():
        prof = profiles.get(col_name)
        if not prof or prof.inferred_type != "numeric":
            continue

        # 1. Temperature
        if sem.semantic_role == SemanticRole.TEMPERATURE:
            evidence: List[str] = []
            min_v, max_v = prof.min_value, prof.max_value
            token = col_name.strip().lower()

            if min_v is not None and max_v is not None:
                # Evidence for Kelvin
                if 250.0 <= min_v <= 340.0 and 270.0 <= max_v <= 350.0:
                    evidence.append(f"Header '{col_name}' temperature values [{min_v}, {max_v}] match ambient planetary Kelvin range (~273-320K)")
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Kelvin",
                        standard_unit="Celsius",
                        conversion_required=True,
                        conversion_formula="celsius = kelvin - 273.15",
                        confidence=ConfidenceLevel.HIGH,
                        evidence=evidence
                    ))
                # Evidence for Fahrenheit
                elif "fahrenheit" in token or token.endswith("_f") or ("f" in token and 45.0 <= min_v and max_v <= 120.0):
                    evidence.append(f"Header '{col_name}' and values [{min_v}, {max_v}] indicate Fahrenheit scale")
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Fahrenheit",
                        standard_unit="Celsius",
                        conversion_required=True,
                        conversion_formula="celsius = (fahrenheit - 32.0) * 5.0 / 9.0",
                        confidence=ConfidenceLevel.HIGH,
                        evidence=evidence
                    ))
                # Standard Celsius
                elif -20.0 <= min_v <= 50.0 and 0.0 <= max_v <= 60.0:
                    evidence.append(f"Values [{min_v}, {max_v}] standard for ambient Celsius")
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Celsius",
                        standard_unit="Celsius",
                        conversion_required=False,
                        confidence=ConfidenceLevel.HIGH,
                        evidence=evidence
                    ))
                else:
                    evidence.append(f"Values [{min_v}, {max_v}] ambiguous for temperature scale")
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Unknown",
                        standard_unit="Celsius",
                        conversion_required=False,
                        confidence=ConfidenceLevel.AMBIGUOUS,
                        evidence=evidence
                    ))

        # 2. Rainfall / Precipitation
        elif sem.semantic_role == SemanticRole.RAINFALL:
            evidence = []
            token = col_name.strip().lower()
            if "inch" in token or token.endswith("_in"):
                evidence.append(f"Header token '{col_name}' indicates rainfall measured in inches")
                findings.append(UnitFinding(
                    column_name=col_name,
                    detected_unit="Inches",
                    standard_unit="Millimetres",
                    conversion_required=True,
                    conversion_formula="mm = inches * 25.4",
                    confidence=ConfidenceLevel.HIGH,
                    evidence=evidence
                ))
            else:
                findings.append(UnitFinding(
                    column_name=col_name,
                    detected_unit="Millimetres",
                    standard_unit="Millimetres",
                    conversion_required=False,
                    confidence=ConfidenceLevel.HIGH,
                    evidence=[f"Rainfall in '{col_name}' treated as standard millimetres (mm)"]
                ))

        # 3. Humidity
        elif sem.semantic_role == SemanticRole.HUMIDITY:
            min_v, max_v = prof.min_value, prof.max_value
            if min_v is not None and max_v is not None:
                if 0.0 <= min_v and max_v <= 1.01:
                    # Humidity fraction [0.0 - 1.0] -> convert to percentage [0 - 100]
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Fraction (0.0-1.0)",
                        standard_unit="Percentage (0-100%)",
                        conversion_required=True,
                        conversion_formula="pct = fraction * 100.0",
                        confidence=ConfidenceLevel.HIGH,
                        evidence=[f"Values [{min_v}, {max_v}] indicate fractional humidity [0, 1]"]
                    ))
                else:
                    findings.append(UnitFinding(
                        column_name=col_name,
                        detected_unit="Percentage (0-100%)",
                        standard_unit="Percentage (0-100%)",
                        conversion_required=False,
                        confidence=ConfidenceLevel.HIGH,
                        evidence=[f"Values [{min_v}, {max_v}] consistent with relative humidity percentage"]
                    ))

    return findings
