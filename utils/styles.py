"""
utils/styles.py
Global CSS injection for the Smart Traffic Monitoring System.
Implements the Kinetic Command design system (dark navy + cyan accent).
"""

DARK_THEME_CSS = """
<style>
/* ── Google Fonts ────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ── CSS Variables (Kinetic Command palette) ─────────────────────── */
:root {
    --bg:            #0b1326;
    --surface-low:   #131b2e;
    --surface:       #171f33;
    --surface-high:  #222a3d;
    --surface-top:   #2d3449;
    --outline:       #3b494b;
    --on-surface:    #dae2fd;
    --muted:         #b9cacb;
    --cyan:          #00dbe9;
    --cyan-dim:      #00adb7;
    --cyan-glow:     rgba(0,219,233,0.15);
    --lime:          #2ae500;
    --amber:         #ffba20;
    --red:           #ffb4ab;
    --radius-sm:     4px;
    --radius-md:     8px;
    --radius-lg:     12px;
    --radius-xl:     16px;
    --font-head:     'Geist', sans-serif;
    --font-data:     'JetBrains Mono', monospace;
}

/* ── Base Reset ─────────────────────────────────────────────────── */
html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--on-surface) !important;
    font-family: var(--font-head) !important;
    -webkit-font-smoothing: antialiased;
}

/* ── Streamlit chrome ────────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Scrollbar ───────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--surface-low); }
::-webkit-scrollbar-thumb { background: var(--outline); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--cyan-dim); }

/* ── Sidebar ────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: var(--surface-low) !important;
    border-right: 1px solid var(--outline) !important;
}
[data-testid="stSidebar"] * { color: var(--on-surface) !important; }
[data-testid="stSidebarNav"] { padding-top: 0 !important; }

/* ── Main container ─────────────────────────────────────────────── */
.main .block-container {
    padding: 1rem 1.5rem !important;
    max-width: 1400px !important;
}

/* ── KPI Card ────────────────────────────────────────────────────── */
.kpi-card {
    background: var(--surface);
    border: 1px solid var(--outline);
    border-radius: var(--radius-lg);
    padding: 1rem 1.25rem;
    transition: background 0.2s, border-color 0.2s;
    position: relative;
    overflow: hidden;
}
.kpi-card:hover {
    background: var(--surface-high);
    border-color: var(--cyan-dim);
}
.kpi-card::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: var(--radius-lg);
    box-shadow: inset 0 0 0 0.5px var(--cyan);
    opacity: 0;
    transition: opacity 0.2s;
}
.kpi-card:hover::before { opacity: 0.4; }

.kpi-label {
    font-family: var(--font-data);
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.35rem;
}
.kpi-value {
    font-family: var(--font-data);
    font-size: 26px;
    font-weight: 700;
    letter-spacing: -0.04em;
    color: var(--cyan);
    line-height: 1;
}
.kpi-sub {
    font-size: 11px;
    color: var(--muted);
    margin-top: 0.3rem;
}
.kpi-icon {
    position: absolute;
    top: 0.9rem;
    right: 1rem;
    font-size: 22px;
    opacity: 0.55;
}
.kpi-delta-up   { color: var(--lime);  font-size: 11px; }
.kpi-delta-down { color: var(--red);   font-size: 11px; }

/* ── Section Header ──────────────────────────────────────────────── */
.section-header {
    font-family: var(--font-head);
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
    border-bottom: 1px solid var(--outline);
    padding-bottom: 0.5rem;
    margin-bottom: 1rem;
}

/* ── Page Header ─────────────────────────────────────────────────── */
.page-header {
    background: linear-gradient(135deg, #0d1f3c 0%, #0b2e3b 50%, #0a1a2a 100%);
    border: 1px solid var(--outline);
    border-radius: var(--radius-xl);
    padding: 1.25rem 1.75rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.page-header::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--cyan), transparent);
}
.page-title {
    font-family: var(--font-head);
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--cyan);
    margin: 0;
}
.page-subtitle {
    font-size: 13px;
    color: var(--muted);
    margin-top: 2px;
}

/* ── Status Badge ────────────────────────────────────────────────── */
.badge {
    display: inline-block;
    font-family: var(--font-data);
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: var(--radius-xl);
    border: 1px solid currentColor;
}
.badge-online  { color: var(--lime);  background: rgba(42,229,0,0.10); }
.badge-offline { color: var(--red);   background: rgba(255,180,171,0.12); }
.badge-warning { color: var(--amber); background: rgba(255,186,32,0.12); }

/* ── Pulse dot ───────────────────────────────────────────────────── */
@keyframes pulse-cyan {
    0%   { box-shadow: 0 0 0 0 rgba(0,219,233,0.5); }
    70%  { box-shadow: 0 0 0 8px rgba(0,219,233,0); }
    100% { box-shadow: 0 0 0 0 rgba(0,219,233,0); }
}
.pulse-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--lime);
    animation: pulse-cyan 2s infinite;
    vertical-align: middle;
    margin-right: 6px;
}

/* ── Scanline animation ──────────────────────────────────────────── */
@keyframes scanline {
    from { transform: translateY(-100%); }
    to   { transform: translateY(300%);  }
}
.scan-container { position: relative; overflow: hidden; }
.scan-container::after {
    content: '';
    position: absolute;
    left: 0; right: 0;
    height: 3px;
    background: linear-gradient(to bottom, transparent, rgba(0,219,233,0.15), transparent);
    animation: scanline 4s linear infinite;
}

/* ── Buttons ─────────────────────────────────────────────────────── */
.stButton > button {
    background: transparent !important;
    border: 1px solid var(--cyan) !important;
    color: var(--cyan) !important;
    font-family: var(--font-data) !important;
    font-size: 11px !important;
    font-weight: 500 !important;
    letter-spacing: 0.07em !important;
    border-radius: var(--radius-md) !important;
    transition: background 0.2s, color 0.2s !important;
}
.stButton > button:hover {
    background: var(--cyan) !important;
    color: #002022 !important;
}

/* ── Slider ──────────────────────────────────────────────────────── */
.stSlider [data-baseweb="slider"] { padding: 0 !important; }
.stSlider [role="slider"] { background: var(--cyan) !important; }

/* ── Selectbox / Input ───────────────────────────────────────────── */
.stSelectbox > div > div,
.stTextInput > div > div > input {
    background: var(--surface-high) !important;
    border-color: var(--outline) !important;
    color: var(--on-surface) !important;
    border-radius: var(--radius-sm) !important;
}

/* ── Metric widget override ──────────────────────────────────────── */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--outline);
    border-radius: var(--radius-lg);
    padding: 0.8rem 1rem;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 11px !important; }
[data-testid="stMetricValue"] {
    color: var(--cyan) !important;
    font-family: var(--font-data) !important;
    font-size: 24px !important;
    font-weight: 700 !important;
}

/* ── Progress bar ────────────────────────────────────────────────── */
.stProgress > div > div > div > div {
    background: var(--cyan) !important;
}

/* ── Dataframe ───────────────────────────────────────────────────── */
[data-testid="stDataFrame"] { border: 1px solid var(--outline); border-radius: var(--radius-md); }

/* ── Tabs ────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface-low) !important;
    border-radius: var(--radius-md);
    gap: 4px;
    border-bottom: 1px solid var(--outline);
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--muted) !important;
    font-family: var(--font-data) !important;
    font-size: 11px !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    border-radius: var(--radius-md) !important;
}
.stTabs [aria-selected="true"] {
    background: var(--cyan-glow) !important;
    color: var(--cyan) !important;
    border-bottom: 2px solid var(--cyan) !important;
}

/* ── Info / Success / Warning / Error boxes ──────────────────────── */
.stAlert { border-radius: var(--radius-md) !important; border-left: 3px solid var(--cyan) !important; }
</style>
"""


def inject_css() -> None:
    """Inject all custom CSS into the Streamlit app."""
    import streamlit as st
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)


def kpi_card(label: str, value: str, icon: str = "📊",
             sub: str = "", delta: str = "", delta_up: bool = True) -> str:
    """Return HTML for a single KPI card."""
    delta_cls  = "kpi-delta-up" if delta_up else "kpi-delta-down"
    delta_html = f'<div class="{delta_cls}">{delta}</div>' if delta else ""
    sub_html   = f'<div class="kpi-sub">{sub}</div>'       if sub   else ""
    return f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {sub_html}
        {delta_html}
    </div>
    """


def section_header(title: str) -> str:
    return f'<div class="section-header">{title}</div>'


def page_header(title: str, subtitle: str = "") -> str:
    sub = f'<div class="page-subtitle">{subtitle}</div>' if subtitle else ""
    return f"""
    <div class="page-header scan-container">
        <div class="page-title">⬡ {title}</div>
        {sub}
    </div>
    """


def status_badge(online: bool = True) -> str:
    cls  = "badge-online"  if online else "badge-offline"
    text = "● Online"      if online else "○ Offline"
    return f'<span class="badge {cls}">{text}</span>'
