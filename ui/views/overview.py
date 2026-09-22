"""Overview view: Executive analytics snapshot, KPIs, trend chart, and geographic preview."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from ui.client import ui_client
from ui.components import (
    render_hero_banner,
    render_metric_card,
    render_source_badge,
    render_empty_state,
    render_academic_disclaimer
)
from ui.theme import (
    COLOR_INK_BLACK,
    COLOR_DEEP_NAVY,
    COLOR_ANALYTICS_BLUE,
    COLOR_SOFT_BLUE,
    COLOR_LIME_ACCENT
)


def render_overview_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context
    kpis = analysis.kpis

    # Top Source Badge & Header
    col_t1, col_t2 = st.columns([3, 1])
    with col_t1:
        st.caption(f"Active Provider: {ctx.source_label}")
    with col_t2:
        render_source_badge(ctx)

    render_hero_banner(
        title="Disease Surveillance & Outbreak Outlook",
        subtitle=f"Monitoring {kpis.locations_count} locations across a {kpis.time_span_days}-day temporal window. Dynamic analytical insights powered by scikit-learn.",
        highlight=f"Peak: {kpis.max_cases_single_day} cases on {kpis.peak_date or 'N/A'} in {kpis.peak_location or 'N/A'}"
    )

    # KPI Cards Row
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        render_metric_card("Total Observed Cases", f"{kpis.total_cases:,}", "Historical observation total")
    with kpi_col2:
        render_metric_card("Daily Case Average", f"{kpis.average_cases:.1f}", "Mean cases per reporting day")
    with kpi_col3:
        render_metric_card("Mean Temperature", f"{kpis.average_temperature:.1f} °C", f"Rainfall: {kpis.average_rainfall:.1f} mm")
    with kpi_col4:
        render_metric_card("Locations Monitored", f"{kpis.locations_count}", f"Mean Humidity: {kpis.average_humidity:.1f}%")

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # Primary Time Series Chart
    st.subheader("Disease Occurrence Trend Over Time")
    if analysis.time_series and len(analysis.time_series) > 0:
        ts_df = pd.DataFrame([p.model_dump() for p in analysis.time_series])
        ts_df["date"] = pd.to_datetime(ts_df["date"])

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=ts_df["date"],
            y=ts_df["cases"],
            mode="lines+markers",
            name="Disease Cases",
            line=dict(color=COLOR_ANALYTICS_BLUE, width=3),
            marker=dict(size=5, color=COLOR_DEEP_NAVY)
        ))

        fig.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=30, b=20),
            height=340,
            xaxis=dict(title="Observation Date", showgrid=True, gridcolor="#E2E8F0"),
            yaxis=dict(title="Total Disease Cases", showgrid=True, gridcolor="#E2E8F0"),
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        render_empty_state("No Time Series Observations", "The active dataset contains zero chronological case records.")

    # Location Breakdown & Correlation Summary
    col_l1, col_l2 = st.columns([1, 1])
    with col_l1:
        st.subheader("Regional Case Distribution")
        if analysis.location_summaries and len(analysis.location_summaries) > 0:
            loc_df = pd.DataFrame([l.model_dump() for l in analysis.location_summaries])
            bar_fig = px.bar(
                loc_df,
                x="location",
                y="total_cases",
                color="total_cases",
                color_continuous_scale=[[0, COLOR_SOFT_BLUE], [1, COLOR_DEEP_NAVY]],
                labels={"location": "Location", "total_cases": "Total Cases"}
            )
            bar_fig.update_layout(
                template="plotly_white",
                height=280,
                margin=dict(l=10, r=10, t=10, b=10),
                coloraxis_showscale=False
            )
            st.plotly_chart(bar_fig, use_container_width=True)
        else:
            render_empty_state("No Regional Locations", "No administrative location records available.")

    with col_l2:
        st.subheader("Environmental Association")
        if analysis.environmental_correlations and len(analysis.environmental_correlations) > 0:
            corr_df = pd.DataFrame([c.model_dump() for c in analysis.environmental_correlations])
            corr_df["variable"] = corr_df["variable"].str.title()
            corr_fig = px.bar(
                corr_df,
                x="correlation_with_cases",
                y="variable",
                orientation="h",
                color="correlation_with_cases",
                color_continuous_scale=[[0, "#E2E8F0"], [1, COLOR_LIME_ACCENT]],
                labels={"correlation_with_cases": "Pearson Correlation (r)", "variable": "Factor"}
            )
            corr_fig.update_layout(
                template="plotly_white",
                height=280,
                margin=dict(l=10, r=10, t=10, b=10),
                coloraxis_showscale=False,
                xaxis=dict(range=[-1, 1])
            )
            st.plotly_chart(corr_fig, use_container_width=True)
        else:
            render_empty_state("No Environmental Covariates", "No meteorological correlation metrics available.")

    render_academic_disclaimer()
