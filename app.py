"""
app.py  –  Smart Traffic Monitoring System
Entry-point for the Streamlit dashboard.
Handles sidebar navigation, session state, and the main Dashboard page.
All other pages live in pages/.
"""

import streamlit as st
import time
from datetime import datetime
import sys, os

# ── Make utils importable ────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from utils.styles       import inject_css, kpi_card, section_header, page_header, status_badge
from utils.data_generator import get_live_metrics, generate_hourly_counts, generate_speed_data
from utils.data_generator import generate_violations, generate_congestion_heatmap
from utils.charts       import (hourly_vehicle_chart, vehicle_type_donut,
                                  density_timeline_chart, congestion_heatmap)

# ─────────────────────────────────────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title  = "Smart Traffic Monitoring",
    page_icon   = "🚦",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

inject_css()

# ─────────────────────────────────────────────────────────────────────────────
# Session State Initialisation
# ─────────────────────────────────────────────────────────────────────────────
def _init_session():
    defaults = {
        "page":             "Dashboard",
        "conf_threshold":   0.50,
        "detection_active": False,
        "camera_id":        "CAM-01",
        "theme":            "Dark (Kinetic Command)",
        "model":            "YOLOv8n",
        "resolution":       "1280×720",
        "notify_violations": True,
        "notify_congestion": True,
        "metrics":          get_live_metrics(),
        "last_refresh":     datetime.now(),
        "system_online":    True,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_session()

# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
NAV_ITEMS = {
    "Dashboard":          "🏠",
    "Live Monitoring":    "📡",
    "Traffic Analytics":  "📊",
    "Vehicle Detection":  "🔍",
    "Traffic Violations": "⚠️",
    "Reports":            "📄",
    "Settings":           "⚙️",
}

with st.sidebar:
    st.markdown("""
    <div style='padding:12px 0 20px; border-bottom:1px solid #3b494b; margin-bottom:16px;'>
        <div style='font-size:18px;font-weight:700;color:#00dbe9;letter-spacing:-0.02em;font-family:Geist,sans-serif;'>
            ⬡ TRAFFIC OPS
        </div>
        <div style='font-size:10px;color:#b9cacb;font-family:JetBrains Mono,monospace;
                    letter-spacing:0.08em;text-transform:uppercase;margin-top:2px;'>
            Command Center v1.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    for label, icon in NAV_ITEMS.items():
        active = st.session_state.page == label
        btn_style = (
            "background:rgba(0,219,233,0.12);border-left:2px solid #00dbe9;color:#00dbe9;"
            if active else
            "background:transparent;border-left:2px solid transparent;color:#b9cacb;"
        )
        if st.button(f"{icon}  {label}", key=f"nav_{label}",
                     use_container_width=True):
            st.session_state.page = label
            st.rerun()

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='padding:12px;background:#171f33;border:1px solid #3b494b;
                border-radius:8px;margin-top:auto;'>
        <div style='font-size:10px;color:#b9cacb;font-family:JetBrains Mono,monospace;
                    text-transform:uppercase;letter-spacing:0.07em;margin-bottom:6px;'>
            System Health
        </div>
        <div style='display:flex;align-items:center;gap:6px;margin-bottom:4px;'>
            <span style='color:#2ae500;font-size:11px;'>●</span>
            <span style='font-size:11px;color:#dae2fd;'>CPU: 34%</span>
        </div>
        <div style='display:flex;align-items:center;gap:6px;margin-bottom:4px;'>
            <span style='color:#00dbe9;font-size:11px;'>●</span>
            <span style='font-size:11px;color:#dae2fd;'>RAM: 61%</span>
        </div>
        <div style='display:flex;align-items:center;gap:6px;'>
            <span style='color:#ffba20;font-size:11px;'>●</span>
            <span style='font-size:11px;color:#dae2fd;'>GPU: 78%</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Header bar (shown on every page)
# ─────────────────────────────────────────────────────────────────────────────
now    = datetime.now()
c1, c2, c3, c4 = st.columns([3, 2, 1.5, 1])

with c1:
    st.markdown("""
    <div style='padding:10px 0 4px;'>
        <span style='font-size:20px;font-weight:700;color:#00dbe9;
                     font-family:Geist,sans-serif;letter-spacing:-0.02em;'>
            Smart Traffic Monitoring System
        </span>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div style='padding:14px 0 4px;font-family:JetBrains Mono,monospace;
                font-size:11px;color:#b9cacb;letter-spacing:0.04em;'>
        🕐 {now.strftime("%A, %d %b %Y  %H:%M:%S")}
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div style='padding:14px 0 4px;'>
        {status_badge(st.session_state.system_online)}
    </div>
    """, unsafe_allow_html=True)

with c4:
    if st.button("🔄 Refresh", key="global_refresh"):
        st.session_state.metrics     = get_live_metrics()
        st.session_state.last_refresh = datetime.now()
        st.toast("✅ Dashboard refreshed", icon="🔄")
        st.rerun()

st.markdown("<hr style='border:0;border-top:1px solid #222a3d;margin:4px 0 16px;'>",
            unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Page Router
# ─────────────────────────────────────────────────────────────────────────────
page = st.session_state.page

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  DASHBOARD                                                               ║
# ╚══════════════════════════════════════════════════════════════════════════╝
if page == "Dashboard":
    st.markdown(page_header("Dashboard",
        f"Real-time overview — Last updated {st.session_state.last_refresh.strftime('%H:%M:%S')}"),
        unsafe_allow_html=True)

    m = st.session_state.metrics

    # ── Row 1: 5 cards ────────────────────────────────────────────────────
    st.markdown(section_header("Vehicle Detection Summary"), unsafe_allow_html=True)
    cols = st.columns(5)
    kpi_data = [
        ("Total Vehicles", f"{m['total_vehicles']:,}", "🚦",
         f"↑ {m['total_vehicles']//50} since last hour", True),
        ("Cars",       f"{m['cars']:,}",        "🚗",  f"{m['cars']*100//m['total_vehicles']}% share", True),
        ("Motorcycles",f"{m['motorcycles']:,}",  "🏍️",  f"{m['motorcycles']*100//m['total_vehicles']}% share", True),
        ("Trucks",     f"{m['trucks']:,}",       "🚛",  f"{m['trucks']*100//m['total_vehicles']}% share", False),
        ("Buses",      f"{m['buses']:,}",        "🚌",  f"{m['buses']*100//m['total_vehicles']}% share", True),
    ]
    for col, (lbl, val, ico, sub, up) in zip(cols, kpi_data):
        with col:
            st.markdown(kpi_card(lbl, val, ico, sub), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Row 2: 5 cards ────────────────────────────────────────────────────
    cols2 = st.columns(5)
    kpi_data2 = [
        ("Traffic Density",  f"{m['traffic_density']:.1f}%",  "📶",
         "High zone – Sector A-4", m['traffic_density'] < 70),
        ("Avg Speed",        f"{m['avg_speed']:.1f}",         "⚡",
         "km/h  ·  Healthy range",  m['avg_speed'] > 35),
        ("Active Cameras",   f"{m['active_cameras']}",        "📷",
         f"of 8 total online",       True),
        ("Violations",       f"{m['violations']}",            "⚠️",
         "Last 24 hours",            False),
        ("Congestion",       f"{m['congestion_pct']:.0f}%",   "🔴",
         "Current level",            m['congestion_pct'] < 60),
    ]
    for col, (lbl, val, ico, sub, up) in zip(cols2, kpi_data2):
        with col:
            st.markdown(kpi_card(lbl, val, ico, sub, "", up), unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ── Progress indicators ───────────────────────────────────────────────
    st.markdown(section_header("System Load Indicators"), unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown('<p style="color:#b9cacb;font-size:12px;margin:0 0 4px;">Traffic Density</p>',
                    unsafe_allow_html=True)
        st.progress(m["traffic_density"] / 100)
    with p2:
        st.markdown('<p style="color:#b9cacb;font-size:12px;margin:0 0 4px;">Congestion Level</p>',
                    unsafe_allow_html=True)
        st.progress(m["congestion_pct"] / 100)
    with p3:
        st.markdown('<p style="color:#b9cacb;font-size:12px;margin:0 0 4px;">Camera Uptime</p>',
                    unsafe_allow_html=True)
        st.progress(m["active_cameras"] / 8)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Charts row 1 ─────────────────────────────────────────────────────
    st.markdown(section_header("Traffic Analytics Overview"), unsafe_allow_html=True)
    ch1, ch2 = st.columns([3, 2])

    hourly_df = generate_hourly_counts(7)
    with ch1:
        fig = hourly_vehicle_chart(hourly_df)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with ch2:
        fig2 = vehicle_type_donut(m)
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ── Charts row 2 ─────────────────────────────────────────────────────
    ch3, ch4 = st.columns([2, 3])
    heat_df = generate_congestion_heatmap()
    with ch3:
        fig3 = density_timeline_chart(hourly_df)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
    with ch4:
        fig4 = congestion_heatmap(heat_df)
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

    # ── Recent violations preview ─────────────────────────────────────────
    st.markdown(section_header("Recent Violation Alerts"), unsafe_allow_html=True)
    viol_df = generate_violations(10)
    display = viol_df[["id","violation_type","vehicle_type","camera","confidence","timestamp","status"]].head(8)
    st.dataframe(display, use_container_width=True, hide_index=True)

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  LIVE MONITORING                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Live Monitoring":
    from pages.live_monitoring import render
    render()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  TRAFFIC ANALYTICS                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Traffic Analytics":
    from pages.traffic_analytics import render
    render()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  VEHICLE DETECTION                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Vehicle Detection":
    from pages.vehicle_detection import render
    render()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  TRAFFIC VIOLATIONS                                                       ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Traffic Violations":
    from pages.violations import render
    render()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  REPORTS                                                                  ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Reports":
    from pages.reports import render
    render()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SETTINGS                                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════╝
elif page == "Settings":
    from pages.settings import render
    render()
