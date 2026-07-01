"""
pages/violations.py
Traffic violations dashboard with category KPIs, charts, and filterable history table.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.styles        import page_header, section_header, kpi_card
from utils.data_generator import generate_violations, CAMERA_IDS
from utils.charts        import violation_bar


_VIOL_ICONS = {
    "Overspeed":   "⚡",
    "Signal Jump": "🚦",
    "Wrong Lane":  "↩️",
    "No Helmet":   "🪖",
    "No Seatbelt": "🔒",
}

_VIOL_COLORS = {
    "Overspeed":   "#ffb4ab",
    "Signal Jump": "#ffba20",
    "Wrong Lane":  "#00dbe9",
    "No Helmet":   "#2ae500",
    "No Seatbelt": "#7df4ff",
}


def render():
    st.markdown(page_header("Traffic Violations",
        "Real-time violation detection and historical audit trail"),
        unsafe_allow_html=True)

    viol_df = generate_violations(120)

    # ── Violation type KPI cards ──────────────────────────────────────────
    st.markdown(section_header("Violation Summary"), unsafe_allow_html=True)
    counts  = viol_df["violation_type"].value_counts()
    cols    = st.columns(5)
    for col, (vtype, icon) in zip(cols, _VIOL_ICONS.items()):
        with col:
            n = counts.get(vtype, 0)
            st.markdown(kpi_card(vtype.upper(), str(n), icon), unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # ── Charts row ────────────────────────────────────────────────────────
    st.markdown(section_header("Violation Analytics"), unsafe_allow_html=True)
    ch1, ch2 = st.columns(2)

    with ch1:
        fig = violation_bar(viol_df)
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with ch2:
        # Violation status donut
        status_counts = viol_df["status"].value_counts()
        fig2 = go.Figure(go.Pie(
            labels=status_counts.index.tolist(),
            values=status_counts.values.tolist(),
            hole=0.55,
            marker=dict(colors=["#ffba20","#2ae500","#b9cacb"],
                        line=dict(color="#0b1326", width=2)),
        ))
        fig2.add_annotation(text="<b>Status</b>", x=0.5, y=0.5,
                            showarrow=False, font=dict(size=13, color="#00dbe9",
                                                       family="JetBrains Mono"))
        fig2.update_layout(paper_bgcolor="#0b1326", plot_bgcolor="#0b1326",
                           font=dict(color="#b9cacb"), height=300,
                           margin=dict(l=20,r=20,t=30,b=20),
                           legend=dict(bgcolor="rgba(0,0,0,0)"),
                           title=dict(text="Violation Status", font=dict(size=13, color="#00dbe9")))
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Violations over time (mini area) ─────────────────────────────────
    viol_df["hour_bucket"] = viol_df["timestamp"].dt.floor("h")
    ts_counts = viol_df.groupby("hour_bucket").size().reset_index(name="count")
    fig3 = px.area(ts_counts, x="hour_bucket", y="count",
                   color_discrete_sequence=["#ffba20"])
    fig3.update_layout(paper_bgcolor="#0b1326", plot_bgcolor="#0b1326",
                       font=dict(color="#b9cacb"), height=200,
                       margin=dict(l=40,r=20,t=30,b=40),
                       xaxis=dict(gridcolor="#222a3d"),
                       yaxis=dict(gridcolor="#222a3d"),
                       title=dict(text="Violations Over Time (72 hr)",
                                  font=dict(size=13, color="#00dbe9")))
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # ── Filter controls ───────────────────────────────────────────────────
    st.markdown(section_header("Violation History"), unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        sel_types = st.multiselect("Filter by Type",
                                    list(_VIOL_ICONS.keys()),
                                    default=list(_VIOL_ICONS.keys()))
    with f2:
        sel_cams = st.multiselect("Filter by Camera",
                                   CAMERA_IDS, default=CAMERA_IDS[:4])
    with f3:
        sel_status = st.multiselect("Filter by Status",
                                     ["Pending","Reviewed","Resolved"],
                                     default=["Pending","Reviewed","Resolved"])

    filtered = viol_df[
        viol_df["violation_type"].isin(sel_types) &
        viol_df["camera"].isin(sel_cams if sel_cams else CAMERA_IDS) &
        viol_df["status"].isin(sel_status)
    ].copy()

    filtered["timestamp"] = filtered["timestamp"].dt.strftime("%Y-%m-%d %H:%M")
    filtered["confidence"] = filtered["confidence"].round(3)
    filtered["speed_kmh"]  = filtered["speed_kmh"].fillna("–")

    display = filtered[["id","violation_type","vehicle_type","camera",
                         "speed_kmh","confidence","timestamp","status"]]
    display.columns = ["ID","Violation","Vehicle","Camera",
                        "Speed (km/h)","Confidence","Timestamp","Status"]

    st.dataframe(display, use_container_width=True, hide_index=True, height=320)

    # ── Export ────────────────────────────────────────────────────────────
    csv_bytes = display.to_csv(index=False).encode()
    st.download_button("⬇ Export Violations CSV", csv_bytes,
                       "violations.csv", "text/csv", use_container_width=True)
