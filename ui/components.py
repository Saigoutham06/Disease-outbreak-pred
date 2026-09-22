"""Reusable UI components implementing the Aeon-inspired design system."""

from typing import Optional
import streamlit as st
from ui.theme import (
    COLOR_INK_BLACK,
    COLOR_DEEP_NAVY,
    COLOR_LIME_ACCENT,
    COLOR_ANALYTICS_BLUE,
    COLOR_SOFT_BLUE,
    STATUS_LOW,
    STATUS_CAUTION,
    STATUS_ALERT,
    STATUS_NEUTRAL
)
from src.gateway.contracts import SourceType, DatasetContext


def render_source_badge(context: DatasetContext):
    """Renders high-visibility badge indicating whether active data is dynamic, mock, or fallback."""
    if context.fallback_used:
        st.markdown(
            f"""<div class="source-badge-fallback">⚠️ FALLBACK MODE: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )
    elif context.source_type == SourceType.USER_UPLOAD:
        st.markdown(
            f"""<div class="source-badge-dynamic">🟢 DYNAMIC DATA: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"""<div class="source-badge-mock">🔷 MOCK BASELINE: {context.dataset_name}</div>""",
            unsafe_allow_html=True
        )


def render_hero_banner(title: str, subtitle: str, highlight: Optional[str] = None):
    """Renders wide dark navy / ink hero banner with lime accent border."""
    hl_html = f"<div style='margin-top: 10px;'><span style='color: {COLOR_LIME_ACCENT}; font-weight: 700; font-size: 13px;'>{highlight}</span></div>" if highlight else ""
    st.markdown(
        f"""
        <div class="smop-hero-banner">
            <div class="smop-hero-title">{title}</div>
            <div class="smop-hero-subtitle">{subtitle}</div>
            {hl_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_metric_card(label: str, value: str, subtext: Optional[str] = None):
    """Renders clean metric card with crisp typography."""
    sub_html = f"<div class='smop-kpi-subtext'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="smop-kpi-card">
            <div class="smop-kpi-label">{label}</div>
            <div class="smop-kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_risk_badge(risk_category: str):
    """Renders accessible semantic risk badge pairing color with explicit text label and symbol."""
    risk_upper = risk_category.upper()
    if risk_upper == "LOW":
        bg, text, border, icon = "#E6F4EA", STATUS_LOW, "#A8DAB5", "🟢"
    elif risk_upper == "MODERATE":
        bg, text, border, icon = "#FEF7E0", STATUS_CAUTION, "#FCE293", "🟡"
    elif risk_upper == "HIGH":
        bg, text, border, icon = "#FCE8E6", STATUS_ALERT, "#F5C2C7", "🔴"
    else:
        bg, text, border, icon = "#F1F3F4", STATUS_NEUTRAL, "#DADCE0", "⚪"

    return f"""
    <span style="
        display: inline-block;
        background-color: {bg};
        color: {text};
        border: 1px solid {border};
        padding: 6px 14px;
        border-radius: 20px;
        font-weight: 800;
        font-size: 14px;
        letter-spacing: 0.04em;
    ">
        {icon} {risk_upper} RISK
    </span>
    """


def render_academic_disclaimer():
    """Renders mandatory academic disclaimer required by PRD and rules."""
    st.markdown(
        """
        <div class="smop-disclaimer">
            <strong>Academic Prototype Notice:</strong> This application is developed strictly as an academic predictive analytics prototype for demonstration and educational purposes. It is <u>not</u> an official medical diagnostic system, clinical tool, or public-health warning alert. Historical observations and model predictions are presented for exploration and research only.
        </div>
        """,
        unsafe_allow_html=True
    )
