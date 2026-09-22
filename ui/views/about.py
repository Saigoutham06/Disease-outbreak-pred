"""About view: Project scope, architecture summary, and academic disclaimers."""

import streamlit as st
from ui.components import render_academic_disclaimer
from ui.theme import COLOR_ANALYTICS_BLUE, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT


def render_about_view():
    st.title("About Smart Disease Outbreak Prediction")
    st.markdown("Academic predictive analytics prototype combining epidemiology indicators, climatic features, and machine learning.")

    st.markdown(
        """
        ### 1. Project Intent
        The Smart Disease Outbreak Prediction & Monitoring System is an academic research and demonstration prototype developed as a B.Tech Data Science project. 
        It integrates historical disease case occurrence, meteorologic variables (temperature, precipitation, relative humidity), and spatial attributes to:
        - Ingest and validate heterogeneous tabular datasets (.csv, .xlsx).
        - Explore chronological disease incidence trends and environmental correlations.
        - Train and compare regression models (Linear Regression vs Random Forest Regressor).
        - Serve model inference and risk tier classifications through a dynamic API gateway.
        - Present analytical findings via an Aeon-inspired, high-contrast user interface.

        ### 2. Architecture & Design Principles
        - **Dynamic Data First:** When a user uploads a valid dataset, the system routes data strictly through the dynamic pipeline. Mock fixtures are isolated and never override user data.
        - **Aeon-Inspired Design:** Employs high-contrast typography, deep navy and ink backgrounds, generous whitespace, and a restrained lime accent (`#A0E312`) for focused analytical readability.
        - **Zero Production Fabrication:** Every displayed KPI, chart curve, and model evaluation metric is computed directly from the active runtime dataset.

        ### 3. Limitations & Academic Disclaimer
        - **Not a Diagnostic Tool:** This software is not intended for medical diagnosis, clinical prognosis, or public health policymaking.
        - **Correlation != Causation:** Observed associations between meteorological variables and disease incidence do not constitute clinical or epidemiological causation.
        - **Data Quality Dependency:** Model performance is fundamentally bounded by the accuracy, geographic resolution, and completeness of the ingested historical records.
        """
    )

    render_academic_disclaimer()
