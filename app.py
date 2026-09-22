"""Smart Disease Outbreak Prediction & Monitoring System — Design Doc V2 Intelligence Console."""

import streamlit as st
from ui.theme import (
    apply_theme,
    COLOR_BG_PRIMARY,
    COLOR_BG_WORKSPACE,
    COLOR_ACCENT,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER
)
from ui.client import ui_client, ApiUnavailableError, ApiContractError
from ui.components import (
    render_top_status_bar,
    render_source_badge,
    render_error_state
)
from ui.views.overview import render_overview_view
from ui.views.analytics import render_analytics_view
from ui.views.locations import render_locations_view
from ui.views.predict import render_predict_view
from ui.views.model_view import render_model_view
from ui.views.dataset_lab import render_dataset_lab_view
from ui.views.lineage_view import render_lineage_view
from ui.views.about import render_about_view


st.set_page_config(
    page_title="SMOP — Epidemiological Intelligence Console",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Design Doc V2 Theme
apply_theme()


def main():
    # Connection mode in session state
    if "client_mode" not in st.session_state:
        st.session_state["client_mode"] = "direct"
    
    ui_client.set_mode(st.session_state["client_mode"])

    # Health check
    api_online = False
    try:
        health_info = ui_client.check_health()
        api_online = (health_info.get("status") == "ok")
    except Exception:
        api_online = False

    # Retrieve context and model info safely
    active_ctx = None
    model_name = "Predictive Model"
    try:
        active_ctx = ui_client.get_context()
        m_info = ui_client.get_model_info()
        model_name = m_info.best_algorithm
    except Exception:
        pass

    # Sidebar Navigation & Console Brand (Section 9)
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 10px 0 16px 0;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 20px; font-weight: 800; letter-spacing: -0.02em; color: #FFFFFF;">SMOP</span>
                    <span style="display: inline-block; width: 7px; height: 7px; background: {COLOR_ACCENT}; border-radius: 50%;"></span>
                </div>
                <div style="font-size: 10px; font-weight: 600; color: {COLOR_TEXT_SECONDARY}; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 2px;">
                    Epidemiological Intelligence
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("<div style='font-size: 10px; font-weight: 700; color: #647381; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px;'>Navigation</div>", unsafe_allow_html=True)
        nav_choice = st.radio(
            "Navigation Rail",
            options=[
                "Overview",
                "Analytics",
                "Geographic Risk",
                "Predictions",
                "Models",
                "Dataset Lab",
                "Data Lineage",
                "About"
            ],
            label_visibility="collapsed"
        )

        st.markdown("<hr style='border: 0.5px solid rgba(255,255,255,0.08); margin: 16px 0;'>", unsafe_allow_html=True)

        # Connection Mode Switch
        st.markdown("<div style='font-size: 10px; font-weight: 700; color: #647381; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px;'>Gateway Channel</div>", unsafe_allow_html=True)
        mode_radio = st.radio(
            "Gateway Mode",
            options=["Direct Engine (In-Memory)", "API Gateway (HTTP)"],
            index=0 if st.session_state["client_mode"] == "direct" else 1,
            label_visibility="collapsed",
            key="connection_mode_radio"
        )
        new_mode = "http" if mode_radio.startswith("API") else "direct"
        if new_mode != st.session_state["client_mode"]:
            st.session_state["client_mode"] = new_mode
            ui_client.set_mode(new_mode)
            st.rerun()

        st.markdown("<hr style='border: 0.5px solid rgba(255,255,255,0.08); margin: 16px 0;'>", unsafe_allow_html=True)

        # Fast Ingestion Widget (Section 9)
        st.markdown("<div style='font-size: 11px; font-weight: 700; color: #F3F7FA; margin-bottom: 6px;'>Quick Ingestion</div>", unsafe_allow_html=True)
        quick_file = st.file_uploader("Upload CSV/XLSX", type=["csv", "xlsx", "xls"], key="sidebar_quick_upload", label_visibility="collapsed")
        if quick_file is not None:
            if st.button("Activate Dataset", key="sidebar_activate_btn", use_container_width=True):
                with st.spinner("Adapting & Ingesting..."):
                    try:
                        bytes_content = quick_file.read()
                        ctx = ui_client.upload_dataset(bytes_content, filename=quick_file.name)
                        st.success(f"Activated: {ctx.dataset_name}")
                        st.rerun()
                    except ApiContractError as e:
                        st.error(f"Incompatible: {str(e)}")
                    except ApiUnavailableError as e:
                        st.error(f"Gateway Offline: {str(e)}")
                    except Exception as e:
                        st.error(f"Activation failed: {str(e)}")

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        # Active Data Source Badge
        if active_ctx:
            render_source_badge(active_ctx)

    # Persistent Top Status Bar across all views (Section 10 & 11)
    if active_ctx:
        render_top_status_bar(
            context=active_ctx,
            model_name=model_name,
            is_online=api_online,
            mode=st.session_state["client_mode"]
        )

    # Top Fallback Warning Notification if Fallback Mode is active
    if active_ctx and active_ctx.fallback_used:
        st.warning(
            f"▲ **Fallback Active:** Dynamic processing encountered an issue (`{active_ctx.fallback_reason}`). "
            f"The console is displaying baseline mock data for demonstration. Upload a valid dataset to restore dynamic mode."
        )

    # Main Workspace View Routing with Global Error Boundary
    try:
        if nav_choice == "Overview":
            render_overview_view()
        elif nav_choice == "Analytics":
            render_analytics_view()
        elif nav_choice == "Geographic Risk":
            render_locations_view()
        elif nav_choice == "Predictions":
            render_predict_view()
        elif nav_choice == "Models":
            render_model_view()
        elif nav_choice == "Dataset Lab":
            render_dataset_lab_view()
        elif nav_choice == "Data Lineage":
            render_lineage_view()
        elif nav_choice == "About":
            render_about_view()
    except ApiUnavailableError as e:
        render_error_state(
            title="FastAPI Gateway Unavailable",
            message=(
                "The console is configured to connect to the FastAPI Gateway at <code>http://127.0.0.1:8000</code>, "
                "but the server is currently offline or unreachable."
            ),
            details=(
                "To resolve: Start the backend using <code>uvicorn api.app:app --host 127.0.0.1 --port 8000</code>, "
                "or switch to <strong>Direct Engine (In-Memory)</strong> mode in the sidebar."
            )
        )
    except Exception as e:
        render_error_state(
            title="Console View Error",
            message="An unexpected error occurred while rendering the current analytical canvas.",
            details=str(e)
        )


if __name__ == "__main__":
    main()
