"""
pages/settings.py
System configuration panel: detection params, camera, model, notifications, theme.
"""

import streamlit as st
import json
from utils.styles import page_header, section_header


def render():
    st.markdown(page_header("Settings",
        "Configure detection parameters, cameras, and notifications"),
        unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1])

    # ── LEFT COLUMN ───────────────────────────────────────────────────────
    with col_left:
        # Detection Settings
        st.markdown(section_header("Detection Parameters"), unsafe_allow_html=True)
        conf = st.slider(
            "Confidence Threshold",
            min_value=0.10, max_value=0.95,
            value=float(st.session_state.get("conf_threshold", 0.50)),
            step=0.05, format="%.2f",
            help="Minimum confidence score for a detection to be shown.",
        )

        iou = st.slider(
            "IoU Threshold (NMS)",
            min_value=0.30, max_value=0.90,
            value=float(st.session_state.get("iou_threshold", 0.70)),
            step=0.05, format="%.2f",
            help="Intersection-over-Union threshold for non-maximum suppression.",
        )

        max_det = st.number_input(
            "Max Detections per Frame", min_value=1, max_value=1000,
            value=int(st.session_state.get("max_det", 300)), step=50,
        )

        model = st.selectbox(
            "Detection Model",
            ["YOLOv8n", "YOLOv8s", "YOLOv8m", "YOLOv8l", "YOLOv8x",
             "YOLOv9s", "YOLOv9m", "Custom (best.pt)"],
            index=["YOLOv8n","YOLOv8s","YOLOv8m","YOLOv8l","YOLOv8x",
                   "YOLOv9s","YOLOv9m","Custom (best.pt)"].index(
                st.session_state.get("model", "YOLOv8n")),
        )

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        # Camera Settings
        st.markdown(section_header("Camera Configuration"), unsafe_allow_html=True)
        resolution = st.selectbox(
            "Camera Resolution",
            ["640×480", "1280×720", "1920×1080", "3840×2160"],
            index=["640×480","1280×720","1920×1080","3840×2160"].index(
                st.session_state.get("resolution", "1280×720")),
        )
        fps_limit = st.select_slider(
            "Target FPS", options=[10, 15, 20, 25, 30], value=25,
        )
        night_mode = st.toggle("Night Vision Mode", value=False)
        auto_roi   = st.toggle("Auto Region of Interest", value=True)

    # ── RIGHT COLUMN ──────────────────────────────────────────────────────
    with col_right:
        # Theme Settings
        st.markdown(section_header("Appearance"), unsafe_allow_html=True)
        theme = st.selectbox(
            "UI Theme",
            ["Dark (Kinetic Command)", "Dark Blue", "Dark Grey", "High Contrast"],
            index=0,
        )
        accent = st.color_picker("Accent Colour", value="#00dbe9")
        compact = st.toggle("Compact Mode", value=False)

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        # Notifications
        st.markdown(section_header("Notifications"), unsafe_allow_html=True)
        notify_viol = st.toggle(
            "Violation Alerts", value=bool(st.session_state.get("notify_violations", True)),
        )
        notify_cong = st.toggle(
            "Congestion Alerts", value=bool(st.session_state.get("notify_congestion", True)),
        )
        notify_cam_down = st.toggle("Camera Offline Alerts", value=True)
        alert_speed     = st.number_input(
            "Speed Alert Threshold (km/h)", min_value=40, max_value=200,
            value=int(st.session_state.get("speed_alert", 80)), step=5,
        )

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        # Export / Import config
        st.markdown(section_header("Configuration"), unsafe_allow_html=True)

        config_preview = {
            "conf_threshold": conf, "iou_threshold": iou,
            "max_det": max_det, "model": model,
            "resolution": resolution, "fps_limit": fps_limit,
            "night_mode": night_mode, "auto_roi": auto_roi,
            "theme": theme, "accent": accent,
            "notify_violations": notify_viol, "notify_congestion": notify_cong,
            "speed_alert": alert_speed,
        }
        import json as _json
        st.download_button(
            "⬇ Export Config JSON",
            data=_json.dumps(config_preview, indent=2).encode(),
            file_name="traffic_config.json",
            mime="application/json",
            use_container_width=True,
        )

    # ── Save button ───────────────────────────────────────────────────────
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown("<hr style='border:0;border-top:1px solid #222a3d;margin:0 0 16px;'>",
                unsafe_allow_html=True)

    save_col, _ = st.columns([1, 2])
    with save_col:
        if st.button("💾  Save Configuration", use_container_width=True):
            st.session_state.conf_threshold   = conf
            st.session_state.iou_threshold    = iou
            st.session_state.max_det          = max_det
            st.session_state.model            = model
            st.session_state.resolution       = resolution
            st.session_state.theme            = theme
            st.session_state.notify_violations = notify_viol
            st.session_state.notify_congestion = notify_cong
            st.session_state.speed_alert       = alert_speed
            st.toast("✅ Configuration saved!", icon="💾")
            st.rerun()

    # ── Current config preview ────────────────────────────────────────────
    with st.expander("🔍 Current Session State"):
        safe_state = {k: str(v) for k, v in st.session_state.items()
                      if not k.startswith("_") and k != "metrics"}
        st.json(safe_state)
