"""Predictions view: Controlled analytical workflow and high-signal risk classification console."""

from datetime import date
import streamlit as st
from ui.client import ui_client, ApiContractError, ApiUnavailableError
from ui.components import render_risk_badge, render_academic_disclaimer
from src.gateway.contracts import PredictionRequest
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
    STATUS_ALERT,
    STATUS_WARNING
)


def render_predict_view():
    context = ui_client.get_context()
    model_info = ui_client.get_model_info()
    analysis = ui_client.get_analysis()
    kpis = analysis.kpis

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Predictive Inference Console</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Generate supervised machine learning estimates backed by <strong>{model_info.best_algorithm}</strong>.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    available_locs = context.locations_list if context.locations_list else ["Region Baseline"]

    # Dynamically derive input form defaults from active dataset KPIs
    def_temp = max(-10.0, min(50.0, round(float(kpis.average_temperature), 1))) if kpis.average_temperature != 0.0 else 25.0
    def_rain = max(0.0, min(300.0, round(float(kpis.average_rainfall), 1))) if kpis.average_rainfall >= 0 else 10.0
    def_humidity = max(10.0, min(100.0, round(float(kpis.average_humidity), 1))) if kpis.average_humidity != 0.0 else 60.0
    def_cases = max(0.0, min(5000.0, round(float(kpis.average_cases), 1))) if kpis.average_cases >= 0 else 10.0

    col_input, col_result = st.columns([1.1, 1.0])

    with col_input:
        st.markdown(
            f"""
            <div class="console-panel" style="margin-bottom: 0;">
                <div style="font-size: 13px; font-weight: 700; text-transform: uppercase; color: {COLOR_ACCENT}; margin-bottom: 8px;">
                    Input Parameter Configuration
                </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("prediction_form"):
            loc = st.selectbox("Target District / Location", options=available_locs)
            pred_date = st.date_input("Prediction Horizon Date", value=date.today())
            prev_cases = st.number_input("Prior Reported Cases (Lag-1 Observation)", min_value=0.0, max_value=5000.0, value=float(def_cases), step=1.0)
            
            temp = st.slider("Expected Temperature (°C)", min_value=-10.0, max_value=50.0, value=float(def_temp), step=0.5)
            rain = st.slider("Expected Rainfall (mm)", min_value=0.0, max_value=300.0, value=float(def_rain), step=1.0)
            humidity = st.slider("Relative Humidity (%)", min_value=10.0, max_value=100.0, value=float(def_humidity), step=1.0)

            submitted = st.form_submit_button("Run Predictive Model Inference", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with col_result:
        st.markdown(
            f"""
            <div style="font-size: 13px; font-weight: 700; text-transform: uppercase; color: {COLOR_TEXT_SECONDARY}; margin-bottom: 8px;">
                Prediction Telemetry
            </div>
            """,
            unsafe_allow_html=True
        )

        if submitted:
            req = PredictionRequest(
                location=loc,
                temperature=float(temp),
                rainfall=float(rain),
                humidity=float(humidity),
                previous_cases=float(prev_cases),
                date=str(pred_date)
            )

            with st.spinner("Invoking model inference pipeline..."):
                try:
                    res = ui_client.predict(req)
                    risk_badge_html = render_risk_badge(res.risk_category)

                    rmse_val = res.evaluation_metrics.get("rmse", "N/A")
                    r2_val = res.evaluation_metrics.get("r2", "N/A")
                    rmse_str = f"{rmse_val:.3f}" if isinstance(rmse_val, (int, float)) else str(rmse_val)
                    r2_str = f"{r2_val:.4f}" if isinstance(r2_val, (int, float)) else str(r2_val)

                    st.markdown(
                        f"""
                        <div class="console-panel-elevated" style="border-left: 4px solid {COLOR_ACCENT};">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                                <span style="font-size: 11px; font-weight: 700; text-transform: uppercase; color: {COLOR_TEXT_MUTED}; letter-spacing: 0.08em;">
                                    Inference Result
                                </span>
                                {risk_badge_html}
                            </div>
                            <div style="margin: 14px 0;">
                                <div style="font-size: 48px; font-weight: 800; color: {COLOR_ACCENT}; line-height: 1;">
                                    {res.predicted_cases:.1f}
                                </div>
                                <div style="font-size: 13px; font-weight: 600; color: {COLOR_TEXT_SECONDARY}; margin-top: 4px;">
                                    Estimated Disease Cases
                                </div>
                            </div>
                            <div style="border-top: 1px solid {COLOR_BORDER}; padding-top: 14px; margin-top: 14px; font-size: 11px; color: {COLOR_TEXT_MUTED};">
                                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                                    <span>Target Location:</span>
                                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{loc}</span>
                                </div>
                                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                                    <span>Champion Algorithm:</span>
                                    <span style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">{res.model_name}</span>
                                </div>
                                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                                    <span>Data Source:</span>
                                    <span style="color: {COLOR_ACCENT}; font-weight: 600;">{res.source_type.value if hasattr(res.source_type, 'value') else res.source_type}</span>
                                </div>
                                <div style="display: flex; justify-content: space-between;">
                                    <span>Validation Metrics:</span>
                                    <span style="color: {COLOR_TEXT_SECONDARY};">RMSE: {rmse_str} &nbsp;|&nbsp; R²: {r2_str}</span>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                except ApiContractError as e:
                    st.error(f"Inference Contract Violation: {str(e)}")
                except ApiUnavailableError as e:
                    st.error(f"Prediction Service Offline: {str(e)}")
                except Exception as e:
                    st.error(f"Inference execution failed: {str(e)}")
        else:
            st.markdown(
                f"""
                <div class="console-panel" style="text-align: center; padding: 48px 20px;">
                    <div style="font-size: 28px; margin-bottom: 8px;">⚙️</div>
                    <div style="font-size: 14px; font-weight: 600; color: {COLOR_TEXT_PRIMARY};">Ready for Prediction</div>
                    <div style="font-size: 12px; color: {COLOR_TEXT_MUTED}; margin-top: 4px;">
                        Adjust meteorological and historical lag inputs on the left and submit to evaluate real model output.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    render_academic_disclaimer()
