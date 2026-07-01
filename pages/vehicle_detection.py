"""
pages/vehicle_detection.py
Upload an image, run simulated YOLO detection, display results,
and allow export of the detection table.
"""

import streamlit as st
import numpy as np
import cv2
import os
import json
import random
from PIL import Image
import pandas as pd
from utils.styles        import page_header, section_header, kpi_card
from utils.data_generator import generate_detection_table, VEHICLE_CLASSES


_ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

_BOX_COLORS = {
    "car":        (0, 219, 233),
    "motorcycle": (42, 229, 0),
    "truck":      (32, 186, 255),
    "bus":        (171, 180, 255),
    "bicycle":    (125, 244, 125),
}


def _overlay_boxes(img: np.ndarray, df: pd.DataFrame) -> np.ndarray:
    out = img.copy()
    h, w = out.shape[:2]
    for _, row in df.iterrows():
        cls   = row["class"]
        conf  = row["confidence"]
        bx    = min(int(row["bbox_x"]), w - 2)
        by    = min(int(row["bbox_y"]), h - 2)
        bw    = min(int(row["bbox_w"]), w - bx - 1)
        bh    = min(int(row["bbox_h"]), h - by - 1)
        color = _BOX_COLORS.get(cls, (0, 219, 233))
        cv2.rectangle(out, (bx, by), (bx+bw, by+bh), color, 2)
        label = f"{cls} {conf:.2f}"
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
        cv2.rectangle(out, (bx, by - th - 6), (bx + tw + 4, by), color, -1)
        cv2.putText(out, label, (bx+2, by-3),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (10, 19, 38), 1, cv2.LINE_AA)
    return out


def render():
    st.markdown(page_header("Vehicle Detection",
        "Upload an image for YOLO-powered object detection analysis"),
        unsafe_allow_html=True)

    # ── Upload ────────────────────────────────────────────────────────────
    uploaded = st.file_uploader(
        "Upload traffic image (JPG / PNG)",
        type=["jpg","jpeg","png"],
        help="Accepts any road / traffic scene image.",
    )

    conf_thresh = st.session_state.get("conf_threshold", 0.50)

    # ── Select source ─────────────────────────────────────────────────────
    sample_path = os.path.join(_ASSETS, "sample_detection.jpg")
    label_path  = os.path.join(_ASSETS, "sample_labels.jpg")

    if uploaded:
        pil = Image.open(uploaded).convert("RGB")
        original = np.array(pil)
        st.toast("Image uploaded – running detection …", icon="🔍")
    elif os.path.exists(sample_path):
        original = cv2.cvtColor(cv2.imread(sample_path), cv2.COLOR_BGR2RGB)
    else:
        original = np.zeros((480, 640, 3), dtype=np.uint8)

    img_h, img_w = original.shape[:2]

    # ── Generate detections ───────────────────────────────────────────────
    det_df = generate_detection_table(random.randint(10, 22))
    # Clamp bbox to image bounds
    det_df["bbox_x"] = det_df["bbox_x"].clip(0, img_w - 60)
    det_df["bbox_y"] = det_df["bbox_y"].clip(0, img_h - 40)
    det_df["bbox_w"] = det_df["bbox_w"].clip(30, img_w // 4)
    det_df["bbox_h"] = det_df["bbox_h"].clip(20, img_h // 4)

    filtered = det_df[det_df["confidence"] >= conf_thresh].copy()
    processed = _overlay_boxes(original, filtered)

    # ── Image columns ─────────────────────────────────────────────────────
    st.markdown(section_header("Original  ↔  Processed"), unsafe_allow_html=True)
    img_l, img_r = st.columns(2)
    with img_l:
        st.markdown('<p style="color:#b9cacb;font-size:12px;">Original</p>',
                    unsafe_allow_html=True)
        st.image(original, use_container_width=True)
    with img_r:
        if os.path.exists(label_path) and not uploaded:
            # Show the real YOLO val prediction image as "processed"
            pred = cv2.cvtColor(cv2.imread(label_path), cv2.COLOR_BGR2RGB)
            st.markdown('<p style="color:#b9cacb;font-size:12px;">YOLO Predictions (val set)</p>',
                        unsafe_allow_html=True)
            st.image(pred, use_container_width=True)
        else:
            st.markdown('<p style="color:#b9cacb;font-size:12px;">Processed (simulated detection)</p>',
                        unsafe_allow_html=True)
            st.image(processed, use_container_width=True)

    # ── Detection Summary KPIs ────────────────────────────────────────────
    st.markdown(section_header("Detection Summary"), unsafe_allow_html=True)
    counts = filtered["class"].value_counts()
    icons  = {"car":"🚗","motorcycle":"🏍️","truck":"🚛","bus":"🚌","bicycle":"🚲"}
    kpi_cols = st.columns(6)
    with kpi_cols[0]:
        st.markdown(kpi_card("TOTAL OBJECTS", str(len(filtered)), "🎯"), unsafe_allow_html=True)
    for i, vc in enumerate(VEHICLE_CLASSES):
        with kpi_cols[i+1]:
            st.markdown(kpi_card(vc.upper(), str(counts.get(vc, 0)), icons[vc]),
                        unsafe_allow_html=True)

    # ── Detection table ────────────────────────────────────────────────────
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown(section_header("Detection Results Table"), unsafe_allow_html=True)

    display_df = filtered[["object_id","class","confidence","bbox_x","bbox_y","bbox_w","bbox_h","camera"]].copy()
    display_df.columns = ["ID","Class","Confidence","X","Y","W","H","Camera"]

    st.dataframe(display_df.style
                 .format({"Confidence": "{:.3f}"})
                 .background_gradient(subset=["Confidence"],
                                      cmap="YlOrRd", vmin=0.5, vmax=1.0),
                 use_container_width=True, hide_index=True)

    # ── Downloads ─────────────────────────────────────────────────────────
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    dl1, dl2 = st.columns(2)
    with dl1:
        csv_bytes = display_df.to_csv(index=False).encode()
        st.download_button("⬇ Download CSV", csv_bytes,
                           "detections.csv", "text/csv", use_container_width=True)
    with dl2:
        json_str  = display_df.to_json(orient="records", indent=2)
        st.download_button("⬇ Download JSON", json_str.encode(),
                           "detections.json", "application/json", use_container_width=True)

    # ── Confidence histogram ───────────────────────────────────────────────
    with st.expander("📊 Confidence Score Distribution"):
        import plotly.express as px
        fig = px.histogram(filtered, x="confidence", color="class", nbins=20,
                           color_discrete_sequence=["#00dbe9","#2ae500","#ffba20","#ffb4ab","#7df4ff"],
                           barmode="overlay")
        fig.update_layout(paper_bgcolor="#0b1326", plot_bgcolor="#0b1326",
                          font=dict(color="#b9cacb"), height=280,
                          margin=dict(l=40,r=20,t=20,b=40))
        fig.update_xaxes(gridcolor="#222a3d")
        fig.update_yaxes(gridcolor="#222a3d")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
