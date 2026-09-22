"""Data Lineage view: End-to-end V2 adaptation pipeline traceability console."""

import streamlit as st
import pandas as pd
from ui.client import ui_client
from ui.components import render_empty_state, render_academic_disclaimer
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
    STATUS_INFO
)


def render_lineage_view():
    context = ui_client.get_context()

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Data Lineage & Adaptation Audit</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Traceability of raw user datasets through the 8-tier semantic mapping and normalization pipeline.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Pipeline Flow Visualizer (Section 20)
    st.markdown(
        f"""
        <div class="console-panel" style="padding: 16px 20px;">
            <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; color: {COLOR_ACCENT}; margin-bottom: 12px;">
                V2 Adaptation Pipeline Flow
            </div>
            <div style="display: flex; align-items: center; justify-content: space-between; overflow-x: auto; gap: 8px; font-size: 12px;">
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 1</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">Raw Input</div>
                </div>
                <div style="color: {COLOR_ACCENT};">→</div>
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 2</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">Schema Profiler</div>
                </div>
                <div style="color: {COLOR_ACCENT};">→</div>
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 3</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">8-Tier Mapper</div>
                </div>
                <div style="color: {COLOR_ACCENT};">→</div>
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 4</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">Normalizer</div>
                </div>
                <div style="color: {COLOR_ACCENT};">→</div>
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 5</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">Compatibility</div>
                </div>
                <div style="color: {COLOR_ACCENT};">→</div>
                <div style="background: {COLOR_BG_ELEVATED}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; text-align: center;">
                    <div style="color: {COLOR_TEXT_MUTED}; font-size: 10px;">STAGE 6</div>
                    <div style="color: {COLOR_TEXT_PRIMARY}; font-weight: 600;">Canonical Model</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not context.adaptation_lineage:
        render_empty_state(
            "Baseline Synthetic Fixture Active",
            "The system is currently running on the baseline mock fixture. Upload a dynamic CSV or XLSX file in the Dataset Lab to observe full adaptation lineage."
        )
        render_academic_disclaimer()
        return

    lineage = context.adaptation_lineage

    col_map, col_ops = st.columns([1.2, 1.0])

    with col_map:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 6px;'>Semantic Column Mappings</div>", unsafe_allow_html=True)
        mappings = lineage.get("mappings", {})
        if mappings:
            map_rows = []
            for canon, orig in mappings.items():
                map_rows.append({
                    "Canonical Contract": canon,
                    "Source Header": orig,
                    "Evidence Tier": "8-Tier Deterministic Rules",
                    "Status": "✓ Auto-Mapped"
                })
            st.dataframe(pd.DataFrame(map_rows), use_container_width=True, hide_index=True)
        else:
            render_empty_state("No Mappings", "No column mappings recorded.")

    with col_ops:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 6px;'>Normalizations & Unit Conversions</div>", unsafe_allow_html=True)
        transforms = lineage.get("transformations", [])
        if transforms:
            for t in transforms:
                st.markdown(
                    f"""
                    <div style="background: {COLOR_BG_PANEL}; border: 1px solid {COLOR_BORDER}; padding: 8px 12px; border-radius: 4px; margin-bottom: 6px; font-size: 12px; color: {STATUS_HEALTHY};">
                        ✓ {t}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                f"""
                <div style="background: {COLOR_BG_PANEL}; border: 1px solid {COLOR_BORDER}; padding: 12px 14px; border-radius: 4px; font-size: 12px; color: {COLOR_TEXT_MUTED};">
                    Input columns were already in canonical units and standard numeric/date formats.
                </div>
                """,
                unsafe_allow_html=True
            )

    # Dropped Non-Analytical Columns
    dropped = lineage.get("dropped_columns", {})
    if dropped:
        st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 14px; margin-bottom: 6px;'>Ignored Non-Analytical Columns</div>", unsafe_allow_html=True)
        drop_df = pd.DataFrame([{"Header": k, "Disposition": v} for k, v in dropped.items()])
        st.dataframe(drop_df, use_container_width=True, hide_index=True)

    # Source File Immutability Proof
    st.markdown(
        f"""
        <div class="console-panel" style="margin-top: 16px; border-left: 4px solid {STATUS_INFO}; font-size: 12px;">
            <strong style="color: {STATUS_INFO};">Source Immutability Guaranteed:</strong> 
            The raw user file (<code>{context.dataset_name}</code>) is ingested in-memory and transformed through pure functional operations. 
            The original file on disk is never modified, overwritten, or corrupted.
        </div>
        """,
        unsafe_allow_html=True
    )

    render_academic_disclaimer()
