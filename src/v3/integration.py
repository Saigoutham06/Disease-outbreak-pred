"""V3 Non-Invasive V2/V1 Integration Adapter.

Provides transparent dynamic upgrading of DatasetAdaptationPipeline without altering
any frozen V2, V1, or Gateway source files on disk.
"""

import functools
import logging
from typing import Optional
import pandas as pd
from src.adaptation.contracts import CompatibilityStatus
from src.adaptation.pipeline import DatasetAdaptationPipeline, AdaptationResult
from src.v3.engine import V3DatasetUnderstandingEngine
from src.v3.contracts import V3UnderstandingResult


logger = logging.getLogger("smop.v3.integration")

# Reference to the original V2 adapt method
_ORIGINAL_V2_ADAPT = DatasetAdaptationPipeline.adapt
_V3_ENABLED = False


def v3_wrapped_adapt(
    self: DatasetAdaptationPipeline,
    raw_df: pd.DataFrame,
    filename: str
) -> AdaptationResult:
    """
    V3 wrapper around V2 DatasetAdaptationPipeline.adapt.
    Applies V3 autonomous understanding, unit conversion, spatial hierarchy resolution,
    and composite date synthesis on the immutable working copy before passing to V2.
    """
    engine = V3DatasetUnderstandingEngine()
    v3_res: V3UnderstandingResult = engine.understand_and_adapt(raw_df, filename=filename)

    if v3_res.canonical_df is not None:
        logger.info(
            f"V3 autonomous adaptation active for '{filename}'. Passing canonical intermediate representation into V2."
        )
        # Execute frozen V2 adapt on the canonical intermediate DataFrame
        v2_res = _ORIGINAL_V2_ADAPT(self, v3_res.canonical_df, filename=filename)

        # Enrich V2 lineage records with V3 autonomous reasoning metadata
        if v3_res.temporal_structure.is_composite and v3_res.temporal_structure.synthesis_formula:
            v2_res.lineage.transformations.append(
                f"V3 Autonomous Date Synthesis: {v3_res.temporal_structure.synthesis_formula}"
            )

        if v3_res.spatial_structure.has_spatial_data:
            v2_res.lineage.transformations.append(
                f"V3 Spatial Granularity: '{v3_res.spatial_structure.primary_granularity.value}' "
                f"from hierarchy [{' -> '.join(v3_res.spatial_structure.hierarchy)}]"
            )

        for u in v3_res.unit_findings:
            if u.conversion_required and u.conversion_formula:
                v2_res.lineage.transformations.append(
                    f"V3 Unit Normalization: {u.column_name} ({u.conversion_formula})"
                )

        v2_res.lineage.transformations.append(
            f"V3 Capabilities Discovered: {', '.join(c.value for c in v3_res.capabilities.supported_capabilities)}"
        )

        return v2_res
    else:
        logger.info(
            f"V3 determined dataset '{filename}' is incomplete or incompatible. Delegating to V2 for standard diagnostics."
        )
        return _ORIGINAL_V2_ADAPT(self, raw_df, filename=filename)


def enable_v3_adaptation() -> None:
    """Activates V3 autonomous adaptation wrapper on DatasetAdaptationPipeline."""
    global _V3_ENABLED
    if not _V3_ENABLED:
        DatasetAdaptationPipeline.adapt = v3_wrapped_adapt
        _V3_ENABLED = True
        logger.info("V3 autonomous dataset understanding & adaptation enabled.")


def disable_v3_adaptation() -> None:
    """Restores original frozen V2 DatasetAdaptationPipeline.adapt."""
    global _V3_ENABLED
    if _V3_ENABLED:
        DatasetAdaptationPipeline.adapt = _ORIGINAL_V2_ADAPT
        _V3_ENABLED = False
        logger.info("V3 adaptation disabled. Restored frozen V2 baseline.")


# Automatically enable on import of src.v3
enable_v3_adaptation()
