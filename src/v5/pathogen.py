"""Etiological & Pathogen Surveillance Intelligence (EPSI) Engine for SMOP V5."""

import json
import logging
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from pydantic import BaseModel

logger = logging.getLogger("smop.v5.pathogen")

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
PATHOGEN_REGISTRY_PATH = DATA_DIR / "pathogen_registry.json"


class PathogenProfile(BaseModel):
    id: str
    name: str
    family: str
    class_: str
    primary_vector: str
    transmission_mode: str
    incubation_days: Dict[str, Any]
    serial_interval_days: float
    baseline_r0: Dict[str, float]
    secondary_attack_rate_pct: float
    case_fatality_rate_pct: float
    morphology: Dict[str, Any]
    surveillance_indicators: List[str]


class PathogenIntelligenceResponse(BaseModel):
    pathogen: Dict[str, Any]
    empirical_rt: float
    growth_rate_per_day: float
    doubling_time_days: Optional[float]
    anomaly_detected: bool
    anomaly_severity: str  # "NORMAL", "MODERATE", "CRITICAL"
    alert_title: str
    alert_message: str
    epidemiological_summary: str


class PathogenRegistry:
    _registry: Optional[List[Dict[str, Any]]] = None

    @classmethod
    def load(cls) -> List[Dict[str, Any]]:
        if cls._registry is None:
            if not PATHOGEN_REGISTRY_PATH.exists():
                logger.warning(f"Pathogen registry not found at {PATHOGEN_REGISTRY_PATH}.")
                return []
            with open(PATHOGEN_REGISTRY_PATH, "r", encoding="utf-8") as f:
                cls._registry = json.load(f)
        return cls._registry

    @classmethod
    def find_by_query(cls, query: str) -> Dict[str, Any]:
        records = cls.load()
        if not records:
            return cls._default_profile()

        q = query.lower()
        # Exact id match
        for r in records:
            if r["id"] in q or r["name"].lower() in q:
                return r

        # Keyword heuristics
        if "dengue" in q or "denv" in q:
            return next((r for r in records if r["id"] == "dengue"), records[0])
        if "malaria" in q or "plasmod" in q:
            return next((r for r in records if r["id"] == "malaria"), records[0])
        if "covid" in q or "sars" in q or "corona" in q:
            return next((r for r in records if r["id"] == "covid19"), records[0])
        if "cholera" in q or "vibrio" in q:
            return next((r for r in records if r["id"] == "cholera"), records[0])
        if "flu" in q or "influenza" in q or "h1n1" in q:
            return next((r for r in records if r["id"] == "influenza_a"), records[0])
        if "nipah" in q or "niv" in q:
            return next((r for r in records if r["id"] == "nipah"), records[0])
        if "chikungunya" in q or "chik" in q:
            return next((r for r in records if r["id"] == "chikungunya"), records[0])

        # Default fallback: Novel Pathogen X
        return next((r for r in records if r["id"] == "novel_pathogen_x"), records[0])

    @classmethod
    def _default_profile(cls) -> Dict[str, Any]:
        return {
            "id": "novel_pathogen_x",
            "name": "Novel Pathogen X (Unclassified Outbreak)",
            "family": "Unclassified Emergent",
            "class": "Emergent Pathogen",
            "primary_vector": "Suspected respiratory / zoonotic spillover",
            "transmission_mode": "Aerosol droplet / Close contact",
            "incubation_days": {"min": 2, "typical": 6, "max": 14},
            "serial_interval_days": 7.0,
            "baseline_r0": {"min": 1.5, "max": 3.0},
            "secondary_attack_rate_pct": 25.0,
            "case_fatality_rate_pct": 5.0,
            "morphology": {"shape": "spherical", "envelope": True, "diameter_nm": 90},
            "surveillance_indicators": ["Acute unseasonal clustering", "Standard diagnostic negativity"]
        }


class PathogenIntelligenceEngine:
    """
    Computes empirical reproduction metrics from surveillance timeseries
    and compares against biological baseline parameters to detect anomalous surges.
    """

    @staticmethod
    def _parse_iso_date(value: Any) -> Optional[datetime]:
        if not value:
            return None
        try:
            return datetime.fromisoformat(str(value)[:10])
        except ValueError:
            return None

    @staticmethod
    def analyze(
        dataset_name: str,
        time_series: List[Dict[str, Any]],
        pathogen_id: Optional[str] = None
    ) -> PathogenIntelligenceResponse:
        lookup_key = pathogen_id.strip() if pathogen_id and pathogen_id.strip() else dataset_name
        pathogen_dict = PathogenRegistry.find_by_query(lookup_key)
        serial_interval = pathogen_dict.get("serial_interval_days", 7.0)
        baseline_r0_max = pathogen_dict.get("baseline_r0", {}).get("max", 2.5)
        baseline_r0_min = pathogen_dict.get("baseline_r0", {}).get("min", 1.2)

        # Compute empirical growth rate from chronological timeseries
        if not time_series or len(time_series) < 2:
            empirical_rt = 1.0
            growth_rate = 0.0
            doubling_time = None
        else:
            # Sort chronologically
            sorted_pts = sorted(time_series, key=lambda x: str(x.get("date", "")))
            
            # Use last window (up to 14 points or half of series)
            window_size = min(len(sorted_pts) // 2 if len(sorted_pts) >= 4 else 1, 14)
            recent_chunk = sorted_pts[-window_size:]
            prior_chunk = sorted_pts[-(2 * window_size):-window_size] if len(sorted_pts) >= 2 * window_size else sorted_pts[:window_size]

            recent_cases = sum(p.get("cases", 0) for p in recent_chunk) / max(1, len(recent_chunk))
            prior_cases = sum(p.get("cases", 0) for p in prior_chunk) / max(1, len(prior_chunk))

            recent_dates = [d for d in (PathogenIntelligenceEngine._parse_iso_date(p.get("date")) for p in recent_chunk) if d is not None]
            prior_dates = [d for d in (PathogenIntelligenceEngine._parse_iso_date(p.get("date")) for p in prior_chunk) if d is not None]

            if len(recent_dates) == len(recent_chunk) and len(prior_dates) == len(prior_chunk) and recent_dates and prior_dates:
                recent_mid_ts = sum(d.timestamp() for d in recent_dates) / len(recent_dates)
                prior_mid_ts = sum(d.timestamp() for d in prior_dates) / len(prior_dates)
                delta_t = max(1.0, (recent_mid_ts - prior_mid_ts) / 86400.0)
            else:
                delta_t = float(max(1, window_size))

            # Growth rate per day: r = (ln(C_t + 1) - ln(C_0 + 1)) / delta_t
            growth_rate = (math.log(recent_cases + 1.0) - math.log(prior_cases + 1.0)) / delta_t
            
            # Effective reproduction number: Rt = 1 + r * Tc
            empirical_rt = max(0.1, round(1.0 + growth_rate * serial_interval, 2))

            if growth_rate > 0.001:
                doubling_time = round(math.log(2.0) / growth_rate, 1)
            else:
                doubling_time = None

        # Anomaly determination
        anomaly_detected = False
        anomaly_severity = "NORMAL"
        alert_title = "Transmission Rates Within Expected Biological Bounds"
        alert_message = (
            f"Observed Rt of {empirical_rt} is consistent with expected historical baseline for "
            f"{pathogen_dict['name']} (R0: {baseline_r0_min}–{baseline_r0_max})."
        )

        if empirical_rt > (baseline_r0_max * 1.2):
            anomaly_detected = True
            anomaly_severity = "CRITICAL"
            alert_title = "ANOMALOUS TRANSMISSION ACCELERATION DETECTED"
            alert_message = (
                f"Empirical growth indicates an active reproduction number Rt = {empirical_rt:.2f}, "
                f"which exceeds the biological upper bound (R0 max = {baseline_r0_max}) for {pathogen_dict['name']} by over 20%. "
                f"Investigate potential strain drift, super-spreading clusters, or reporting backlog."
            )
        elif empirical_rt > 1.05:
            anomaly_severity = "MODERATE"
            alert_title = "Active Transmission Expansion"
            alert_message = (
                f"Epidemic is actively expanding with Rt = {empirical_rt:.2f} (> 1.0). "
                f"Doubling time estimated at {doubling_time} days." if doubling_time else f"Active expansion with Rt = {empirical_rt:.2f}."
            )
        elif empirical_rt < 0.95:
            alert_title = "Transmission Decelerating"
            alert_message = f"Outbreak curve is contracting with sub-threshold reproduction number Rt = {empirical_rt:.2f} (< 1.0)."

        epidemiological_summary = (
            f"{pathogen_dict['name']} ({pathogen_dict['family']}): Transmitted via {pathogen_dict['primary_vector']}. "
            f"Typical incubation is {pathogen_dict['incubation_days']['typical']} days. "
            f"Secondary attack rate estimated at {pathogen_dict['secondary_attack_rate_pct']}%."
        )

        return PathogenIntelligenceResponse(
            pathogen=pathogen_dict,
            empirical_rt=empirical_rt,
            growth_rate_per_day=round(growth_rate, 4),
            doubling_time_days=doubling_time,
            anomaly_detected=anomaly_detected,
            anomaly_severity=anomaly_severity,
            alert_title=alert_title,
            alert_message=alert_message,
            epidemiological_summary=epidemiological_summary
        )
