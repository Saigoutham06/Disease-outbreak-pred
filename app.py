"""Smart Disease Outbreak Prediction & Monitoring System — Main Streamlit Application."""

import streamlit as st
from ui.theme import apply_theme, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT, COLOR_SOFT_BLUE
from ui.client import ui_client
from ui.components import render_source_badge
from ui.views.overview import render_overview_view
from ui.views.trends import render_trends_view
from ui.views.locations import render_locations_view
from ui.views.predict import render_predict_view
from ui.views.model_view import render_model_view
from ui.views.data_view import render_data_view
from ui.views.about import render_about_view


st.set_page_config(
    page_title="SMOP — Disease Outbreak Analytics",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Aeon Design System CSS
apply_theme()


def main():
    # Sidebar Navigation & Brand
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 10px 0 20px 0;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 22px; font-weight: 800; letter-spacing: -0.02em; color: #FFFFFF;">SMOP</span>
                    <span style="display: inline-block; width: 8px; height: 8px; background: {COLOR_LIME_ACCENT}; border-radius: 50%;"></span>
                </div>
                <div style="font-size: 11px; font-weight: 600; color: {COLOR_SOFT_BLUE}; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 2px;">
                    Predictive Analytics
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        nav_choice = st.radio(
            "Navigation Rail",
            options=["Overview", "Trends", "Locations", "Predict", "Model", "Data", "About"],
            label_visibility="collapsed"
        )

        st.markdown("<hr style='border: 0.5px solid rgba(255,255,255,0.1); margin: 20px 0;'>", unsafe_allow_html=True)
        
        # Sidebar Fast Ingestion Widget
        st.markdown("<div style='font-size: 12px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px;'>Quick Data Ingestion</div>", unsafe_allow_html=True)
        quick_file = st.file_uploader("Upload CSV/XLSX", type=["csv", "xlsx", "xls"], key="sidebar_quick_upload", label_visibility="collapsed")
        if quick_file is not None:
            if st.button("Activate Dataset", key="sidebar_activate_btn", use_container_width=True):
                with st.spinner("Activating..."):
                    try:
                        bytes_content = quick_file.read()
                        ctx = ui_client.upload_dataset(bytes_content, filename=quick_file.name)
                        st.success(f"Activated: {ctx.dataset_name}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed: {str(e)}")

        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

        # Active Data Source Badge in Sidebar
        ctx = ui_client.get_context()
        render_source_badge(ctx)

    # View Routing
    if nav_choice == "Overview":
        render_overview_view()
    elif nav_choice == "Trends":
        render_trends_view()
    elif nav_choice == "Locations":
        render_locations_view()
    elif nav_choice == "Predict":
        render_predict_view()
    elif nav_choice == "Model":
        render_model_view()
    elif nav_choice == "Data":
        render_data_view()
    elif nav_choice == "About":
        render_about_view()


if __name__ == "__main__":
    main()
