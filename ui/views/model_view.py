"""Model view: Machine learning transparency, evaluation metrics, and candidate comparisons."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.client import ui_client
from ui.components import render_source_badge, render_metric_card, render_empty_state, render_academic_disclaimer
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

    # Metrics row - only display metrics actually provided in test_metrics
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        render_metric_card("Champion Model", model_info.best_algorithm, f"Task: {model_info.task.title()}")
    with col_m2:
        rmse_val = model_info.test_metrics.get("rmse")
        val_str = f"{rmse_val:.3f}" if isinstance(rmse_val, (int, float)) else "N/A"
        render_metric_card("Test RMSE", val_str, "Root Mean Squared Error")
    with col_m3:
        mae_val = model_info.test_metrics.get("mae")
        val_str = f"{mae_val:.3f}" if isinstance(mae_val, (int, float)) else "N/A"
        render_metric_card("Test MAE", val_str, "Mean Absolute Error")
    with col_m4:
        r2_val = model_info.test_metrics.get("r2")
        val_str = f"{r2_val:.4f}" if isinstance(r2_val, (int, float)) else "N/A"
        render_metric_card("Test R² Score", val_str, "Variance Explained")

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # Candidate Comparison Table
    st.subheader("Candidate Model Benchmark Comparison")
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
                "Status": "Selected Champion" if c.get("algorithm_name") == model_info.best_algorithm else "Candidate"
            })
        comp_df = pd.DataFrame(comp_rows)
        st.dataframe(comp_df, use_container_width=True, hide_index=True)
    else:
        render_empty_state("No Candidate Comparisons", "Candidate benchmark data is not available for this model configuration.")

    # Feature Importance Plot
    st.subheader("Feature Importances & Relative Weighting")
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
    else:
        render_empty_state("No Feature Weights", "Feature importance breakdown is not applicable or available for this model.")

    render_academic_disclaimer()
