# 🚦 Smart Traffic Monitoring System

A production-ready Streamlit dashboard for real-time traffic monitoring, vehicle detection, violation tracking, and analytics — built with the **Kinetic Command** dark design system.

---

## ✨ Features

| Page | Description |
|------|-------------|
| **Dashboard** | Live KPI cards, traffic overview, congestion heatmap |
| **Live Monitoring** | Camera feed viewer with YOLO bounding-box overlay |
| **Traffic Analytics** | 6 interactive Plotly charts (hourly, density, speed, heatmap…) |
| **Vehicle Detection** | Upload image → detection table + confidence histogram |
| **Traffic Violations** | Violation KPIs, timeline, filterable audit table |
| **Reports** | Daily/Weekly/Monthly reports with CSV, PDF, Excel export |
| **Settings** | Confidence threshold, model, camera, notification config |

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## 📁 Project Structure

```
smart_traffic/
├── app.py                    # Entry-point, sidebar nav, header, router
├── requirements.txt
├── README.md
│
├── pages/
│   ├── live_monitoring.py    # Camera feed + YOLO detection overlay
│   ├── traffic_analytics.py  # 6 interactive Plotly charts
│   ├── vehicle_detection.py  # Image upload + detection results
│   ├── violations.py         # Violation tracking + history
│   ├── reports.py            # Report generation + multi-format export
│   └── settings.py           # Configuration panel
│
├── utils/
│   ├── styles.py             # CSS injection (Kinetic Command theme)
│   ├── charts.py             # All Plotly chart builders
│   └── data_generator.py     # Synthetic traffic data generation
│
├── assets/
│   ├── sample_detection.jpg  # YOLO val prediction frame
│   ├── sample_labels.jpg     # YOLO ground-truth labels
│   └── confusion_matrix.png  # Training confusion matrix
│
└── data/
    └── training_results.csv  # YOLO epoch-level training metrics
```

---

## 🎨 Design System — Kinetic Command

| Token | Value |
|-------|-------|
| Background | `#0b1326` |
| Surface | `#171f33` |
| Primary (Cyan) | `#00dbe9` |
| Secondary (Lime) | `#2ae500` |
| Tertiary (Amber) | `#ffba20` |
| Error (Red) | `#ffb4ab` |
| Headline Font | Geist |
| Data Font | JetBrains Mono |

---

## 🔌 Integrating Real YOLO Detections

The app is designed to accept real YOLOv8 outputs.

**Option A — CSV:** Export detections with `save_txt=True` / `save_conf=True` and pass the path to `generate_detection_table()` replacement.

**Option B — JSON:** Any YOLO API result can be serialised to JSON and loaded in `pages/vehicle_detection.py`.

**Option C — Live stream:** Replace `_simulate_detections()` in `pages/live_monitoring.py` with a real `model.predict()` call and pipe frames via `st.image()`.

---

## 📦 Dependencies

```
streamlit>=1.35.0
plotly>=5.18.0
pandas>=2.0.0
numpy>=1.24.0
opencv-python-headless>=4.8.0
Pillow>=10.0.0
reportlab>=4.0.0    # PDF export
openpyxl>=3.1.2     # Excel export
```

---

## 📸 Screenshots

The dashboard uses:
- Glassmorphism-style KPI cards with glow-on-hover
- Scanline animation on the header panel
- Pulsing status indicators
- Dark tonal layering (no traditional drop-shadows)
- Monospaced data fonts for all numeric readouts
