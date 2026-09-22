"""Design Doc V2 Reusable Intelligence Components."""

from typing import Optional
import streamlit as st
from ui.theme import (
    COLOR_BG_PRIMARY,
    COLOR_BG_WORKSPACE,
    COLOR_BG_PANEL,
    COLOR_BG_ELEVATED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_ACCENT,
    STATUS_HEALTHY,
    STATUS_WARNING,
    STATUS_ALERT,
    STATUS_INFO
)
from src.gateway.contracts import SourceType, DatasetContext


def render_top_status_bar(context: DatasetContext, model_name: str = "RandomForestRegressor", is_online: bool = True, mode: str = "direct"):
    """
    Renders persistent runtime telemetry bar matching Section 10 of Design Doc V2:
    SYSTEM OPERATIONAL | DATA SOURCE | MODEL | TIME SPAN | REFRESH
    """
    # System Status
    if mode == "http":
        sys_dot = STATUS_HEALTHY if is_online else STATUS_ALERT
        sys_text = "API GATEWAY ONLINE" if is_online else "API GATEWAY OFFLINE"
    else:
        sys_dot = COLOR_ACCENT
        sys_text = "IN-MEMORY ENGINE"

    # Source Status
    if context.fallback_used:
        src_dot = STATUS_WARNING
        src_label = f"FALLBACK ({context.dataset_name})"
    elif context.source_type == SourceType.USER_UPLOAD:
        src_dot = STATUS_HEALTHY
        src_label = f"DYNAMIC ({context.dataset_name})"
    else:
        src_dot = STATUS_INFO
        src_label = f"MOCK BASELINE ({context.dataset_name})"

    # Temporal span
    date_str = ""
    if context.date_range:
        date_str = f"{context.date_range.get('start', 'N/A')} → {context.date_range.get('end', 'N/A')}"
    else:
        date_str = f"{context.row_count} records"

    st.markdown(
        f"""
        <div style="
            background: {COLOR_BG_WORKSPACE};
            border-bottom: 1px solid {COLOR_BORDER};
            padding: 8px 16px;
            margin: -3.5rem -3.5rem 1.25rem -3.5rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 11px;
            letter-spacing: 0.02em;
        ">
            <div style="display: flex; align-items: center; gap: 16px;">
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: {sys_dot};"></span>
                    <span style="color: {COLOR_TEXT_SECONDARY}; font-weight: 600;">{sys_text}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px; border-left: 1px solid {COLOR_BORDER}; padding-left: 16px;">
                    <span style="color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">DATA SOURCE:</span>
                    <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: {src_dot};"></span>
                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{src_label}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 6px; border-left: 1px solid {COLOR_BORDER}; padding-left: 16px;">
                    <span style="color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">MODEL:</span>
                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{model_name}</span>
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 12px; color: {COLOR_TEXT_SECONDARY};">
                <span>⏱ {date_str}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_primary_outbreak_signal(kpis, context: DatasetContext, model_name: str):
    """
    Renders the Primary Outbreak Signal Anchor matching Section 13 of Design Doc V2.
    Serves as the high-signal analytical anchor of the Overview console.
    """
    peak_date = kpis.peak_date or "N/A"
    peak_loc = kpis.peak_location or "Monitored Region"
    
    st.markdown(
        f"""
        <div class="outbreak-signal-anchor">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px;">
                <div>
                    <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: {COLOR_ACCENT};">
                        Primary Outbreak Signal
                    </div>
                    <div style="font-size: 20px; font-weight: 700; color: {COLOR_TEXT_PRIMARY}; margin-top: 2px;">
                        Regional Epidemiological Intelligence
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 11px; color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">Observation Window</div>
                    <div style="font-size: 13px; font-weight: 600; color: {COLOR_TEXT_SECONDARY};">{kpis.time_span_days} Reporting Days ({kpis.locations_count} Districts)</div>
                </div>
            </div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 14px; border-top: 1px solid {COLOR_BORDER}; padding-top: 14px;">
                <div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">Cumulative Cases</div>
                    <div style="font-size: 32px; font-weight: 800; color: {COLOR_TEXT_PRIMARY}; line-height: 1.1;">{kpis.total_cases:,}</div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_SECONDARY}; margin-top: 4px;">Historical Total</div>
                </div>
                <div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">Mean Daily Incidence</div>
                    <div style="font-size: 32px; font-weight: 800; color: {COLOR_ACCENT}; line-height: 1.1;">{kpis.average_cases:.1f}</div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_SECONDARY}; margin-top: 4px;">Cases / Reporting Day</div>
                </div>
                <div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">Peak Single-Day Count</div>
                    <div style="font-size: 32px; font-weight: 800; color: {STATUS_WARNING}; line-height: 1.1;">{kpis.max_cases_single_day}</div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_SECONDARY}; margin-top: 4px;">{peak_loc} on {peak_date}</div>
                </div>
                <div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_MUTED}; text-transform: uppercase;">Environmental Covariates</div>
                    <div style="font-size: 18px; font-weight: 700; color: {COLOR_TEXT_PRIMARY}; margin-top: 4px;">
                        {kpis.average_temperature:.1f}°C &nbsp;|&nbsp; {kpis.average_rainfall:.1f} mm
                    </div>
                    <div style="font-size: 11px; color: {COLOR_TEXT_SECONDARY}; margin-top: 4px;">Avg Humidity: {kpis.average_humidity:.1f}%</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_source_badge(context: DatasetContext):
    """Renders compact status badge for sidebar and page headers."""
    if context.fallback_used:
        st.markdown(
            f"""<div class="badge-fallback">▲ FALLBACK MODE: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )
    elif context.source_type == SourceType.USER_UPLOAD:
        st.markdown(
            f"""<div class="badge-dynamic">● DYNAMIC DATA: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""<div class="badge-mock">● MOCK BASELINE: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )


def render_risk_badge(risk_category: str) -> str:
    """Renders multi-channel semantic risk badge pairing color, icon, and explicit text."""
    risk_upper = str(risk_category).upper()
    if risk_upper == "LOW":
        bg, text, icon = "rgba(84, 230, 193, 0.14)", STATUS_HEALTHY, "🟢"
    elif risk_upper == "MODERATE":
        bg, text, icon = "rgba(244, 185, 66, 0.14)", STATUS_WARNING, "🟡"
    elif risk_upper in ["HIGH", "SEVERE"]:
        bg, text, icon = "rgba(255, 94, 91, 0.14)", STATUS_ALERT, "🔴"
    else:
        bg, text, icon = "rgba(100, 115, 129, 0.14)", COLOR_TEXT_MUTED, "⚪"

    return f"""
    <span style="
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: {bg};
        color: {text};
        border: 1px solid {text}40;
        padding: 5px 12px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 12px;
        letter-spacing: 0.06em;
    ">
        {icon} {risk_upper} RISK
    </span>
    """


def render_metric_cell(label: str, value: str, subtext: Optional[str] = None):
    """Renders clean metric cell inside a structured panel."""
    sub_html = f"<div class='console-metric-subtext'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="console-metric-cell">
            <div class="console-metric-label">{label}</div>
            <div class="console-metric-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_error_state(title: str, message: str, details: Optional[str] = None):
    """Renders accessible error boundary card in dark workspace palette."""
    details_html = f"<div style='margin-top: 10px; font-size: 11px; color: {STATUS_ALERT}; font-family: monospace;'>{details}</div>" if details else ""
    st.markdown(
        f"""
        <div style="
            background: #1F1316;
            border: 1px solid rgba(255, 94, 91, 0.3);
            border-left: 4px solid {STATUS_ALERT};
            border-radius: 6px;
            padding: 18px 22px;
            margin: 16px 0;
            color: {COLOR_TEXT_PRIMARY};
        ">
            <div style="font-size: 15px; font-weight: 700; color: {STATUS_ALERT}; display: flex; align-items: center; gap: 8px;">
                <span>⚠️</span> <span>{title}</span>
            </div>
            <div style="margin-top: 6px; font-size: 13px; line-height: 1.5; color: {COLOR_TEXT_SECONDARY};">
                {message}
            </div>
            {details_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_empty_state(title: str, message: str):
    """Renders clear empty state card when records are missing."""
    st.markdown(
        f"""
        <div style="
            background: {COLOR_BG_PANEL};
            border: 1px dashed {COLOR_BORDER};
            border-radius: 6px;
            padding: 24px 20px;
            margin: 16px 0;
            text-align: center;
        ">
            <div style="font-size: 20px; margin-bottom: 6px;">📋</div>
            <div style="font-size: 14px; font-weight: 600; color: {COLOR_TEXT_PRIMARY};">{title}</div>
            <div style="margin-top: 4px; font-size: 12px; color: {COLOR_TEXT_MUTED};">{message}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_academic_disclaimer():
    """Renders mission-control prototype disclaimer footer."""
    st.markdown(
        f"""
        <div class="console-disclaimer">
            <strong>Academic Intelligence Prototype Notice:</strong> Developed strictly for academic and epidemiologic research demonstration purposes. 
            This system is <u>not</u> an official clinical diagnostic tool or public-health warning alert. Historical signals and predictive estimates are served for exploratory modeling.
        </div>
        """,
        unsafe_allow_html=True
    )
