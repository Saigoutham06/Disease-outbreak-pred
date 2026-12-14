"""Multi-format Surveillance Export Engine for SMOP V5."""

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from src.gateway.contracts import DatasetContext, AnalysisResponse, ModelInfoResponse
from src.v5.pathogen import PathogenIntelligenceResponse


class SurveillanceExportEngine:
    """
    Generates presentation-ready epidemiological bulletins (printable HTML/PDF),
    clean CSV data exports, and machine-readable surveillance JSON.
    """

    @staticmethod
    def generate_bulletin_html(
        context: DatasetContext,
        analysis: AnalysisResponse,
        model_info: ModelInfoResponse,
        pathogen_intel: Optional[PathogenIntelligenceResponse] = None
    ) -> str:
        kpis = analysis.kpis
        locs = analysis.location_summaries[:8]
        now_str = datetime.now(timezone.utc).strftime("%B %d, %Y - %H:%M UTC")

        # Alert banner color
        anomaly = pathogen_intel.anomaly_detected if pathogen_intel else False
        alert_bg = "#dc2626" if anomaly else ("#d97706" if (pathogen_intel and pathogen_intel.empirical_rt > 1.0) else "#059669")
        alert_title = pathogen_intel.alert_title if pathogen_intel else "Standard Surveillance Monitoring"
        alert_msg = pathogen_intel.alert_message if pathogen_intel else "Outbreak monitoring operating within expected parameters."

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>SMOP Epidemiological Surveillance Bulletin - {context.dataset_name}</title>
<style>
  @page {{ size: A4; margin: 15mm; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 20px;
    font-size: 11pt;
    line-height: 1.4;
  }}
  .header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 12px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .header h1 {{ margin: 0; font-size: 20pt; font-weight: 800; letter-spacing: -0.5px; color: #0284c7; }}
  .header .sub {{ font-size: 10pt; color: #64748b; margin-top: 4px; }}
  .header .meta {{ font-size: 9pt; text-align: right; color: #475569; }}
  .alert-banner {{
    background-color: {alert_bg};
    color: #ffffff;
    padding: 12px 16px;
    border-radius: 6px;
    margin-bottom: 20px;
  }}
  .alert-banner h3 {{ margin: 0 0 4px 0; font-size: 12pt; text-transform: uppercase; letter-spacing: 0.5px; }}
  .alert-banner p {{ margin: 0; font-size: 10pt; opacity: 0.95; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 20px; }}
  .metric-card {{
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 12px;
    background: #f8fafc;
  }}
  .metric-card .label {{ font-size: 8pt; text-transform: uppercase; color: #64748b; font-weight: 600; margin-bottom: 4px; }}
  .metric-card .val {{ font-size: 18pt; font-weight: 800; color: #0f172a; }}
  .metric-card .desc {{ font-size: 8pt; color: #94a3b8; margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 9.5pt; }}
  th {{ background: #f1f5f9; text-align: left; padding: 8px 10px; border-bottom: 2px solid #cbd5e1; font-weight: 700; color: #334155; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid #e2e8f0; }}
  .section-title {{ font-size: 13pt; font-weight: 700; margin: 24px 0 8px 0; border-left: 4px solid #0284c7; padding-left: 8px; }}
  .footer {{ margin-top: 30px; padding-top: 12px; border-top: 1px solid #cbd5e1; font-size: 8pt; color: #94a3b8; text-align: center; }}
  @media print {{
    body {{ padding: 0; }}
    .no-print {{ display: none; }}
  }}
</style>
</head>
<body>

<div class="header">
  <div>
    <h1>EPIDEMIOLOGICAL SURVEILLANCE BULLETIN</h1>
    <div class="sub">Smart Disease Outbreak Prediction & Monitoring System (SMOP V5)</div>
  </div>
  <div class="meta">
    <div><strong>Dataset:</strong> {context.dataset_name}</div>
    <div><strong>Generated:</strong> {now_str}</div>
    <div><strong>Source:</strong> {context.source_label}</div>
  </div>
</div>

<div class="alert-banner">
  <h3>{alert_title}</h3>
  <p>{alert_msg}</p>
</div>

<div class="grid">
  <div class="metric-card">
    <div class="label">Total Cumulative Cases</div>
    <div class="val">{kpis.total_cases:,}</div>
    <div class="desc">Reported observations</div>
  </div>
  <div class="metric-card">
    <div class="label">Peak Single-Day Count</div>
    <div class="val">{kpis.max_cases_single_day:,}</div>
    <div class="desc">{kpis.peak_location or "District maximum"}</div>
  </div>
  <div class="metric-card">
    <div class="label">Average Temperature</div>
    <div class="val">{kpis.average_temperature:.1f} °C</div>
    <div class="desc">Mean environmental reading</div>
  </div>
  <div class="metric-card">
    <div class="label">Monitored Districts</div>
    <div class="val">{kpis.locations_count}</div>
    <div class="desc">Covering {kpis.time_span_days} days</div>
  </div>
</div>

<div class="section-title">Etiological Profile & Empirical Transmission Metrics</div>
<table>
  <tr>
    <th>Identified Pathogen</th>
    <th>Biological Family</th>
    <th>Transmission Vector</th>
    <th>Empirical Rt</th>
    <th>Baseline R0</th>
  </tr>
  <tr>
    <td><strong>{pathogen_intel.pathogen.get('name', 'Novel Pathogen') if pathogen_intel else 'Standard Pathogen'}</strong></td>
    <td>{pathogen_intel.pathogen.get('family', 'N/A') if pathogen_intel else 'N/A'}</td>
    <td>{pathogen_intel.pathogen.get('primary_vector', 'N/A') if pathogen_intel else 'N/A'}</td>
    <td><strong style="color: {'#dc2626' if anomaly else '#0284c7'};">{pathogen_intel.empirical_rt if pathogen_intel else 1.0}</strong></td>
    <td>{pathogen_intel.pathogen.get('baseline_r0', {}).get('min', 1.0)} - {pathogen_intel.pathogen.get('baseline_r0', {}).get('max', 2.5) if pathogen_intel else 2.5}</td>
  </tr>
</table>

<div class="section-title">Champion Predictive Model Performance</div>
<div class="grid" style="grid-template-columns: repeat(3, 1fr);">
  <div class="metric-card">
    <div class="label">Deployed Algorithm</div>
    <div class="val" style="font-size: 14pt; color: #0284c7;">{model_info.best_algorithm}</div>
    <div class="desc">Selected via holdout competition</div>
  </div>
  <div class="metric-card">
    <div class="label">Holdout Test RMSE</div>
    <div class="val">{model_info.test_metrics.get('rmse', 0.0):.3f}</div>
    <div class="desc">Root Mean Squared Error</div>
  </div>
  <div class="metric-card">
    <div class="label">Test R² (Variance Explained)</div>
    <div class="val">{model_info.test_metrics.get('r2', 0.0):.4f}</div>
    <div class="desc">Out-of-sample goodness-of-fit</div>
  </div>
</div>

<div class="section-title">Priority District Surveillance Ranking</div>
<table>
  <thead>
    <tr>
      <th>Rank</th>
      <th>District / Region</th>
      <th>Total Caseload</th>
      <th>Daily Average</th>
      <th>Historical Peak</th>
      <th>Risk Classification</th>
    </tr>
  </thead>
  <tbody>
"""
        for i, loc in enumerate(locs, 1):
            risk_badge = "HIGH" if loc.total_cases > kpis.total_cases / max(1, len(locs)) * 1.5 else "MODERATE"
            badge_color = "#dc2626" if risk_badge == "HIGH" else "#d97706"
            html += f"""
    <tr>
      <td>#{i}</td>
      <td><strong>{loc.location}</strong></td>
      <td>{loc.total_cases:,}</td>
      <td>{loc.average_cases:.1f}</td>
      <td>{loc.peak_cases:,}</td>
      <td><span style="color: {badge_color}; font-weight: bold;">{risk_badge}</span></td>
    </tr>"""

        html += f"""
  </tbody>
</table>

<div class="footer">
  SMOP Academic Surveillance Protocol • Confidential District Summary • Academic Prototype Evaluation Only (Not for Medical Diagnosis)
</div>

</body>
</html>
"""
        return html

    @staticmethod
    def generate_surveillance_csv(analysis: AnalysisResponse) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["date", "location", "cases", "temperature", "rainfall", "humidity"])
        for pt in analysis.time_series:
            writer.writerow([
                pt.date,
                pt.location or "Default District",
                pt.cases,
                pt.temperature if pt.temperature is not None else "",
                pt.rainfall if pt.rainfall is not None else "",
                pt.humidity if pt.humidity is not None else ""
            ])
        return output.getvalue()

    @staticmethod
    def generate_surveillance_json(
        context: DatasetContext,
        analysis: AnalysisResponse,
        model_info: ModelInfoResponse,
        pathogen_intel: Optional[PathogenIntelligenceResponse] = None
    ) -> Dict[str, Any]:
        return {
            "metadata": {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "dataset_name": context.dataset_name,
                "source_type": context.source_type,
                "row_count": context.row_count,
                "column_count": context.column_count
            },
            "kpis": analysis.kpis.model_dump(),
            "pathogen_intelligence": pathogen_intel.model_dump() if pathogen_intel else None,
            "model": {
                "best_algorithm": model_info.best_algorithm,
                "test_metrics": model_info.test_metrics,
                "risk_thresholds": model_info.risk_thresholds
            },
            "district_rankings": [loc.model_dump() for loc in analysis.location_summaries],
            "environmental_correlations": [c.model_dump() for c in analysis.environmental_correlations]
        }
