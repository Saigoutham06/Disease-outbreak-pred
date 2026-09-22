"""Trends view: Temporal disease patterns, environmental interactions, and correlation analysis."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from ui.client import ui_client
from ui.components import render_source_badge, render_academic_disclaimer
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

    if not analysis.time_series:
        st.warning("No time-series records found in the active dataset.")
        return

    ts_df = pd.DataFrame([p.model_dump() for p in analysis.time_series])
    ts_df["date"] = pd.to_datetime(ts_df["date"])

    # Environmental Overlay Controls
    col_c1, col_c2 = st.columns([2, 2])
    with col_c1:
        env_metric = st.selectbox(
            "Overlay Environmental Variable",
            options=["rainfall", "temperature", "humidity"],
            format_func=lambda x: {"rainfall": "Rainfall (mm)", "temperature": "Temperature (°C)", "humidity": "Relative Humidity (%)"}[x]
        )
    with col_c2:
        chart_mode = st.radio("Display Mode", ["Dual Axis (Cases + Environment)", "Cases Only"], horizontal=True)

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
    if chart_mode.startswith("Dual") and env_metric in ts_df.columns:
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
            title=f"{env_metric.title()} Value",
            overlaying="y",
            side="right",
            showgrid=False
        ) if chart_mode.startswith("Dual") else None,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Scatter Relationship Exploration
    st.subheader("Environmental Relationship & Dispersion")
    scatter_col1, scatter_col2 = st.columns([1, 1])

    with scatter_col1:
        if "rainfall" in ts_df.columns:
            sc_rain = px.scatter(
                ts_df,
                x="rainfall",
                y="cases",
                trendline="ols",
                title="Rainfall vs Disease Cases",
                labels={"rainfall": "Rainfall (mm)", "cases": "Observed Cases"},
                color_discrete_sequence=[COLOR_ANALYTICS_BLUE]
            )
            sc_rain.update_layout(template="plotly_white", height=300)
            st.plotly_chart(sc_rain, use_container_width=True)

    with scatter_col2:
        if "temperature" in ts_df.columns:
            sc_temp = px.scatter(
                ts_df,
                x="temperature",
                y="cases",
                trendline="ols",
                title="Temperature vs Disease Cases",
                labels={"temperature": "Temperature (°C)", "cases": "Observed Cases"},
                color_discrete_sequence=[COLOR_DEEP_NAVY]
            )
            sc_temp.update_layout(template="plotly_white", height=300)
            st.plotly_chart(sc_temp, use_container_width=True)

    render_academic_disclaimer()
