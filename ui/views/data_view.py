"""Data view: Dynamic dataset upload, schema inspection, and data quality profiling."""

import streamlit as st
import pandas as pd
from ui.client import ui_client, ApiContractError, ApiUnavailableError
from ui.components import render_source_badge, render_metric_card, render_empty_state, render_academic_disclaimer
from src.gateway.contracts import SourceType


def render_data_view():
    context = ui_client.get_context()

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("Dataset Management & Profiling")
    with col_h2:
        render_source_badge(context)

    st.markdown("Inspect active dataset health, completeness, schema, or upload custom disease records.")

    # Upload Section
    st.subheader("Dynamic Dataset Ingestion")
    col_u1, col_u2 = st.columns([3, 1])
    with col_u1:
        uploaded_file = st.file_uploader(
            "Upload structured dataset (.csv, .xlsx, .xls)",
            type=["csv", "xlsx", "xls"],
            help="File must contain date, location, disease cases, and optional environmental features (temperature, rainfall, humidity)."
        )
    with col_u2:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("Reset to Project Baseline", use_container_width=True):
            with st.spinner("Resetting to project baseline..."):
                try:
                    ui_client.clear_dataset()
                    st.success("Reset to project baseline mock data.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Reset failed: {str(e)}")

    if uploaded_file is not None:
        if st.button("Process & Activate Dataset", use_container_width=True):
            with st.spinner("Uploading to gateway, profiling, adapting schema, and retraining models..."):
                try:
                    bytes_data = uploaded_file.read()
                    new_ctx = ui_client.upload_dataset(bytes_data, filename=uploaded_file.name)
                    st.success(f"Successfully activated dynamic dataset '{new_ctx.dataset_name}' with {new_ctx.row_count} records!")
                    st.rerun()
                except ApiContractError as e:
                    st.error(f"Incompatible Dataset Rejected: {str(e)}")
                except ApiUnavailableError as e:
                    st.error(f"Gateway Offline: {str(e)}")
                except Exception as e:
                    st.error(f"Dataset activation failed: {str(e)}")

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # Active Profile
    st.subheader("Active Dataset Profile")
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        render_metric_card("Row Count", f"{context.row_count:,}", "Clean observations")
    with m_col2:
        render_metric_card("Column Count", f"{context.column_count}", "Attributes monitored")
    with m_col3:
        loc_str = ", ".join(context.locations_list[:2]) + "..." if context.locations_list else "None"
        render_metric_card("Locations", f"{context.location_count}", loc_str)
    with m_col4:
        render_metric_card("Data Quality Status", context.data_quality_status, "Validation health check")

    if context.date_range:
        st.info(f"📅 **Temporal Span:** {context.date_range.get('start', 'N/A')} to {context.date_range.get('end', 'N/A')} ({context.date_range.get('valid_count', 0)} valid date records).")

    # Missingness Table
    if context.missingness_summary:
        st.subheader("Column Missingness Summary")
        miss_df = pd.DataFrame(
            list(context.missingness_summary.items()),
            columns=["Column", "Missing Percentage (%)"]
        )
        st.dataframe(miss_df, use_container_width=True, hide_index=True)

    # V2 Dynamic Adaptation Lineage & Audit
    if context.adaptation_lineage:
        lineage = context.adaptation_lineage
        st.subheader("Dynamic Dataset Adaptation Lineage (V2)")
        
        comp = lineage.get("compatibility", {})
        comp_status = comp.get("status", "UNKNOWN")
        st.markdown(f"**Feature Compatibility Status:** `{comp_status}`")
        if comp.get("diagnostic_messages"):
            for diag in comp["diagnostic_messages"]:
                st.caption(f"• {diag}")

        with st.expander("🔍 Inspect Semantic Column Mappings & Lineage", expanded=True):
            col_l1, col_l2 = st.columns(2)
            with col_l1:
                st.markdown("**Canonical Column Mappings:**")
                mappings_dict = lineage.get("mappings", {})
                if mappings_dict:
                    map_df = pd.DataFrame(
                        [{"Canonical Target": k, "Source Column": v} for k, v in mappings_dict.items()]
                    )
                    st.dataframe(map_df, use_container_width=True, hide_index=True)
                else:
                    st.caption("No semantic mappings recorded.")

            with col_l2:
                st.markdown("**Transformations & Conversions:**")
                transforms = lineage.get("transformations", [])
                if transforms:
                    for t in transforms:
                        st.caption(f"✓ {t}")
                else:
                    st.caption("No type/unit conversions required.")

            dropped = lineage.get("dropped_columns", {})
            if dropped:
                st.markdown("**Ignored / Unmapped Columns:**")
                drop_df = pd.DataFrame(
                    [{"Column": col, "Disposition": reason} for col, reason in dropped.items()]
                )
                st.dataframe(drop_df, use_container_width=True, hide_index=True)

    if context.quality_notes:
        st.subheader("Quality Diagnostics & Observations")
        for note in context.quality_notes:
            st.warning(f"• {note}")

    render_academic_disclaimer()
