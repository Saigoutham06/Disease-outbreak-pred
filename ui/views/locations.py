"""Geographic Risk view: Mission-control spatial outbreak intensity mapping."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.client import ui_client
from ui.components import render_empty_state, render_academic_disclaimer
from ui.theme import (
    COLOR_BG_PANEL,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    COLOR_ACCENT,
    STATUS_ALERT,
    STATUS_WARNING
)


def render_locations_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context

    st.markdown(
        f"""
        <div style="margin-bottom: 16px;">
            <div style="font-size: 22px; font-weight: 700; color: {COLOR_TEXT_PRIMARY};">Geographic Risk Console</div>
            <div style="font-size: 13px; color: {COLOR_TEXT_SECONDARY};">Spatial concentration of disease occurrence and regional vulnerability.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not analysis.location_summaries or len(analysis.location_summaries) == 0:
        render_empty_state("No Location Records Available", "The active dataset contains zero geographic or district summaries.")
        render_academic_disclaimer()
        return

    loc_df = pd.DataFrame([l.model_dump() for l in analysis.location_summaries])

    has_coords = (
        "latitude" in loc_df.columns
        and "longitude" in loc_df.columns
        and loc_df["latitude"].notna().any()
        and loc_df["longitude"].notna().any()
    )

    if has_coords:
        valid_map_df = loc_df.dropna(subset=["latitude", "longitude"]).copy()
        if len(valid_map_df) > 0:
            st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-bottom: 6px;'>Spatial Outbreak Intensity Map</div>", unsafe_allow_html=True)
            
            fig = px.scatter_geo(
                valid_map_df,
                lat="latitude",
                lon="longitude",
                hover_name="location",
                size="total_cases",
                color="total_cases",
                color_continuous_scale=[[0, "rgba(84, 230, 193, 0.4)"], [0.5, "#F4B942"], [1, STATUS_ALERT]],
                projection="natural earth",
                labels={"total_cases": "Total Cases"}
            )
            lat_center = valid_map_df["latitude"].mean()
            lon_center = valid_map_df["longitude"].mean()
            fig.update_geos(
                center=dict(lat=lat_center, lon=lon_center),
                projection_scale=15,
                showcountries=True,
                showland=True,
                landcolor="#131C25",
                countrycolor="rgba(255,255,255,0.15)",
                oceancolor="#0A0F14",
                showocean=True,
                bgcolor="#0A0F14"
            )
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor=COLOR_BG_PANEL,
                plot_bgcolor=COLOR_BG_PANEL,
                height=440,
                margin=dict(l=10, r=10, t=10, b=10),
                font=dict(family="Inter, sans-serif", color=COLOR_TEXT_SECONDARY)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ℹ️ Coordinate attributes exist but contained only null values. Displaying tabular summary.")
    else:
        st.info("ℹ️ No geographic coordinates (latitude/longitude) present in active dataset. Displaying tabular regional summary.")

    # Location Breakdown Table
    st.markdown("<div style='font-size: 13px; font-weight: 600; color: #F3F7FA; margin-top: 14px; margin-bottom: 6px;'>Regional Summary Telemetry</div>", unsafe_allow_html=True)
    display_df = loc_df.copy()
    display_df.columns = ["District / Region", "Cumulative Cases", "Daily Mean", "Peak Single Day", "Latitude", "Longitude"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    render_academic_disclaimer()
