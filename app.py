"""Smart Disease Outbreak Prediction & Monitoring System — Main Streamlit Application."""

import streamlit as st
from ui.theme import apply_theme, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT, COLOR_SOFT_BLUE
from ui.client import ui_client, ApiUnavailableError, ApiContractError
from ui.components import render_source_badge, render_api_status_badge, render_error_state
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
    # Initialize connection mode in session state if missing
    if "client_mode" not in st.session_state:
        st.session_state["client_mode"] = "http"
    
    ui_client.set_mode(st.session_state["client_mode"])

    # Check API health
    api_online = False
    try:
        health_info = ui_client.check_health()
        api_online = (health_info.get("status") == "ok")
    except Exception:
        api_online = False

    # Sidebar Navigation & Brand
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 10px 0 16px 0;">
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

        st.markdown("<hr style='border: 0.5px solid rgba(255,255,255,0.1); margin: 16px 0;'>", unsafe_allow_html=True)
        
        # Connection mode selector
        st.markdown("<div style='font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase;'>Connection Mode</div>", unsafe_allow_html=True)
        mode_radio = st.radio(
            "Gateway Mode",
            options=["API Gateway (HTTP)", "Direct Engine (In-Memory)"],
            index=0 if st.session_state["client_mode"] == "http" else 1,
            label_visibility="collapsed",
            key="connection_mode_radio"
        )
        new_mode = "http" if mode_radio.startswith("API") else "direct"
        if new_mode != st.session_state["client_mode"]:
            st.session_state["client_mode"] = new_mode
            ui_client.set_mode(new_mode)
            st.rerun()

        render_api_status_badge(api_online, mode=st.session_state["client_mode"])

        st.markdown("<hr style='border: 0.5px solid rgba(255,255,255,0.1); margin: 16px 0;'>", unsafe_allow_html=True)

        # Sidebar Fast Ingestion Widget
        st.markdown("<div style='font-size: 12px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px;'>Quick Data Ingestion</div>", unsafe_allow_html=True)
        quick_file = st.file_uploader("Upload CSV/XLSX", type=["csv", "xlsx", "xls"], key="sidebar_quick_upload", label_visibility="collapsed")
        if quick_file is not None:
            if st.button("Activate Dataset", key="sidebar_activate_btn", use_container_width=True):
                with st.spinner("Validating & Activating..."):
                    try:
                        bytes_content = quick_file.read()
                        ctx = ui_client.upload_dataset(bytes_content, filename=quick_file.name)
                        st.success(f"Activated: {ctx.dataset_name}")
                        st.rerun()
                    except ApiContractError as e:
                        st.error(f"Incompatible Dataset: {str(e)}")
                    except ApiUnavailableError as e:
                        st.error(f"Gateway Offline: {str(e)}")
                    except Exception as e:
                        st.error(f"Activation failed: {str(e)}")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Active Data Source Badge in Sidebar
        try:
            ctx = ui_client.get_context()
            render_source_badge(ctx)
        except ApiUnavailableError:
            st.markdown("<div class='source-badge-fallback'>⚠️ API OFFLINE</div>", unsafe_allow_html=True)
        except Exception:
            pass

    # Top Fallback Warning Notification if Fallback Mode is active
    try:
        active_ctx = ui_client.get_context()
        if active_ctx.fallback_used:
            st.warning(
                f"⚠️ **Fallback Active:** Dynamic processing encountered an issue (`{active_ctx.fallback_reason}`). "
                f"The system is currently displaying baseline mock data for demonstration. Upload a valid dataset to restore dynamic mode."
            )
    except Exception:
        pass

    # View Routing with Global Error Boundary
    try:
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
    except ApiUnavailableError as e:
        render_error_state(
            title="FastAPI Gateway Unavailable",
            message=(
                "The presentation layer is configured to connect to the FastAPI Gateway at <code>http://127.0.0.1:8000</code>, "
                "but the server is currently offline or not accepting connections."
            ),
            details=(
                "To resolve: Run <code>uvicorn api.app:app --host 127.0.0.1 --port 8000</code> in a terminal, "
                "or switch to <strong>Direct Engine (In-Memory)</strong> mode in the sidebar."
            )
        )
    except Exception as e:
        render_error_state(
            title="Application View Error",
            message="An unexpected error occurred while rendering the current view.",
            details=str(e)
        )


if __name__ == "__main__":
    main()
