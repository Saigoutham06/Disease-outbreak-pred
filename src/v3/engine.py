"""V3 Dataset Understanding & Autonomous Compatibility Engine — Main Orchestrator."""

import logging
from typing import Dict, Optional, Tuple
import numpy as np
import pandas as pd
from src.v3.contracts import (
    AdaptationPlan,
    CapabilityReport,
    ColumnSemantics,
    CompatibilityStatus,
    DatasetProfile,
    MultiDiseaseStatus,
    QualityReport,
    SemanticRole,
    SpatialStructure,
    TemporalStructure,
    UnitFinding,
    V3UnderstandingResult
)
from src.v3.profiler import profile_dataset
from src.v3.semantic import understand_all_columns
from src.v3.temporal import analyze_temporal_structure
from src.v3.spatial import analyze_spatial_structure
from src.v3.units import analyze_units
from src.v3.quality import assess_data_quality
from src.v3.capabilities import discover_capabilities
from src.v3.model_contract import ModelContractEngine, V1_REGRESSION_CONTRACT
from src.v3.planner import create_adaptation_plan


logger = logging.getLogger("smop.v3")


class V3DatasetUnderstandingEngine:
    """
    Autonomous intelligence coordinator that profiles, explains, and safely adapts
    heterogeneous tabular datasets for the downstream V2/V1 core without source mutation.
    """
    def __init__(self, contract=V1_REGRESSION_CONTRACT):
        self.contract_engine = ModelContractEngine(contract)

    def understand_and_adapt(
        self,
        raw_df: pd.DataFrame,
        filename: str = "dataset.csv"
    ) -> V3UnderstandingResult:
        """
        Executes end-to-end understanding, capability discovery, contract evaluation,
        and generates canonical intermediate DataFrame if adaptable.
        The source raw_df is strictly guaranteed immutability.
        """
        # 0. Immutability guarantee
        df_copy = raw_df.copy(deep=True)

        # 1. Dataset Profiling
        profile = profile_dataset(df_copy, filename=filename)

        # 2. Semantic Column Role Inference
        semantics = understand_all_columns(profile)

        # 3. Temporal Understanding & Synthesis
        temporal, synthesized_date = analyze_temporal_structure(df_copy, semantics)

        # 4. Spatial Understanding & Hierarchy
        spatial = analyze_spatial_structure(df_copy, semantics)

        # 5. Unit Detection & Conversion Evaluation
        units = analyze_units(semantics, profile.columns)

        # 6. Data Quality & Hygiene Assessment
        quality = assess_data_quality(df_copy, profile, semantics)

        # 7. Capability Discovery & Multi-Disease Analysis
        capabilities, multi_disease = discover_capabilities(df_copy, semantics, temporal, spatial)

        # 8. Model Contract Matching
        identified_roles = {s.semantic_role for s in semantics.values()}
        compat_status, diagnostics = self.contract_engine.evaluate(
            identified_roles=identified_roles,
            temporal=temporal,
            spatial=spatial
        )

        # 9. Adaptation Plan Generation
        plan = create_adaptation_plan(
            semantics=semantics,
            temporal=temporal,
            spatial=spatial,
            units=units,
            compatibility=compat_status,
            compat_diagnostics=diagnostics
        )

        # 10. Execute Plan on In-Memory Working Copy to produce Canonical Intermediate DataFrame
        canonical_df = None
        if plan.is_executable:
            canonical_df = self._execute_adaptation(
                working_df=df_copy,
                plan=plan,
                synthesized_date=synthesized_date
            )

        return V3UnderstandingResult(
            profile=profile,
            column_semantics=semantics,
            temporal_structure=temporal,
            spatial_structure=spatial,
            unit_findings=units,
            quality_report=quality,
            capabilities=capabilities,
            multi_disease_status=multi_disease,
            adaptation_plan=plan,
            canonical_df=canonical_df
        )

    def _execute_adaptation(
        self,
        working_df: pd.DataFrame,
        plan: AdaptationPlan,
        synthesized_date: Optional[pd.Series]
    ) -> pd.DataFrame:
        """
        Applies transformation steps deterministically according to the adaptation plan.
        """
        adapted = working_df.copy()

        # Step A: Drop metadata/unnamed columns
        drop_cols = [s.source_columns[0] for s in plan.steps if s.step_type == "DROP_METADATA"]
        if drop_cols:
            adapted = adapted.drop(columns=[c for c in drop_cols if c in adapted.columns], errors="ignore")

        # Step B: Inject synthesized date if applicable
        date_steps = [s for s in plan.steps if s.step_type == "SYNTHESIZE_DATE"]
        if date_steps and synthesized_date is not None:
            adapted["date"] = synthesized_date
            # Clean up consumed date component columns so downstream V1/V2 schema detection does not alias 'day' to a second 'date'
            for ds in date_steps:
                adapted = adapted.drop(columns=[c for c in ds.source_columns if c in adapted.columns and c != "date"], errors="ignore")

        # Step C: Unit conversions
        for s in plan.steps:
            if s.step_type == "CONVERT_UNIT":
                col = s.source_columns[0]
                from_u = s.parameters.get("from_unit")
                if col in adapted.columns and pd.api.types.is_numeric_dtype(adapted[col]):
                    if from_u == "Kelvin":
                        adapted[col] = (adapted[col] - 273.15).round(2)
                    elif from_u == "Fahrenheit":
                        adapted[col] = ((adapted[col] - 32.0) * 5.0 / 9.0).round(2)
                    elif from_u == "Inches":
                        adapted[col] = (adapted[col] * 25.4).round(2)
                    elif from_u == "Fraction (0.0-1.0)":
                        adapted[col] = (adapted[col] * 100.0).round(1)

        # Step D: Canonical column renaming
        rename_map: Dict[str, str] = {}
        for s in plan.steps:
            if s.step_type == "MAP_COLUMN":
                src = s.source_columns[0]
                tgt = s.target_column
                if src in adapted.columns and src != tgt:
                    rename_map[src] = tgt

        if rename_map:
            adapted = adapted.rename(columns=rename_map)

        # Step E: Ensure core environmental columns exist (as NaN if missing)
        # to allow V1 preprocessor baseline imputation without pandas groupby KeyError
        for env_col in ["temperature", "rainfall", "humidity"]:
            if env_col not in adapted.columns:
                adapted[env_col] = np.nan

        return adapted
