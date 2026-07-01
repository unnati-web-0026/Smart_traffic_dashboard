"""
utils/data_generator.py
Synthetic data generation for dashboard demonstrations.
Provides realistic traffic metrics, violations, and time-series data.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random


# ─── Vehicle Classes ─────────────────────────────────────────────────────────
VEHICLE_CLASSES = ["car", "motorcycle", "truck", "bus", "bicycle"]
VEHICLE_ICONS   = {"car": "🚗", "motorcycle": "🏍️", "truck": "🚛", "bus": "🚌", "bicycle": "🚲"}
VIOLATION_TYPES = ["Overspeed", "Signal Jump", "Wrong Lane", "No Helmet", "No Seatbelt"]
CAMERA_IDS      = [f"CAM-{i:02d}" for i in range(1, 9)]


def get_live_metrics() -> dict:
    """Return a snapshot of current traffic KPIs (randomised to simulate live data)."""
    base = {
        "total_vehicles": random.randint(1200, 1800),
        "cars":           random.randint(600, 900),
        "motorcycles":    random.randint(200, 400),
        "trucks":         random.randint(80, 180),
        "buses":          random.randint(40, 120),
        "bicycles":       random.randint(20, 80),
        "traffic_density": random.uniform(55, 85),
        "avg_speed":      random.uniform(28, 52),
        "active_cameras": random.randint(6, 8),
        "violations":     random.randint(12, 45),
        "congestion_pct": random.uniform(30, 70),
        "fps":            random.uniform(24, 30),
    }
    return base


def generate_hourly_counts(days: int = 7) -> pd.DataFrame:
    """Generate hourly vehicle counts for the past `days` days."""
    hours = []
    now = datetime.now()
    for d in range(days - 1, -1, -1):
        for h in range(24):
            ts = now - timedelta(days=d, hours=now.hour - h)
            # Rush-hour shaping
            rush = (1 + np.sin((h - 8) * np.pi / 4)) * 0.5 if 6 <= h <= 10 else \
                   (1 + np.sin((h - 17) * np.pi / 3)) * 0.5 if 16 <= h <= 20 else 0.2
            base_count = int(rush * 500 + random.randint(50, 150))
            hours.append({
                "timestamp": ts,
                "hour": h,
                "day": ts.strftime("%A"),
                "date": ts.date(),
                "total": base_count,
                "cars": int(base_count * 0.55),
                "motorcycles": int(base_count * 0.20),
                "trucks": int(base_count * 0.12),
                "buses": int(base_count * 0.08),
                "bicycles": int(base_count * 0.05),
            })
    return pd.DataFrame(hours)


def generate_speed_data(n: int = 500) -> pd.DataFrame:
    """Generate speed distribution data for detected vehicles."""
    records = []
    for _ in range(n):
        vtype = random.choices(VEHICLE_CLASSES, weights=[55, 20, 12, 8, 5])[0]
        speed_map = {"car": (35, 15), "motorcycle": (42, 18), "truck": (28, 10),
                     "bus": (30, 8), "bicycle": (15, 5)}
        mu, sigma = speed_map[vtype]
        speed = max(5, min(120, random.gauss(mu, sigma)))
        records.append({"vehicle_type": vtype, "speed_kmh": round(speed, 1),
                        "camera": random.choice(CAMERA_IDS),
                        "timestamp": datetime.now() - timedelta(minutes=random.randint(0, 1440))})
    return pd.DataFrame(records)


def generate_violations(n: int = 60) -> pd.DataFrame:
    """Generate a table of traffic violations."""
    records = []
    for i in range(n):
        vtype = random.choice(VIOLATION_TYPES)
        ts = datetime.now() - timedelta(hours=random.randint(0, 72))
        records.append({
            "id": f"VIO-{1000 + i}",
            "violation_type": vtype,
            "vehicle_type": random.choice(VEHICLE_CLASSES[:4]),
            "camera": random.choice(CAMERA_IDS),
            "speed_kmh": round(random.uniform(60, 120), 1) if vtype == "Overspeed" else None,
            "confidence": round(random.uniform(0.72, 0.99), 2),
            "timestamp": ts,
            "status": random.choice(["Pending", "Reviewed", "Resolved"]),
        })
    return pd.DataFrame(records)


def generate_congestion_heatmap() -> pd.DataFrame:
    """Generate a 24×7 congestion heatmap (hour × day-of-week)."""
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    rows = []
    for h in range(24):
        for d in days:
            # Weekdays have sharper peaks
            weekend_factor = 0.6 if d in ("Sat", "Sun") else 1.0
            if 7 <= h <= 9 or 17 <= h <= 19:
                val = random.uniform(70, 95) * weekend_factor
            elif 10 <= h <= 16:
                val = random.uniform(40, 65) * weekend_factor
            else:
                val = random.uniform(5, 30) * weekend_factor
            rows.append({"hour": h, "day": d, "congestion": round(val, 1)})
    return pd.DataFrame(rows)


def generate_detection_table(n: int = 20) -> pd.DataFrame:
    """Generate a table of detected objects for the Vehicle Detection page."""
    records = []
    for i in range(n):
        vtype = random.choices(VEHICLE_CLASSES, weights=[55, 20, 12, 8, 5])[0]
        records.append({
            "object_id": i + 1,
            "class": vtype,
            "confidence": round(random.uniform(0.60, 0.99), 3),
            "bbox_x": random.randint(10, 500),
            "bbox_y": random.randint(10, 400),
            "bbox_w": random.randint(40, 200),
            "bbox_h": random.randint(30, 150),
            "camera": random.choice(CAMERA_IDS),
        })
    return pd.DataFrame(records)


def generate_daily_report(date: datetime | None = None) -> pd.DataFrame:
    """Generate a daily traffic summary by hour."""
    if date is None:
        date = datetime.now()
    hourly = []
    for h in range(24):
        rush = max(0, 1 - abs(h - 8) / 4) + max(0, 1 - abs(h - 18) / 3)
        total = int(rush * 400 + random.randint(30, 100))
        hourly.append({
            "date": date.strftime("%Y-%m-%d"),
            "hour": f"{h:02d}:00",
            "total_vehicles": total,
            "cars": int(total * 0.55),
            "motorcycles": int(total * 0.20),
            "trucks": int(total * 0.12),
            "buses": int(total * 0.08),
            "avg_speed_kmh": round(random.uniform(25, 55), 1),
            "violations": random.randint(0, 8),
            "congestion_pct": round(rush * 70 + random.uniform(5, 20), 1),
        })
    return pd.DataFrame(hourly)
