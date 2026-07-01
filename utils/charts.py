"""
utils/charts.py
Plotly chart builders with the Kinetic Command dark theme applied.
All charts are interactive and use the shared colour palette.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


# ── Shared layout defaults ────────────────────────────────────────────────────
_BG       = "#0b1326"
_PAPER    = "#0b1326"
_SURFACE  = "#171f33"
_CYAN     = "#00dbe9"
_LIME     = "#2ae500"
_AMBER    = "#ffba20"
_RED      = "#ffb4ab"
_MUTED    = "#b9cacb"
_GRID     = "#222a3d"
_FONT     = "Geist, sans-serif"
_MONO     = "JetBrains Mono, monospace"

_COLOR_SEQ = [_CYAN, _LIME, _AMBER, _RED, "#7df4ff", "#79ff5b", "#ffdea8"]

_BASE_LAYOUT = dict(
    paper_bgcolor=_PAPER,
    plot_bgcolor=_BG,
    font=dict(family=_FONT, color=_MUTED, size=12),
    margin=dict(l=40, r=20, t=40, b=40),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11, color=_MUTED)),
    xaxis=dict(gridcolor=_GRID, linecolor=_GRID, tickfont=dict(family=_MONO, size=10, color=_MUTED)),
    yaxis=dict(gridcolor=_GRID, linecolor=_GRID, tickfont=dict(family=_MONO, size=10, color=_MUTED)),
    hoverlabel=dict(bgcolor=_SURFACE, font_family=_MONO, font_size=12),
    colorway=_COLOR_SEQ,
)


def _apply_base(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(title=dict(text=title, font=dict(size=14, color=_CYAN, family=_FONT)),
                      **_BASE_LAYOUT)
    return fig


# ── 1. Vehicle count by hour (multi-line) ─────────────────────────────────────
def hourly_vehicle_chart(df: pd.DataFrame) -> go.Figure:
    """Line chart of vehicle counts per hour across vehicle types."""
    cols   = ["cars", "motorcycles", "trucks", "buses", "bicycles"]
    colors = [_CYAN, _LIME, _AMBER, _RED, "#7df4ff"]
    fig    = go.Figure()

    agg = df.groupby("hour")[cols].mean().reset_index()

    for col, color in zip(cols, colors):
        fig.add_trace(go.Scatter(
            x=agg["hour"], y=agg[col].round(0),
            mode="lines", name=col.capitalize(),
            line=dict(width=2, color=color),
            fill="tozeroy",
            fillcolor=color.replace(")", ",0.05)").replace("rgb", "rgba") if "rgb" in color
                       else f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.05)",
        ))

    fig.update_xaxes(title_text="Hour of Day", dtick=2)
    fig.update_yaxes(title_text="Avg Count")
    return _apply_base(fig, "Vehicle Count by Hour")


# ── 2. Traffic density over time ──────────────────────────────────────────────
def density_timeline_chart(df: pd.DataFrame) -> go.Figure:
    """Area chart of total traffic over time (last 7 days)."""
    ts_df = df.groupby("timestamp")["total"].sum().reset_index().sort_values("timestamp")
    ts_df = ts_df.tail(168)  # last 7 days × 24 h

    fig = go.Figure(go.Scatter(
        x=ts_df["timestamp"], y=ts_df["total"],
        mode="lines", fill="tozeroy",
        line=dict(color=_CYAN, width=2),
        fillcolor=f"rgba(0,219,233,0.08)",
        name="Total Vehicles",
    ))
    fig.update_xaxes(title_text="Date/Time")
    fig.update_yaxes(title_text="Vehicles")
    return _apply_base(fig, "Traffic Density Over Time")


# ── 3. Vehicle type distribution (donut) ──────────────────────────────────────
def vehicle_type_donut(metrics: dict) -> go.Figure:
    """Donut chart of vehicle type breakdown."""
    labels = ["Cars", "Motorcycles", "Trucks", "Buses", "Bicycles"]
    values = [
        metrics.get("cars", 600),
        metrics.get("motorcycles", 250),
        metrics.get("trucks", 120),
        metrics.get("buses", 80),
        metrics.get("bicycles", 40),
    ]
    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.62,
        marker=dict(colors=_COLOR_SEQ, line=dict(color=_BG, width=2)),
        textfont=dict(family=_MONO, size=11),
        hovertemplate="<b>%{label}</b><br>%{value} vehicles<br>%{percent}<extra></extra>",
    ))
    total = sum(values)
    fig.add_annotation(text=f"<b>{total:,}</b><br>TOTAL",
                       x=0.5, y=0.5, showarrow=False,
                       font=dict(size=16, color=_CYAN, family=_MONO))
    return _apply_base(fig, "Vehicle Type Distribution")


# ── 4. Peak traffic periods (bar heatmap by day + period) ────────────────────
def peak_traffic_bar(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart – morning / afternoon / evening / night totals by day."""
    df = df.copy()
    def period(h):
        if   h < 6:  return "Night"
        elif h < 12: return "Morning"
        elif h < 18: return "Afternoon"
        else:         return "Evening"

    df["period"] = df["hour"].apply(period)
    agg = df.groupby(["day", "period"])["total"].sum().reset_index()
    order = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    porder = ["Morning","Afternoon","Evening","Night"]
    agg["day"] = pd.Categorical(agg["day"], categories=order, ordered=True)
    agg = agg.sort_values("day")

    fig = px.bar(agg, x="day", y="total", color="period",
                 barmode="group", color_discrete_map={
                     "Morning": _CYAN, "Afternoon": _LIME,
                     "Evening": _AMBER, "Night": "#555e70"})
    fig.update_layout(bargap=0.15, bargroupgap=0.05)
    fig.update_xaxes(title_text="Day of Week")
    fig.update_yaxes(title_text="Total Vehicles")
    return _apply_base(fig, "Peak Traffic Periods")


# ── 5. Speed analysis (violin) ────────────────────────────────────────────────
def speed_violin_chart(df: pd.DataFrame) -> go.Figure:
    """Violin chart of speed distribution per vehicle type."""
    colors = {
        "car": _CYAN, "motorcycle": _LIME,
        "truck": _AMBER, "bus": _RED, "bicycle": "#7df4ff"
    }
    fig = go.Figure()
    for vtype, grp in df.groupby("vehicle_type"):
        fig.add_trace(go.Violin(
            y=grp["speed_kmh"], name=vtype.capitalize(),
            box_visible=True, meanline_visible=True,
            line_color=colors.get(vtype, _CYAN),
            fillcolor=f"rgba({int(colors.get(vtype,_CYAN)[1:3],16)},"
                      f"{int(colors.get(vtype,_CYAN)[3:5],16)},"
                      f"{int(colors.get(vtype,_CYAN)[5:7],16)},0.15)",
        ))
    fig.update_yaxes(title_text="Speed (km/h)")
    return _apply_base(fig, "Speed Distribution by Vehicle Type")


# ── 6. Congestion heatmap ─────────────────────────────────────────────────────
def congestion_heatmap(df: pd.DataFrame) -> go.Figure:
    """2-D heatmap – hour of day vs day of week."""
    pivot = df.pivot(index="hour", columns="day", values="congestion")
    day_order = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    pivot = pivot.reindex(columns=[d for d in day_order if d in pivot.columns])

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=[f"{h:02d}:00" for h in pivot.index],
        colorscale=[[0, _SURFACE], [0.4, _CYAN], [0.7, _AMBER], [1.0, _RED]],
        hovertemplate="Day: %{x}<br>Hour: %{y}<br>Congestion: %{z:.1f}%<extra></extra>",
        colorbar=dict(
            title=dict(text="Congestion %",
                       font=dict(color=_MUTED, family=_FONT, size=11)),
            tickfont=dict(color=_MUTED, family=_MONO, size=10),
            outlinecolor=_GRID, outlinewidth=1,
        ),
    ))
    fig.update_xaxes(side="top")
    fig.update_yaxes(autorange="reversed")
    return _apply_base(fig, "Congestion Heatmap (Hour × Day)")


# ── 7. Training metrics chart (from results.csv) ──────────────────────────────
def training_metrics_chart(csv_path: str) -> go.Figure:
    """Multi-line chart of YOLO training metrics over epochs."""
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()

    fig = make_subplots(rows=2, cols=2,
                        subplot_titles=["mAP@50", "mAP@50-95", "Box Loss", "Class Loss"],
                        shared_xaxes=False)
    kw = lambda r,c: dict(row=r, col=c)

    fig.add_trace(go.Scatter(x=df["epoch"], y=df["metrics/mAP50(B)"],
                             line=dict(color=_CYAN), name="mAP50"), **kw(1,1))
    fig.add_trace(go.Scatter(x=df["epoch"], y=df["metrics/mAP50-95(B)"],
                             line=dict(color=_LIME), name="mAP50-95"), **kw(1,2))
    fig.add_trace(go.Scatter(x=df["epoch"], y=df["train/box_loss"],
                             line=dict(color=_AMBER), name="Train Box Loss"), **kw(2,1))
    fig.add_trace(go.Scatter(x=df["epoch"], y=df["val/box_loss"],
                             line=dict(color=_AMBER, dash="dash"), name="Val Box Loss"), **kw(2,1))
    fig.add_trace(go.Scatter(x=df["epoch"], y=df["train/cls_loss"],
                             line=dict(color=_RED), name="Train Cls Loss"), **kw(2,2))

    fig.update_layout(
        paper_bgcolor=_PAPER, plot_bgcolor=_BG,
        font=dict(family=_FONT, color=_MUTED),
        margin=dict(l=40, r=20, t=60, b=40),
        title=dict(text="YOLO Training Metrics", font=dict(size=14, color=_CYAN)),
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=_MUTED, size=11)),
    )
    for ax in fig.select_xaxes():
        ax.update(gridcolor=_GRID, linecolor=_GRID,
                  tickfont=dict(family=_MONO, size=10))
    for ax in fig.select_yaxes():
        ax.update(gridcolor=_GRID, linecolor=_GRID,
                  tickfont=dict(family=_MONO, size=10))
    for ann in fig.layout.annotations:
        ann.font = dict(color=_MUTED, size=12, family=_FONT)

    return fig


# ── 8. Violation breakdown (horizontal bar) ────────────────────────────────────
def violation_bar(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar of violations by type."""
    counts = df["violation_type"].value_counts().reset_index()
    counts.columns = ["type", "count"]
    colors_map = {"Overspeed": _RED, "Signal Jump": _AMBER, "Wrong Lane": _CYAN,
                  "No Helmet": _LIME, "No Seatbelt": "#7df4ff"}

    fig = go.Figure(go.Bar(
        y=counts["type"], x=counts["count"],
        orientation="h",
        marker_color=[colors_map.get(t, _CYAN) for t in counts["type"]],
        text=counts["count"], textposition="outside",
        textfont=dict(family=_MONO, size=12, color=_MUTED),
    ))
    fig.update_xaxes(title_text="Count", showgrid=True)
    fig.update_yaxes(showgrid=False)
    return _apply_base(fig, "Violations by Type")
