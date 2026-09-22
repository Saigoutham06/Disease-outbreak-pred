"""Overview view: Mission-control epidemiological intelligence console."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from ui.client import ui_client
from ui.components import (
    render_primary_outbreak_signal,
    render_metric_cell,
    render_empty_state,
    render_academic_disclaimer
)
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


def render_overview_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context
    kpis = analysis.kpis
    model_info = ui_client.get_model_info()

    # Primary Outbreak Signal Anchor (Section 13)
    render_primary_outbreak_signal(kpis, ctx, model_info.best_algorithm)

    # Connected Analytical Canvas (Section 12)
    st.markdown("<div style='font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #98A7B5; margin-bottom: 8px;'>Temporal & Regional Signal Surveillance</div>", unsafe_allow_html=True)
    
    col_chart, col_loc = st.columns([1.6, 1.0])
    
    with col_chart:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 4px;'>Incidence Trajectory</div>", unsafe_allow_html=True)
        if analysis.time_series and len(analysis.time_series) > 0:
            ts_df = pd.DataFrame([p.model_dump() for p in analysis.time_series])
            ts_df["date"] = pd.to_datetime(ts_df["date"])

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=ts_df["date"],
                y=ts_df["cases"],
                mode="lines+markers",
                name="Observed Incidence",
                line=dict(color=COLOR_ACCENT, width=2.5),
                marker=dict(size=4, color="#FFFFFF")
            ))

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor=COLOR_BG_PANEL,
                plot_bgcolor=COLOR_BG_PANEL,
                margin=dict(l=15, r=15, t=15, b=15),
                height=320,
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", title="Date"),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", title="Cases"),
                hovermode="x unified",
                font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            render_empty_state("No Time Series Data", "Active dataset contains zero chronological observations.")

    with col_loc:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 4px;'>Regional Distribution</div>", unsafe_allow_html=True)
        if analysis.location_summaries and len(analysis.location_summaries) > 0:
            loc_df = pd.DataFrame([l.model_dump() for l in analysis.location_summaries])
            bar_fig = px.bar(
                loc_df,
                x="location",
                y="total_cases",
                color="total_cases",
                color_continuous_scale=[[0, "rgba(84, 230, 193, 0.4)"], [1, COLOR_ACCENT]],
                labels={"location": "District", "total_cases": "Cases"}
            )
            bar_fig.update_layout(
                template="plotly_dark",
                paper_bgcolor=COLOR_BG_PANEL,
                plot_bgcolor=COLOR_BG_PANEL,
                height=320,
                margin=dict(l=10, r=10, t=15, b=10),
                coloraxis_showscale=False,
                xaxis=dict(showgrid=False, title=""),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", title="Total Cases"),
                font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
            )
            st.plotly_chart(bar_fig, use_container_width=True)
        else:
            render_empty_state("No Location Summaries", "No regional records available.")

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Secondary Grid: Environmental Signals & Data Health
    col_env, col_health = st.columns([1.2, 1.0])

    with col_env:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 4px;'>Environmental Associations (Pearson r)</div>", unsafe_allow_html=True)
        if analysis.environmental_correlations and len(analysis.environmental_correlations) > 0:
            corr_df = pd.DataFrame([c.model_dump() for c in analysis.environmental_correlations])
            corr_df["variable"] = corr_df["variable"].str.title()
            corr_fig = px.bar(
                corr_df,
                x="correlation_with_cases",
                y="variable",
                orientation="h",
                color="correlation_with_cases",
                color_continuous_scale=[[0, "#233342"], [1, COLOR_ACCENT]],
                labels={"correlation_with_cases": "Correlation", "variable": "Factor"}
            )
            corr_fig.update_layout(
                template="plotly_dark",
                paper_bgcolor=COLOR_BG_PANEL,
                plot_bgcolor=COLOR_BG_PANEL,
                height=220,
                margin=dict(l=10, r=10, t=10, b=10),
                coloraxis_showscale=False,
                xaxis=dict(range=[-1, 1], showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
                yaxis=dict(showgrid=False, title=""),
                font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
            )
            st.plotly_chart(corr_fig, use_container_width=True)
        else:
            render_empty_state("No Covariates", "Meteorological correlation metrics unavailable.")

    with col_health:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 4px;'>Dataset Telemetry</div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="console-panel" style="padding: 16px 20px;">
                <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid {COLOR_BORDER}; font-size: 12px;">
                    <span style="color: {COLOR_TEXT_MUTED};">Health Status</span>
                    <span style="color: {STATUS_HEALTHY}; font-weight: 700;">● {ctx.data_quality_status}</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid {COLOR_BORDER}; font-size: 12px;">
                    <span style="color: {COLOR_TEXT_MUTED};">Record Count</span>
                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{ctx.row_count:,} observations</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid {COLOR_BORDER}; font-size: 12px;">
                    <span style="color: {COLOR_TEXT_MUTED};">Active Columns</span>
                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{ctx.column_count} features</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 6px 0; font-size: 12px;">
                    <span style="color: {COLOR_TEXT_MUTED};">Champion Model</span>
                    <span style="color: {COLOR_ACCENT}; font-weight: 600;">{model_info.best_algorithm}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    render_academic_disclaimer()
