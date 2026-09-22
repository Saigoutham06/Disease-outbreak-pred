"""About view: Project intent, architecture summary, and academic disclaimers."""

import streamlit as st
from ui.components import render_academic_disclaimer
from ui.theme import (
    COLOR_BG_PANEL,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_ACCENT
)


def render_about_view():
    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">About the Epidemiological Intelligence Console</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Academic research prototype combining machine learning, meteorological covariates, and dynamic dataset adaptation.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="console-panel">
            <h3 style="color: {COLOR_ACCENT}; font-size: 16px; margin-top: 0;">1. System Objective</h3>
            <p style="font-size: 13px; line-height: 1.6; color: {COLOR_TEXT_SECONDARY};">
                The Smart Disease Outbreak Prediction & Monitoring System (SMOP) is an academic predictive analytics prototype 
                engineered to monitor, profile, and predict regional disease outbreaks. Developed as a B.Tech Data Science project,
                it fuses historical disease case reporting with meteorological covariates (temperature, precipitation, humidity).
            </p>

            <h3 style="color: {COLOR_ACCENT}; font-size: 16px; margin-top: 20px;">2. V2 Dynamic Dataset Adaptation Engine</h3>
            <p style="font-size: 13px; line-height: 1.6; color: {COLOR_TEXT_SECONDARY};">
                V2 introduces a robust schema profiling, 8-tier deterministic semantic mapping, and unit normalization pipeline.
                Heterogeneous user CSV/XLSX datasets with arbitrary column names and units (e.g. °F vs °C, in vs mm) are safely mapped
                into canonical feature representations without guessing or LLM hallucinations, ensuring 100% train/inference parity.
            </p>

            <h3 style="color: {COLOR_ACCENT}; font-size: 16px; margin-top: 20px;">3. Architecture & Invariants</h3>
            <ul style="font-size: 13px; line-height: 1.6; color: {COLOR_TEXT_SECONDARY};">
                <li><strong>Dynamic Precedence:</strong> Valid user datasets strictly override baseline mock data.</li>
                <li><strong>Zero Fabrication:</strong> Missing target features fail with explicit diagnostics rather than silent mock fallback.</li>
                <li><strong>Source Immutability:</strong> Original user files remain untouched; all transformations produce derived in-memory representations.</li>
                <li><strong>Frontend Presentation Layer:</strong> Streamlit strictly consumes normalized gateway contracts from FastAPI without duplicating analytical or ML logic.</li>
            </ul>

            <h3 style="color: {COLOR_ACCENT}; font-size: 16px; margin-top: 20px;">4. Limitations & Scope</h3>
            <p style="font-size: 13px; line-height: 1.6; color: {COLOR_TEXT_SECONDARY};">
                This system is an academic simulation and research demonstration prototype. It does not provide medical diagnoses,
                clinical triage, or official public-health emergency alerts. Correlation between climatic variables and outbreak incidence
                does not establish clinical causation.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    render_academic_disclaimer()
