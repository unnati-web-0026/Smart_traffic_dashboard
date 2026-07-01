"""
pages/traffic_analytics.py
Interactive analytics dashboard with six Plotly charts.
"""

import streamlit as st
import os
from utils.styles        import page_header, section_header
from utils.data_generator import (generate_hourly_counts, generate_speed_data,
                                   generate_congestion_heatmap, get_live_metrics)
from utils.charts        import (hourly_vehicle_chart, density_timeline_chart,
                                  vehicle_type_donut, peak_traffic_bar,
                                  speed_violin_chart, congestion_heatmap,
                                  training_metrics_chart)


_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def render():
    st.markdown(page_header("Traffic Analytics",
        "Interactive 7-day traffic data visualisation"),
        unsafe_allow_html=True)

    # ── Filters ───────────────────────────────────────────────────────────
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        days = st.select_slider("Data Window", options=[1, 3, 7, 14, 30], value=7,
                                format_func=lambda x: f"{x} day{'s' if x>1 else ''}")
    with col_b:
        chart_h = st.select_slider("Chart Height (px)", options=[280, 340, 400, 480], value=340)
    with col_c:
        show_training = st.checkbox("Show YOLO Training Metrics", value=False)

    hourly_df = generate_hourly_counts(days)
    speed_df  = generate_speed_data(600)
    heat_df   = generate_congestion_heatmap()
    m         = get_live_metrics()

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 1: hourly line + donut ────────────────────────────────────────
    st.markdown(section_header("Volume & Composition"), unsafe_allow_html=True)
    r1a, r1b = st.columns([3, 2])
    with r1a:
        fig = hourly_vehicle_chart(hourly_df)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with r1b:
        fig = vehicle_type_donut(m)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Row 2: density timeline + peak bar ────────────────────────────────
    st.markdown(section_header("Temporal Patterns"), unsafe_allow_html=True)
    r2a, r2b = st.columns(2)
    with r2a:
        fig = density_timeline_chart(hourly_df)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with r2b:
        fig = peak_traffic_bar(hourly_df)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Row 3: speed violin + heatmap ─────────────────────────────────────
    st.markdown(section_header("Speed & Congestion"), unsafe_allow_html=True)
    r3a, r3b = st.columns([2, 3])
    with r3a:
        fig = speed_violin_chart(speed_df)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with r3b:
        fig = congestion_heatmap(heat_df)
        fig.update_layout(height=chart_h)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Optional: YOLO training metrics ──────────────────────────────────
    if show_training:
        csv_path = os.path.join(_DATA_DIR, "training_results.csv")
        if os.path.exists(csv_path):
            st.markdown(section_header("YOLO Model Training Metrics"), unsafe_allow_html=True)
            fig = training_metrics_chart(csv_path)
            fig.update_layout(height=460)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.warning("Training results CSV not found in `data/training_results.csv`.")

    # ── Raw data expander ─────────────────────────────────────────────────
    with st.expander("📋 Raw Hourly Data Table"):
        import pandas as pd
        show = hourly_df[["date","hour","total","cars","motorcycles","trucks","buses","bicycles"]]
        st.dataframe(show, use_container_width=True, hide_index=True)
        csv_bytes = show.to_csv(index=False).encode()
        st.download_button("⬇ Download CSV", csv_bytes,
                           "traffic_hourly.csv", "text/csv",
                           use_container_width=True)
