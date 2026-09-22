"""Predict view: Parameter input form, live model inference, and risk classification card."""

from datetime import date
import streamlit as st
from ui.client import ui_client, ApiContractError, ApiUnavailableError
from ui.components import render_source_badge, render_risk_badge, render_academic_disclaimer
from src.gateway.contracts import PredictionRequest
from ui.theme import COLOR_INK_BLACK, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT, COLOR_WHITE


def render_predict_view():
    context = ui_client.get_context()
    model_info = ui_client.get_model_info()
    analysis = ui_client.get_analysis()
    kpis = analysis.kpis

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("Outbreak Risk Prediction")
    with col_h2:
        render_source_badge(context)

    st.markdown(
        f"Generate case estimates using the active model: **{model_info.best_algorithm}** "
        f"(Trained: {model_info.trained_at}). Inputs are processed through the validated feature pipeline."
    )

    available_locs = context.locations_list if context.locations_list else ["Region Baseline"]

    # Dynamically derive input form defaults from active dataset KPIs
    def_temp = max(-10.0, min(50.0, round(float(kpis.average_temperature), 1))) if kpis.average_temperature != 0.0 else 25.0
    def_rain = max(0.0, min(300.0, round(float(kpis.average_rainfall), 1))) if kpis.average_rainfall >= 0 else 10.0
    def_humidity = max(10.0, min(100.0, round(float(kpis.average_humidity), 1))) if kpis.average_humidity != 0.0 else 60.0
    def_cases = max(0.0, min(5000.0, round(float(kpis.average_cases), 1))) if kpis.average_cases >= 0 else 10.0

    with st.form("prediction_form"):
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            loc = st.selectbox("Target Location", options=available_locs)
            pred_date = st.date_input("Prediction Date", value=date.today())
            prev_cases = st.number_input("Previous Historical Cases (Lag-1)", min_value=0.0, max_value=5000.0, value=float(def_cases), step=1.0)

        with col_f2:
            temp = st.slider("Forecasted Temperature (°C)", min_value=-10.0, max_value=50.0, value=float(def_temp), step=0.5)
            rain = st.slider("Forecasted Rainfall (mm)", min_value=0.0, max_value=300.0, value=float(def_rain), step=1.0)
            humidity = st.slider("Relative Humidity (%)", min_value=10.0, max_value=100.0, value=float(def_humidity), step=1.0)

        submitted = st.form_submit_button("Run Predictive Analysis", use_container_width=True)

    if submitted:
        req = PredictionRequest(
            location=loc,
            temperature=float(temp),
            rainfall=float(rain),
            humidity=float(humidity),
            previous_cases=float(prev_cases),
            date=str(pred_date)
        )

        with st.spinner("Executing model inference pipeline via API..."):
            try:
                res = ui_client.predict(req)
                
                # Render Prediction Result Card
                st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                
                risk_badge_html = render_risk_badge(res.risk_category)
                
                result_html = f"""
                <div style="
                    background: linear-gradient(135deg, {COLOR_INK_BLACK} 0%, {COLOR_DEEP_NAVY} 100%);
                    border-radius: 14px;
                    padding: 24px;
                    color: {COLOR_WHITE};
                    border: 1px solid rgba(255, 255, 255, 0.15);
                    box-shadow: 0 4px 16px rgba(1, 4, 15, 0.1);
                    margin-top: 15px;
                ">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                        <span style="font-size: 13px; font-weight: 700; color: #94A3B8; text-transform: uppercase;">Prediction Result</span>
                        {risk_badge_html}
                    </div>
                    <div style="display: flex; align-items: baseline; gap: 10px;">
                        <span style="font-size: 48px; font-weight: 800; color: {COLOR_LIME_ACCENT}; line-height: 1;">
                            {res.predicted_cases:.1f}
                        </span>
                        <span style="font-size: 16px; font-weight: 600; color: #E2E8F0;">
                            Estimated Cases
                        </span>
                    </div>
                    <div style="margin-top: 14px; padding-top: 14px; border-top: 1px solid rgba(255, 255, 255, 0.1); font-size: 12px; color: #94A3B8;">
                        <strong>Location:</strong> {loc} &nbsp;|&nbsp; 
                        <strong>Model:</strong> {res.model_name} &nbsp;|&nbsp; 
                        <strong>Source:</strong> {res.source_type.value if hasattr(res.source_type, 'value') else res.source_type} &nbsp;|&nbsp;
                        <strong>Test RMSE:</strong> {res.evaluation_metrics.get('rmse', 'N/A')} &nbsp;|&nbsp;
                        <strong>R²:</strong> {res.evaluation_metrics.get('r2', 'N/A')}
                    </div>
                </div>
                """
                st.markdown(result_html, unsafe_allow_html=True)

            except ApiContractError as e:
                st.error(f"Inference Contract Violation: {str(e)}")
            except ApiUnavailableError as e:
                st.error(f"Prediction Service Offline: {str(e)}")
            except Exception as e:
                st.error(f"Inference computation failed: {str(e)}")

    render_academic_disclaimer()
