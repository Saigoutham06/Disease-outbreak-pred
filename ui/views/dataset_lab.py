"""Dataset Lab view: Dynamic ingestion, schema inspection, and model compatibility console."""

import streamlit as st
import pandas as pd
from ui.client import ui_client, ApiContractError, ApiUnavailableError
from ui.components import render_metric_cell, render_empty_state, render_academic_disclaimer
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
    STATUS_ALERT,
    STATUS_INFO
)


def render_dataset_lab_view():
    context = ui_client.get_context()

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Dataset Lab</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Ingest, profile, inspect, and adapt user-provided tabular epidemiological records (.csv, .xlsx).</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Ingestion Upload Zone (Section 19)
    col_u1, col_u2 = st.columns([3, 1])
    with col_u1:
        uploaded_file = st.file_uploader(
            "Upload Structured Dataset (.csv, .xlsx)",
            type=["csv", "xlsx", "xls"],
            help="File must contain date, location, disease cases, and optional environmental features (temperature, rainfall, humidity)."
        )
    with col_u2:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("Reset to Baseline", use_container_width=True):
            with st.spinner("Restoring baseline mock data..."):
                try:
                    ui_client.clear_dataset()
                    st.success("Reverted to project baseline mock data.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Reset failed: {str(e)}")

    if uploaded_file is not None:
        if st.button("Ingest & Activate Dataset", use_container_width=True):
            with st.spinner("Executing V2 Dynamic Adaptation Pipeline (Profiling → Mapping → Normalization → Training)..."):
                try:
                    bytes_data = uploaded_file.read()
                    new_ctx = ui_client.upload_dataset(bytes_data, filename=uploaded_file.name)
                    st.success(f"✓ Dynamic dataset '{new_ctx.dataset_name}' activated with {new_ctx.row_count} records!")
                    st.rerun()
                except ApiContractError as e:
                    st.error(f"Incompatible Dataset: {str(e)}")
                except ApiUnavailableError as e:
                    st.error(f"Gateway Offline: {str(e)}")
                except Exception as e:
                    st.error(f"Dataset activation failed: {str(e)}")

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Current Dataset Telemetry (Section 19)
    st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 6px;'>Active Dataset Telemetry</div>", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_metric_cell("Active Observations", f"{context.row_count:,}", "Clean records")
    with m2:
        render_metric_cell("Active Features", f"{context.column_count}", "Attributes monitored")
    with m3:
        loc_str = ", ".join(context.locations_list[:2]) + "..." if context.locations_list else "Single Area"
        render_metric_cell("Monitored Locations", f"{context.location_count}", loc_str)
    with m4:
        render_metric_cell("Quality Health Status", context.data_quality_status, "Validation health check")

    if context.date_range:
        st.info(f"📅 **Temporal Span:** {context.date_range.get('start', 'N/A')} → {context.date_range.get('end', 'N/A')} ({context.date_range.get('valid_count', 0)} timestamped records).")

    # Column Missingness Profile
    if context.missingness_summary:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 14px; margin-bottom: 6px;'>Column Missingness Profile</div>", unsafe_allow_html=True)
        miss_df = pd.DataFrame(
            list(context.missingness_summary.items()),
            columns=["Feature Column", "Missingness (%)"]
        )
        st.dataframe(miss_df, use_container_width=True, hide_index=True)

    # V2 Dynamic Adaptation Summary (Section 19)
    if context.adaptation_lineage:
        lineage = context.adaptation_lineage
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 14px; margin-bottom: 6px;'>V2 Adaptation & Model Compatibility</div>", unsafe_allow_html=True)
        
        comp = lineage.get("compatibility", {})
        comp_status = comp.get("status", "UNKNOWN")
        
        status_color = STATUS_HEALTHY if comp_status == "COMPATIBLE" else STATUS_WARNING
        st.markdown(f"**Model Compatibility Result:** <span style='color: {status_color}; font-weight: 700;'>● {comp_status}</span>", unsafe_allow_html=True)
        
        if comp.get("diagnostic_messages"):
            for diag in comp["diagnostic_messages"]:
                st.caption(f"• {diag}")

        col_map, col_trans = st.columns(2)
        with col_map:
            st.markdown("<div style='font-size: 12px; font-weight: 600; color: #98A7B5;'>Semantic Column Mappings</div>", unsafe_allow_html=True)
            mappings_dict = lineage.get("mappings", {})
            if mappings_dict:
                map_df = pd.DataFrame(
                    [{"Canonical Target": k, "Source Header": v} for k, v in mappings_dict.items()]
                )
                st.dataframe(map_df, use_container_width=True, hide_index=True)
            else:
                st.caption("Zero semantic column mappings recorded.")

        with col_trans:
            st.markdown("<div style='font-size: 12px; font-weight: 600; color: #98A7B5;'>Applied Transformations</div>", unsafe_allow_html=True)
            transforms = lineage.get("transformations", [])
            if transforms:
                for t in transforms:
                    st.caption(f"✓ {t}")
            else:
                st.caption("Zero unit or type conversions required.")

    render_academic_disclaimer()
