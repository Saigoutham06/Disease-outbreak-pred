"""End-to-end dynamic dataset adaptation pipeline preserving source file immutability."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional, Tuple
import pandas as pd
from src.adaptation.contracts import (
    AdaptationLineage,
    CompatibilityReport,
    CompatibilityStatus,
    NormalizationReport,
    SchemaProfileReport,
    SemanticMappingReport
)
from src.adaptation.profiler import profile_schema
from src.adaptation.mapper import SemanticMapper
from src.adaptation.normalizer import TypeAndUnitNormalizer
from src.adaptation.compatibility import FeatureCompatibilityEngine


@dataclass
class AdaptationResult:
    canonical_df: Optional[pd.DataFrame]
    is_compatible: bool
    compatibility: CompatibilityReport
    mapping_report: SemanticMappingReport
    normalization_report: NormalizationReport
    profile_report: SchemaProfileReport
    lineage: AdaptationLineage


class DatasetAdaptationPipeline:
    """
    Orchestrates dataset profiling, semantic mapping, normalization, canonicalization,
    compatibility checking, and lineage logging without modifying the original input file.
    """
    def __init__(self):
        self.mapper = SemanticMapper()
        self.normalizer = TypeAndUnitNormalizer()
        self.compatibility_engine = FeatureCompatibilityEngine()

    def adapt(self, raw_df: pd.DataFrame, filename: str) -> AdaptationResult:
        # Guarantee source file immutability: operate strictly on a detached copy
        working_df = raw_df.copy(deep=True)
        raw_rows, raw_cols = len(working_df), len(working_df.columns)

        # 1. Profile schema
        profile_rep = profile_schema(working_df)

        # 2. Semantic column mapping
        mapping_rep = self.mapper.map_schema(profile_rep)

        # 3. Type and Unit Normalization
        norm_df, norm_rep = self.normalizer.normalize(
            working_df,
            mapping=mapping_rep.mapped_columns,
            column_profiles=profile_rep.columns
        )

        # 4. Standardize to Canonical Column Names
        rename_map = {src: can for can, src in mapping_rep.mapped_columns.items()}
        canonical_df = norm_df.rename(columns=rename_map)

        # Retain only mapped canonical columns and any unmapped source columns for transparency
        available_canonical = list(mapping_rep.mapped_columns.keys())

        # 5. Feature Compatibility Validation
        comp_rep = self.compatibility_engine.evaluate(available_canonical)

        # 6. Build Lineage Metadata
        transforms = [r.details for r in norm_rep.conversions_applied]
        dropped_dict = {col: "Ignorable metadata column" for col in mapping_rep.dropped_columns}
        for unres in mapping_rep.unresolved_columns:
            dropped_dict[unres] = "Unresolved semantic mapping"

        lineage = AdaptationLineage(
            source_filename=filename,
            raw_row_count=raw_rows,
            raw_column_count=raw_cols,
            clean_row_count=len(canonical_df),
            clean_column_count=len(canonical_df.columns),
            mappings=mapping_rep.mapped_columns,
            transformations=transforms,
            dropped_columns=dropped_dict,
            compatibility=comp_rep,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        is_compatible = comp_rep.status == CompatibilityStatus.COMPATIBLE

        return AdaptationResult(
            canonical_df=canonical_df if is_compatible else None,
            is_compatible=is_compatible,
            compatibility=comp_rep,
            mapping_report=mapping_rep,
            normalization_report=norm_rep,
            profile_report=profile_rep,
            lineage=lineage
        )
