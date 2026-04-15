"""
app.py
======
Digital Knowledge Twin for Spacecraft Manufacturing and Quality Assurance
Main Streamlit entry point — renders the Executive Overview page.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from modules.data_loader import load_all, get_kpis
from modules.analytics import (
    defect_frequency_by_subsystem, severity_histogram,
    defect_timeline, pass_fail_pie, executive_kpi_gauge,
    top_risky_components,
)
from modules.rule_engine import evaluate_all_defects

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Spacecraft Digital Knowledge Twin",
    page_icon="🛸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── GLOBAL CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    [data-testid="metric-container"]   { background-color: #161b22; border-radius: 8px; padding: 12px; }
    .stMetric label  { color: #8b949e !important; font-size: 13px; }
    .stMetric div    { color: #e6edf3 !important; }
    h1, h2, h3       { color: #58a6ff !important; }
    .stAlert         { border-radius: 8px; }
    div[data-testid="stVerticalBlock"] > div { border-radius: 8px; }
    .sidebar-title   { color: #58a6ff; font-size: 20px; font-weight: bold; }
    .kpi-card        { background: #161b22; border: 1px solid #30363d;
                       border-radius: 10px; padding: 16px; text-align: center; }
    .critical-badge  { background: #3d0f0f; color: #f85149; border-radius: 4px;
                       padding: 2px 8px; font-weight: bold; font-size: 12px; }
</style>
""", unsafe_allow_html=True)


# ── DATA LOADING ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    return load_all()

data = load_data()
defect_logs         = data["defect_logs"]
manufacturing_steps = data["manufacturing_steps"]
compliance_rules    = data["compliance_rules"]
subsystem_metadata  = data["subsystem_metadata"]
kpis                = get_kpis(defect_logs, manufacturing_steps)


# ── SIDEBAR ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛸 Spacecraft Knowledge Twin")
    st.markdown("---")
    st.markdown("**Navigation**")
    st.page_link("app.py",                                    label="🏠 Executive Overview",       icon="📊")
    st.page_link("pages/1_manufacturing_workflow.py",          label="🏭 Manufacturing Workflow",    icon="⚙️")
    st.page_link("pages/2_defect_analytics.py",                label="🔴 Defect Analytics",          icon="🔬")
    st.page_link("pages/3_compliance_monitor.py",              label="📋 Compliance Monitor",        icon="✅")
    st.page_link("pages/4_knowledge_graph.py",                 label="🕸️ Knowledge Graph",           icon="🕸️")
    st.page_link("pages/5_qa_assistant.py",                    label="🤖 QA Assistant",              icon="💬")
    st.page_link("pages/6_report_export.py",                   label="📄 Report Export",             icon="📄")
    st.markdown("---")
    st.markdown("**System Status**")
    st.success("✅ Data Pipeline: Active")
    st.success("✅ Rule Engine: Running")
    st.success("✅ Knowledge Graph: Built")
    st.markdown("---")
    st.caption("v1.0 | AS9100D | NASA-STD-5019")


# ── PAGE HEADER ─────────────────────────────────────────────────────────────────
st.markdown("# 🛸 Digital Knowledge Twin")
st.markdown("### Spacecraft Manufacturing & Quality Assurance — Executive Overview")
st.markdown("---")

# ── CRITICAL ALERTS ─────────────────────────────────────────────────────────────
critical_open = defect_logs[
    (defect_logs["severity_label"] == "CRITICAL") & (defect_logs["status"] == "Open")
]
if not critical_open.empty:
    st.error(
        f"🚨 **{len(critical_open)} CRITICAL DEFECTS OPEN** — "
        + ", ".join(critical_open["component"].tolist())
    )

escalated = defect_logs[defect_logs["resolution_status"] == "Escalated"]
if not escalated.empty:
    st.warning(
        f"⚠️ **{len(escalated)} ESCALATED CASES** requiring chief engineer review"
    )

# ── KPI ROW 1 ────────────────────────────────────────────────────────────────────
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Total Defects",       kpis["total_defects"],    delta=None)
with col2:
    st.metric("Critical Defects",    kpis["critical_defects"],
              delta=f"{kpis['critical_defects']} Open", delta_color="inverse")
with col3:
    st.metric("Escalated Cases",     kpis["escalated_count"],
              delta="Needs Review", delta_color="inverse")
with col4:
    st.metric("Pass Rate",           f"{kpis['pass_rate']}%",
              delta=f"{kpis['failed_steps']} steps failed", delta_color="inverse")
with col5:
    st.metric("Avg Severity Score",  kpis["avg_severity"],
              delta="Threshold: 8", delta_color="normal")

st.markdown("---")

# ── GAUGES ────────────────────────────────────────────────────────────────────────
col_g1, col_g2, col_g3 = st.columns(3)
with col_g1:
    st.plotly_chart(
        executive_kpi_gauge(kpis["pass_rate"], "Manufacturing Pass Rate %"),
        use_container_width=True
    )
with col_g2:
    compliance_rate = round(
        len(compliance_rules[compliance_rules["current_status"] == "Compliant"])
        / len(compliance_rules) * 100, 1
    )
    st.plotly_chart(
        executive_kpi_gauge(compliance_rate, "Compliance Rate %"),
        use_container_width=True
    )
with col_g3:
    resolution_rate = round(
        kpis["resolved_defects"] / kpis["total_defects"] * 100, 1
    )
    st.plotly_chart(
        executive_kpi_gauge(resolution_rate, "Defect Resolution Rate %"),
        use_container_width=True
    )

# ── CHARTS ROW ────────────────────────────────────────────────────────────────────
col_c1, col_c2 = st.columns(2)
with col_c1:
    st.plotly_chart(defect_frequency_by_subsystem(defect_logs), use_container_width=True)
with col_c2:
    st.plotly_chart(pass_fail_pie(manufacturing_steps), use_container_width=True)

col_c3, col_c4 = st.columns(2)
with col_c3:
    st.plotly_chart(defect_timeline(defect_logs), use_container_width=True)
with col_c4:
    st.plotly_chart(top_risky_components(defect_logs), use_container_width=True)

# ── SUBSYSTEM STATUS TABLE ─────────────────────────────────────────────────────────
st.markdown("### 🛰️ Subsystem Status Overview")
status_color_map = {"Cleared": "🟢", "Conditional": "🟡", "Under Review": "🟠", "Hold": "🔴"}
sub_display = subsystem_metadata[
    ["subsystem_name", "responsible_engineer", "criticality_level", "status", "last_review_date"]
].copy()
sub_display["Status"] = sub_display["status"].map(lambda s: f"{status_color_map.get(s, '⚪')} {s}")
st.dataframe(sub_display.drop(columns=["status"]), use_container_width=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Digital Knowledge Twin | Spacecraft QA Division | "
    "Standards: AS9100D · NASA-STD-5019 · MIL-STD-810 · IEC 62133 | "
    "© 2024 QA Engineering Team"
)
