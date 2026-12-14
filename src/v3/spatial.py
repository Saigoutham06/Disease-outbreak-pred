"""V3 Spatial Reasoning Engine — geographic hierarchy, coordinate validation, and granularity selection."""

from typing import Dict, List, Optional, Tuple
import pandas as pd
from src.v3.contracts import (
    ColumnSemantics,
    SemanticRole,
    SpatialGranularity,
    SpatialStructure
)


def analyze_spatial_structure(
    df: pd.DataFrame,
    semantics: Dict[str, ColumnSemantics]
) -> SpatialStructure:
    """
    Evaluates spatial dimensions across the dataset:
    - Builds hierarchical relationships (e.g. State -> District)
    - Selects the optimal spatial granularity for epidemiological modeling
    - Validates latitude/longitude bounds
    """
    evidence: List[str] = []
    hierarchy: List[str] = []
    primary_gran = SpatialGranularity.UNKNOWN
    primary_loc_col: Optional[str] = None
    lat_col: Optional[str] = None
    lon_col: Optional[str] = None

    # Check for coordinates
    lat_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.LATITUDE]
    lon_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.LONGITUDE]

    coords_valid = False
    if lat_cols and lon_cols:
        lat_col, lon_col = lat_cols[0], lon_cols[0]
        lat_s = pd.to_numeric(df[lat_col], errors="coerce").dropna()
        lon_s = pd.to_numeric(df[lon_col], errors="coerce").dropna()
        if not lat_s.empty and not lon_s.empty:
            if (-90.0 <= lat_s.min() and lat_s.max() <= 90.0) and (-180.0 <= lon_s.min() and lon_s.max() <= 180.0):
                coords_valid = True
                evidence.append(f"Valid geographic coordinates in '{lat_col}' and '{lon_col}'")
            else:
                evidence.append(f"Coordinates in '{lat_col}' or '{lon_col}' exceed valid earth bounds")

    # Evaluate administrative hierarchy
    state_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.STATE]
    dist_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.DISTRICT]
    city_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.CITY]
    generic_loc_cols = [c for c, s in semantics.items() if s.semantic_role == SemanticRole.LOCATION]

    if state_cols:
        hierarchy.append(state_cols[0])
    if dist_cols:
        hierarchy.append(dist_cols[0])
    if city_cols:
        hierarchy.append(city_cols[0])

    # Select primary location unit for epidemiological modeling (prefer district > city > location > state)
    if dist_cols:
        primary_loc_col = dist_cols[0]
        primary_gran = SpatialGranularity.DISTRICT
        evidence.append(f"Designated '{primary_loc_col}' as primary spatial dimension (district-level granularity)")
    elif city_cols:
        primary_loc_col = city_cols[0]
        primary_gran = SpatialGranularity.CITY
        evidence.append(f"Designated '{primary_loc_col}' as primary spatial dimension (city-level granularity)")
    elif generic_loc_cols:
        primary_loc_col = generic_loc_cols[0]
        primary_gran = SpatialGranularity.UNKNOWN
        evidence.append(f"Designated '{primary_loc_col}' as primary spatial dimension (generic location)")
    elif state_cols:
        primary_loc_col = state_cols[0]
        primary_gran = SpatialGranularity.STATE
        evidence.append(f"Designated '{primary_loc_col}' as primary spatial dimension (state-level granularity)")

    has_spatial = primary_loc_col is not None or coords_valid

    # Summary stats
    unique_count = 0
    unique_sample: List[str] = []
    if primary_loc_col is not None and primary_loc_col in df:
        s_loc = df[primary_loc_col].dropna().astype(str)
        unique_count = int(s_loc.nunique())
        unique_sample = s_loc.unique()[:5].tolist()

    if hierarchy:
        evidence.append(f"Geographic administrative hierarchy detected: {' -> '.join(hierarchy)}")

    return SpatialStructure(
        has_spatial_data=has_spatial,
        primary_granularity=primary_gran,
        hierarchy=hierarchy,
        location_column=primary_loc_col,
        latitude_column=lat_col,
        longitude_column=lon_col,
        unique_locations_count=unique_count,
        unique_locations_sample=unique_sample,
        coordinates_valid=coords_valid,
        evidence=evidence
    )
