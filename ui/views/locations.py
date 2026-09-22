"""Locations view: Geographic distribution and regional case analysis."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ui.client import ui_client
from ui.components import render_source_badge, render_empty_state, render_academic_disclaimer
from ui.theme import COLOR_ANALYTICS_BLUE, COLOR_DEEP_NAVY, COLOR_LIME_ACCENT


def render_locations_view():
    analysis = ui_client.get_analysis()
    ctx = analysis.context

    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.title("Geographical Distribution")
    with col_h2:
        render_source_badge(ctx)

    st.markdown("Geographic distribution of observed cases across monitored administrative areas.")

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
            fig = px.scatter_geo(
                valid_map_df,
                lat="latitude",
                lon="longitude",
                hover_name="location",
                size="total_cases",
                color="total_cases",
                color_continuous_scale=[[0, COLOR_ANALYTICS_BLUE], [1, COLOR_LIME_ACCENT]],
                projection="natural earth",
                title="Spatial Outbreak Intensity",
                labels={"total_cases": "Total Cases"}
            )
            lat_center = valid_map_df["latitude"].mean()
            lon_center = valid_map_df["longitude"].mean()
            fig.update_geos(
                center=dict(lat=lat_center, lon=lon_center),
                projection_scale=15,
                showcountries=True,
                showland=True,
                landcolor="#F8FAFC",
                countrycolor="#CBD5E1"
            )
            fig.update_layout(
                template="plotly_white",
                height=440,
                margin=dict(l=10, r=10, t=30, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ℹ️ Coordinate data exists but contained only null values. Displaying tabular summary.")
    else:
        st.info("ℹ️ No geographic coordinates (latitude/longitude) present in active dataset. Displaying tabular summary.")

    # Location Breakdown Table
    st.subheader("Regional Summary Statistics")
    display_df = loc_df.copy()
    display_df.columns = ["Location", "Total Cases", "Avg Cases / Day", "Peak Single Day", "Latitude", "Longitude"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    render_academic_disclaimer()
