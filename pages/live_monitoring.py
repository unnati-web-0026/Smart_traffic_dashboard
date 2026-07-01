"""
pages/live_monitoring.py
Live camera feed simulation with YOLO-style detection overlay,
vehicle counts, FPS display, and controls.
"""

import streamlit as st
import numpy as np
import cv2
import os
import time
import random
from PIL import Image
from utils.styles        import page_header, section_header, kpi_card
from utils.data_generator import get_live_metrics, CAMERA_IDS, VEHICLE_CLASSES


_ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

# Bounding-box colours per class (BGR for OpenCV)
_BOX_COLORS = {
    "car":        (0, 219, 233),   # cyan
    "motorcycle": (42, 229, 0),    # lime
    "truck":      (32, 186, 255),  # amber
    "bus":        (171, 180, 255), # red-ish
    "bicycle":    (125, 244, 125), # light green
}


def _draw_detections(img: np.ndarray, detections: list[dict]) -> np.ndarray:
    """Overlay bounding boxes and labels on a copy of img."""
    overlay = img.copy()
    for det in detections:
        x, y, w, h   = det["x"], det["y"], det["w"], det["h"]
        label         = det["label"]
        conf          = det["conf"]
        color         = _BOX_COLORS.get(label, (0, 219, 233))
        cv2.rectangle(overlay, (x, y), (x+w, y+h), color, 2)

        # Label background
        text = f"{label}  {conf:.2f}"
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.rectangle(overlay, (x, y - th - 8), (x + tw + 6, y), color, -1)
        cv2.putText(overlay, text, (x + 3, y - 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (10, 19, 38), 1, cv2.LINE_AA)
    return overlay


def _simulate_detections(img_w: int, img_h: int,
                          conf_thresh: float, n: int = 12) -> list[dict]:
    """Return a list of fake YOLO detections within image bounds."""
    dets = []
    for _ in range(n):
        label = random.choices(VEHICLE_CLASSES, weights=[55, 20, 12, 8, 5])[0]
        conf  = random.uniform(0.45, 0.99)
        if conf < conf_thresh:
            continue
        w = random.randint(60, 180)
        h = random.randint(40, 120)
        x = random.randint(0, max(0, img_w - w))
        y = random.randint(0, max(0, img_h - h))
        dets.append({"label": label, "conf": round(conf, 3), "x": x, "y": y, "w": w, "h": h})
    return dets


def render():
    st.markdown(page_header("Live Monitoring",
        "Real-time camera feed with YOLO vehicle detection"),
        unsafe_allow_html=True)

    # ── Controls sidebar-style row ────────────────────────────────────────
    c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
    with c1:
        camera = st.selectbox("Camera", CAMERA_IDS,
                               index=CAMERA_IDS.index(st.session_state.camera_id))
        st.session_state.camera_id = camera
    with c2:
        conf = st.slider("Confidence Threshold", 0.10, 0.95,
                          float(st.session_state.conf_threshold), 0.05,
                          format="%.2f")
        st.session_state.conf_threshold = conf
    with c3:
        st.markdown("<div style='padding-top:28px;'></div>", unsafe_allow_html=True)
        if st.button("▶ Start Detection" if not st.session_state.detection_active
                     else "⏹ Stop Detection",
                     use_container_width=True):
            st.session_state.detection_active = not st.session_state.detection_active
            st.rerun()
    with c4:
        m = get_live_metrics()
        st.markdown(
            kpi_card("Live FPS", f"{m['fps']:.1f}", "⚡", f"{camera} stream"),
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── File uploader ──────────────────────────────────────────────────────
    uploaded = st.file_uploader(
        "Upload a traffic image or video frame",
        type=["jpg", "jpeg", "png"],
        help="Upload a frame to run simulated YOLO detection on it.",
    )

    # ── Determine source image ─────────────────────────────────────────────
    sample_path = os.path.join(_ASSETS, "sample_detection.jpg")
    if uploaded is not None:
        pil_img = Image.open(uploaded).convert("RGB")
        src = np.array(pil_img)
    elif os.path.exists(sample_path):
        src = cv2.imread(sample_path)
        src = cv2.cvtColor(src, cv2.COLOR_BGR2RGB)
    else:
        src = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(src, "No feed – upload an image", (80, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 219, 233), 2)

    img_h, img_w = src.shape[:2]

    # ── Detection overlay ──────────────────────────────────────────────────
    if st.session_state.detection_active:
        dets = _simulate_detections(img_w, img_h, conf)
        display_img = _draw_detections(src, dets)
        status_label = "🟢 Detection Active"
    else:
        dets = []
        display_img = src.copy()
        status_label = "🔴 Detection Stopped"

    # ── Two-column layout: feed + live stats ──────────────────────────────
    col_feed, col_stats = st.columns([3, 1])

    with col_feed:
        st.markdown(f"""
        <div style='background:#131b2e;border:1px solid #3b494b;border-radius:12px;
                    padding:10px 14px 8px;margin-bottom:8px;display:flex;
                    align-items:center;justify-content:space-between;'>
            <span style='font-family:JetBrains Mono;font-size:11px;color:#b9cacb;
                         letter-spacing:0.07em;text-transform:uppercase;'>
                {camera} — Live Feed
            </span>
            <span style='font-size:12px;color:#b9cacb;'>{status_label}</span>
        </div>
        """, unsafe_allow_html=True)
        st.image(display_img, use_container_width=True, clamp=True)

    with col_stats:
        st.markdown(section_header("Live Counts"), unsafe_allow_html=True)

        # Count detections by class
        from collections import Counter
        counts = Counter(d["label"] for d in dets)
        icons  = {"car":"🚗","motorcycle":"🏍️","truck":"🚛","bus":"🚌","bicycle":"🚲"}
        for vc in VEHICLE_CLASSES:
            n = counts.get(vc, 0)
            st.markdown(kpi_card(vc.upper(), str(n), icons[vc]), unsafe_allow_html=True)
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        st.markdown(section_header("Detection Info"), unsafe_allow_html=True)
        st.markdown(f"""
        <div style='background:#171f33;border:1px solid #3b494b;border-radius:8px;padding:12px;
                    font-family:JetBrains Mono;font-size:11px;color:#b9cacb;line-height:1.8;'>
            Objects Detected: <span style='color:#00dbe9;'>{len(dets)}</span><br>
            Confidence ≥: <span style='color:#00dbe9;'>{conf:.2f}</span><br>
            Resolution: <span style='color:#00dbe9;'>{img_w}×{img_h}</span><br>
            Model: <span style='color:#00dbe9;'>{st.session_state.get("model","YOLOv8n")}</span>
        </div>
        """, unsafe_allow_html=True)

    # ── Detection table ────────────────────────────────────────────────────
    if dets:
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        st.markdown(section_header("Detection Results"), unsafe_allow_html=True)
        import pandas as pd
        df = pd.DataFrame(dets)[["label","conf","x","y","w","h"]]
        df.columns = ["Class","Confidence","BBox X","BBox Y","Width","Height"]
        st.dataframe(df.style.format({"Confidence": "{:.3f}"}),
                     use_container_width=True, hide_index=True)
    else:
        if not st.session_state.detection_active:
            st.info("▶ Press **Start Detection** to enable live vehicle detection overlay.")
