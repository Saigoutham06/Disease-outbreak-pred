"""Trends view: Temporal disease patterns, environmental interactions, and correlation analysis."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from ui.client import ui_client
from ui.components import render_source_badge, render_empty_state, render_academic_disclaimer
from ui.theme import COLOR_ANALYTICS_BLUE, COLOR_DEEP_NAVY, COLOR_SOFT_BLUE, COLOR_LIME_ACCENT


def render_trends_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("Temporal & Environmental Trends")
    with col_h2:
        render_source_badge(ctx)

    st.markdown("Explore chronological disease evolution alongside climatic and environmental factors.")

    if not analysis.time_series or len(analysis.time_series) == 0:
        render_empty_state("No Time Series Data", "No chronological disease records found in the active dataset.")
        render_academic_disclaimer()
        return

    ts_df = pd.DataFrame([p.model_dump() for p in analysis.time_series])
    ts_df["date"] = pd.to_datetime(ts_df["date"])

    # Detect dynamically available environmental variables
    candidate_env = ["rainfall", "temperature", "humidity"]
    available_env = [c for c in candidate_env if c in ts_df.columns and ts_df[c].notna().any()]

    if available_env:
        col_c1, col_c2 = st.columns([2, 2])
        with col_c1:
            env_metric = st.selectbox(
                "Overlay Environmental Variable",
                options=available_env,
                format_func=lambda x: {"rainfall": "Rainfall (mm)", "temperature": "Temperature (°C)", "humidity": "Relative Humidity (%)"}.get(x, x.title())
            )
        with col_c2:
            chart_mode = st.radio("Display Mode", ["Dual Axis (Cases + Environment)", "Cases Only"], horizontal=True)
    else:
        env_metric = None
        chart_mode = "Cases Only"
        st.info("No meteorological covariates present in the active dataset. Displaying case counts only.")

    fig = go.Figure()

    # Primary Trace: Cases
    fig.add_trace(go.Scatter(
        x=ts_df["date"],
        y=ts_df["cases"],
        name="Disease Cases",
        mode="lines+markers",
        line=dict(color=COLOR_ANALYTICS_BLUE, width=3),
        yaxis="y1"
    ))

    # Secondary Trace: Environmental factor
    if chart_mode.startswith("Dual") and env_metric and env_metric in ts_df.columns:
        env_colors = {"rainfall": "#0284C7", "temperature": "#EA580C", "humidity": "#16A34A"}
        fig.add_trace(go.Scatter(
            x=ts_df["date"],
            y=ts_df[env_metric],
            name=env_metric.title(),
            mode="lines",
            line=dict(color=env_colors.get(env_metric, COLOR_SOFT_BLUE), width=2, dash="dot"),
            yaxis="y2"
        ))

    fig.update_layout(
        template="plotly_white",
        height=400,
        margin=dict(l=20, r=20, t=30, b=20),
        xaxis=dict(title="Observation Date", showgrid=True, gridcolor="#E2E8F0"),
        yaxis=dict(title="Disease Cases", showgrid=True, gridcolor="#E2E8F0"),
        yaxis2=dict(
            title=f"{env_metric.title()} Value" if env_metric else "",
            overlaying="y",
            side="right",
            showgrid=False
        ) if chart_mode.startswith("Dual") and env_metric else None,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Scatter Relationship Exploration
    if available_env:
        st.subheader("Environmental Relationship & Dispersion")
        scatter_cols = st.columns(min(len(available_env), 2))

        for idx, env_var in enumerate(available_env[:2]):
            with scatter_cols[idx]:
                sc_fig = px.scatter(
                    ts_df,
                    x=env_var,
                    y="cases",
                    trendline="ols",
                    title=f"{env_var.title()} vs Disease Cases",
                    labels={env_var: env_var.title(), "cases": "Observed Cases"},
                    color_discrete_sequence=[COLOR_ANALYTICS_BLUE if idx == 0 else COLOR_DEEP_NAVY]
                )
                sc_fig.update_layout(template="plotly_white", height=300)
                st.plotly_chart(sc_fig, use_container_width=True)

    render_academic_disclaimer()
