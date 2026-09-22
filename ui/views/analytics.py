"""Analytics view: High-signal temporal patterns, environmental interactions, and covariate dispersion."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from ui.client import ui_client
from ui.components import render_empty_state, render_academic_disclaimer
from ui.theme import (
    COLOR_BG_PANEL,
    COLOR_BG_ELEVATED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_ACCENT,
    STATUS_HEALTHY,
    STATUS_WARNING,
    STATUS_INFO
)


def render_analytics_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Analytics Console</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Explore chronological disease dynamics alongside climatic covariates.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not analysis.time_series or len(analysis.time_series) == 0:
        render_empty_state("No Time Series Data", "Active dataset contains zero chronological observations.")
        render_academic_disclaimer()
        return

    ts_df = pd.DataFrame([p.model_dump() for p in analysis.time_series])
    ts_df["date"] = pd.to_datetime(ts_df["date"])

    # Detect dynamically available environmental variables
    candidate_env = ["rainfall", "temperature", "humidity"]
    available_env = [c for c in candidate_env if c in ts_df.columns and ts_df[c].notna().any()]

    # Filter Bar matching Section 14
    col_f1, col_f2, col_f3 = st.columns([1.5, 1.5, 1.0])
    with col_f1:
        loc_options = ["All Monitored Locations"] + (ctx.locations_list if ctx.locations_list else [])
        selected_loc = st.selectbox("Location Filter", options=loc_options)
    with col_f2:
        if available_env:
            selected_env = st.selectbox(
                "Overlay Meteorological Covariate",
                options=available_env,
                format_func=lambda x: {"rainfall": "Rainfall (mm)", "temperature": "Temperature (°C)", "humidity": "Relative Humidity (%)"}.get(x, x.title())
            )
        else:
            selected_env = None
    with col_f3:
        chart_mode = st.radio("Display Mode", ["Dual Axis", "Cases Only"], horizontal=True)

    # Primary Time Series Canvas (Section 14 & 15)
    st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 8px; margin-bottom: 4px;'>Primary Time Series Signal</div>", unsafe_allow_html=True)
    
    fig = go.Figure()

    # Observed trace (Solid line per Section 15)
    fig.add_trace(go.Scatter(
        x=ts_df["date"],
        y=ts_df["cases"],
        name="Observed Cases",
        mode="lines+markers",
        line=dict(color=COLOR_ACCENT, width=2.5),
        marker=dict(size=4, color="#FFFFFF"),
        yaxis="y1"
    ))

    # Secondary Environmental Trace
    if chart_mode.startswith("Dual") and selected_env and selected_env in ts_df.columns:
        env_colors = {"rainfall": "#70A7FF", "temperature": "#F4B942", "humidity": "#38BDF8"}
        fig.add_trace(go.Scatter(
            x=ts_df["date"],
            y=ts_df[selected_env],
            name=f"{selected_env.title()}",
            mode="lines",
            line=dict(color=env_colors.get(selected_env, "#94A3B8"), width=1.5, dash="dot"),
            yaxis="y2"
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLOR_BG_PANEL,
        plot_bgcolor=COLOR_BG_PANEL,
        height=380,
        margin=dict(l=20, r=20, t=25, b=20),
        xaxis=dict(title="Observation Date", showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
        yaxis=dict(title="Observed Cases", showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
        yaxis2=dict(
            title=f"{selected_env.title()}" if selected_env else "",
            overlaying="y",
            side="right",
            showgrid=False
        ) if chart_mode.startswith("Dual") and selected_env else None,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Secondary Connected Panel: Environmental Relationship & Distribution
    if available_env:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 10px; margin-bottom: 4px;'>Environmental Covariate Relationship & Dispersion</div>", unsafe_allow_html=True)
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
                    color_discrete_sequence=[COLOR_ACCENT if idx == 0 else "#70A7FF"]
                )
                sc_fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor=COLOR_BG_PANEL,
                    plot_bgcolor=COLOR_BG_PANEL,
                    height=280,
                    margin=dict(l=10, r=10, t=30, b=10),
                    xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
                    font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
                )
                st.plotly_chart(sc_fig, use_container_width=True)

    render_academic_disclaimer()
