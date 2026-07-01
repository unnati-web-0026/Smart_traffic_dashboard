"""
pages/reports.py
Generates daily / weekly / monthly traffic reports with downloadable CSV, PDF, and Excel.
"""

import streamlit as st
import pandas as pd
import io
import os
from datetime import datetime, timedelta
import plotly.express as px
from utils.styles        import page_header, section_header, kpi_card
from utils.data_generator import generate_daily_report, generate_violations


def _make_pdf(df: pd.DataFrame, title: str) -> bytes:
    """Generate a simple PDF report using ReportLab."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus      import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles    import getSampleStyleSheet
        from reportlab.lib           import colors

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=36, rightMargin=36,
                                topMargin=48, bottomMargin=36)
        styles = getSampleStyleSheet()
        story  = []

        story.append(Paragraph(title, styles["Heading1"]))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                               styles["Normal"]))
        story.append(Spacer(1, 12))

        data = [df.columns.tolist()] + df.astype(str).values.tolist()
        tbl  = Table(data, repeatRows=1)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#00dbe9")),
            ("TEXTCOLOR",  (0,0), (-1,0), colors.black),
            ("FONTSIZE",   (0,0), (-1,-1), 8),
            ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
            ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f0f8ff")]),
        ]))
        story.append(tbl)
        doc.build(story)
        return buf.getvalue()
    except ImportError:
        return b""


def _make_excel(df: pd.DataFrame, title: str) -> bytes:
    """Generate an Excel file with openpyxl."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Report", index=False)
        ws   = writer.sheets["Report"]
        # Basic header colour
        from openpyxl.styles import PatternFill, Font
        fill  = PatternFill(start_color="00DBE9", end_color="00DBE9", fill_type="solid")
        font  = Font(bold=True, color="002022")
        for cell in ws[1]:
            cell.fill = fill
            cell.font = font
    return buf.getvalue()


def render():
    st.markdown(page_header("Reports",
        "Generate and export traffic reports (CSV / PDF / Excel)"),
        unsafe_allow_html=True)

    # ── Report type selector ──────────────────────────────────────────────
    rtype = st.radio("Report Period", ["Daily", "Weekly", "Monthly"],
                     horizontal=True)

    if rtype == "Daily":
        sel_date = st.date_input("Select Date", value=datetime.today())
        days = 1
        title = f"Daily Traffic Report – {sel_date}"
    elif rtype == "Weekly":
        weeks_ago = st.slider("Weeks ago", 0, 12, 0)
        days = 7
        sel_date  = datetime.today() - timedelta(weeks=weeks_ago)
        title = f"Weekly Traffic Report – w/e {sel_date.strftime('%Y-%m-%d')}"
    else:
        months_ago = st.slider("Months ago", 0, 12, 0)
        days = 30
        sel_date   = datetime.today() - timedelta(days=months_ago*30)
        title = f"Monthly Traffic Report – {sel_date.strftime('%B %Y')}"

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Generate report data ──────────────────────────────────────────────
    day_df  = generate_daily_report(datetime.combine(sel_date, datetime.min.time())
                                    if hasattr(sel_date, "year") else datetime.today())
    if days > 1:
        frames = [generate_daily_report(datetime.today() - timedelta(days=d))
                  for d in range(days)]
        report_df = pd.concat(frames, ignore_index=True)
    else:
        report_df = day_df

    # ── Summary KPIs ──────────────────────────────────────────────────────
    st.markdown(section_header("Report Summary"), unsafe_allow_html=True)
    tot  = report_df["total_vehicles"].sum()
    viol = report_df["violations"].sum()
    spd  = report_df["avg_speed_kmh"].mean()
    cong = report_df["congestion_pct"].mean()

    kc = st.columns(4)
    for col, (lbl, val, ico) in zip(kc, [
        ("Total Vehicles", f"{tot:,}",      "🚦"),
        ("Total Violations", f"{viol}",     "⚠️"),
        ("Avg Speed (km/h)", f"{spd:.1f}",  "⚡"),
        ("Avg Congestion",  f"{cong:.1f}%", "🔴"),
    ]):
        with col:
            st.markdown(kpi_card(lbl, val, ico), unsafe_allow_html=True)

    # ── Chart preview ─────────────────────────────────────────────────────
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown(section_header("Visual Summary"), unsafe_allow_html=True)
    fig = px.bar(day_df, x="hour", y="total_vehicles",
                 color_discrete_sequence=["#00dbe9"])
    fig.update_layout(paper_bgcolor="#0b1326", plot_bgcolor="#0b1326",
                      font=dict(color="#b9cacb"), height=280,
                      margin=dict(l=40,r=20,t=30,b=40),
                      xaxis=dict(gridcolor="#222a3d", title="Hour"),
                      yaxis=dict(gridcolor="#222a3d", title="Vehicles"),
                      title=dict(text="Hourly Vehicle Count",
                                 font=dict(color="#00dbe9", size=13)))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── Data table ────────────────────────────────────────────────────────
    with st.expander("📋 View Full Report Data"):
        st.dataframe(report_df, use_container_width=True, hide_index=True)

    # ── Download buttons ──────────────────────────────────────────────────
    st.markdown(section_header("Export"), unsafe_allow_html=True)
    dl1, dl2, dl3 = st.columns(3)

    with dl1:
        csv_bytes = report_df.to_csv(index=False).encode()
        st.download_button("⬇ Download CSV", csv_bytes,
                           f"report_{rtype.lower()}.csv", "text/csv",
                           use_container_width=True)

    with dl2:
        pdf_bytes = _make_pdf(report_df.head(50), title)
        if pdf_bytes:
            st.download_button("⬇ Download PDF", pdf_bytes,
                               f"report_{rtype.lower()}.pdf", "application/pdf",
                               use_container_width=True)
        else:
            st.info("Install **reportlab** for PDF export.")

    with dl3:
        xlsx_bytes = _make_excel(report_df, title)
        st.download_button("⬇ Download Excel", xlsx_bytes,
                           f"report_{rtype.lower()}.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           use_container_width=True)
