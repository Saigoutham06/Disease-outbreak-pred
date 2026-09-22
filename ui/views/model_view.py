"""Models view: Machine learning model performance, validation benchmarks, and feature weights."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.client import ui_client
from ui.components import render_metric_cell, render_empty_state, render_academic_disclaimer
from ui.theme import (
    COLOR_BG_PANEL,
    COLOR_BG_ELEVATED,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_ACCENT,
    STATUS_HEALTHY
)


def render_model_view():
    context = ui_client.get_context()
    model_info = ui_client.get_model_info()

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Model Telemetry & Performance</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Machine learning model validation, benchmark comparisons, and signal attribution.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Champion Model Telemetry Strip (Section 21)
    rmse_val = model_info.test_metrics.get("rmse")
    mae_val = model_info.test_metrics.get("mae")
    r2_val = model_info.test_metrics.get("r2")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_cell("Champion Model", model_info.best_algorithm, f"Task: {model_info.task.title()}")
    with col2:
        val_str = f"{rmse_val:.3f}" if isinstance(rmse_val, (int, float)) else "N/A"
        render_metric_cell("Test RMSE", val_str, "Root Mean Squared Error")
    with col3:
        val_str = f"{mae_val:.3f}" if isinstance(mae_val, (int, float)) else "N/A"
        render_metric_cell("Test MAE", val_str, "Mean Absolute Error")
    with col4:
        val_str = f"{r2_val:.4f}" if isinstance(r2_val, (int, float)) else "N/A"
        render_metric_cell("Test R² Score", val_str, "Variance Explained")

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Candidate Comparison Table
    st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 6px;'>Candidate Model Benchmark Comparison</div>", unsafe_allow_html=True)
    if model_info.candidate_comparisons and len(model_info.candidate_comparisons) > 0:
        comp_rows = []
        for c in model_info.candidate_comparisons:
            train_m = c.get("train_metrics", {})
            test_m = c.get("test_metrics", {})
            comp_rows.append({
                "Algorithm": c.get("algorithm_name", "Unknown"),
                "Train RMSE": f"{train_m.get('rmse', 0.0):.3f}" if "rmse" in train_m else "N/A",
                "Train R²": f"{train_m.get('r2', 0.0):.4f}" if "r2" in train_m else "N/A",
                "Test RMSE": f"{test_m.get('rmse', 0.0):.3f}" if "rmse" in test_m else "N/A",
                "Test MAE": f"{test_m.get('mae', 0.0):.3f}" if "mae" in test_m else "N/A",
                "Test R²": f"{test_m.get('r2', 0.0):.4f}" if "r2" in test_m else "N/A",
                "Status": "★ Selected Champion" if c.get("algorithm_name") == model_info.best_algorithm else "Candidate"
            })
        comp_df = pd.DataFrame(comp_rows)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)
    else:
        render_empty_state("No Candidate Benchmarks", "Candidate comparison data unavailable.")

    # Feature Importance Plot
    st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 14px; margin-bottom: 6px;'>Signal Attribution & Feature Importance</div>", unsafe_allow_html=True)
    if model_info.feature_importances and len(model_info.feature_importances) > 0:
        feat_df = pd.DataFrame(
            list(model_info.feature_importances.items()),
            columns=["Feature", "Importance"]
        ).sort_values(by="Importance", ascending=True)

        fig = px.bar(
            feat_df,
            x="Importance",
            y="Feature",
            orientation="h",
            color="Importance",
            color_continuous_scale=[[0, "#233342"], [1, COLOR_ACCENT]],
            title=f"Predictive Signal Weights ({model_info.best_algorithm})"
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor=COLOR_BG_PANEL,
            plot_bgcolor=COLOR_BG_PANEL,
            height=320,
            margin=dict(l=10, r=10, t=30, b=10),
            coloraxis_showscale=False,
            xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(showgrid=False),
            font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        render_empty_state("No Feature Importance Breakdown", "Linear or non-tree models may not expose tree-based importance weights.")

    render_academic_disclaimer()
