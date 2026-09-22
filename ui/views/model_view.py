"""Model view: Machine learning transparency, evaluation metrics, and candidate comparisons."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.client import ui_client
from ui.components import render_source_badge, render_metric_card, render_academic_disclaimer
from ui.theme import COLOR_ANALYTICS_BLUE, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT


def render_model_view():
    context = ui_client.get_context()
    model_info = ui_client.get_model_info()

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("Machine Learning Transparency")
    with col_h2:
        render_source_badge(context)

    st.markdown(
        f"Detailed performance evaluation and feature importance for the active model: **{model_info.best_algorithm}**."
    )

    # Metrics row
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        render_metric_card("Champion Model", model_info.best_algorithm, f"Task: {model_info.task.title()}")
    with col_m2:
        rmse_val = model_info.test_metrics.get("rmse", 0.0)
        render_metric_card("Test RMSE", f"{rmse_val:.3f}", "Root Mean Squared Error")
    with col_m3:
        mae_val = model_info.test_metrics.get("mae", 0.0)
        render_metric_card("Test MAE", f"{mae_val:.3f}", "Mean Absolute Error")
    with col_m4:
        r2_val = model_info.test_metrics.get("r2", 0.0)
        render_metric_card("Test R² Score", f"{r2_val:.4f}", "Variance Explained")

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # Candidate Comparison Table
    st.subheader("Candidate Model Benchmark Comparison")
    if model_info.candidate_comparisons:
        comp_rows = []
        for c in model_info.candidate_comparisons:
            comp_rows.append({
                "Algorithm": c["algorithm_name"],
                "Train RMSE": c["train_metrics"].get("rmse"),
                "Train R²": c["train_metrics"].get("r2"),
                "Test RMSE": c["test_metrics"].get("rmse"),
                "Test MAE": c["test_metrics"].get("mae"),
                "Test R²": c["test_metrics"].get("r2"),
                "Status": "Selected Champion" if c["algorithm_name"] == model_info.best_algorithm else "Candidate"
            })
        comp_df = pd.DataFrame(comp_rows)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

    # Feature Importance Plot
    st.subheader("Feature Importances & Relative Weighting")
    if model_info.feature_importances:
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
            color_continuous_scale=[[0, COLOR_ANALYTICS_BLUE], [1, COLOR_LIME_ACCENT]],
            title=f"Predictive Signal Weights ({model_info.best_algorithm})"
        )
        fig.update_layout(
            template="plotly_white",
            height=360,
            margin=dict(l=10, r=10, t=30, b=10),
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)

    render_academic_disclaimer()
