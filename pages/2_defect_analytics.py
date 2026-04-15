"""
pages/2_defect_analytics.py
============================
Defect Analytics — subsystem heatmaps, severity distributions, recurring issues, timelines.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all
from modules.analytics import (
    defect_frequency_by_subsystem, severity_histogram, defect_timeline,
    recurring_defects_chart, defect_type_sunburst, subsystem_defect_heatmap,
    top_risky_components, unresolved_escalations,
)

st.set_page_config(page_title="Defect Analytics", page_icon="🔬", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

data    = load_data()
defects = data["defect_logs"]

st.markdown("# 🔬 Defect Analytics Dashboard")
st.markdown("Deep-dive into defect patterns, recurrence, severity, and subsystem risk.")
st.markdown("---")

# ── FILTERS ─────────────────────────────────────────────────────────────────────
with st.expander("🎛️ Filters", expanded=False):
    col1, col2, col3 = st.columns(3)
    with col1:
        subsystems = ["All"] + sorted(defects["subsystem"].unique().tolist())
        selected_sub = st.selectbox("Subsystem", subsystems)
    with col2:
        severities = ["All"] + sorted(defects["severity_label"].unique().tolist())
        selected_sev = st.selectbox("Severity", severities)
    with col3:
        statuses = ["All"] + sorted(defects["status"].unique().tolist())
        selected_status = st.selectbox("Status", statuses)

filtered = defects.copy()
if selected_sub != "All":
    filtered = filtered[filtered["subsystem"] == selected_sub]
if selected_sev != "All":
    filtered = filtered[filtered["severity_label"] == selected_sev]
if selected_status != "All":
    filtered = filtered[filtered["status"] == selected_status]

st.info(f"Showing **{len(filtered)}** defect records after filtering.")

# ── CHARTS ROW 1 ───────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(defect_frequency_by_subsystem(filtered), use_container_width=True)
with col_b:
    st.plotly_chart(severity_histogram(filtered), use_container_width=True)

# ── CHARTS ROW 2 ───────────────────────────────────────────────────────────────
col_c, col_d = st.columns(2)
with col_c:
    st.plotly_chart(defect_timeline(filtered), use_container_width=True)
with col_d:
    st.plotly_chart(recurring_defects_chart(filtered), use_container_width=True)

# ── HEATMAP ─────────────────────────────────────────────────────────────────────
st.markdown("### 🌡️ Subsystem × Defect Type Severity Heatmap")
st.plotly_chart(subsystem_defect_heatmap(filtered), use_container_width=True)

# ── SUNBURST ─────────────────────────────────────────────────────────────────────
col_e, col_f = st.columns(2)
with col_e:
    st.markdown("### 🌀 Defect Hierarchy")
    st.plotly_chart(defect_type_sunburst(filtered), use_container_width=True)
with col_f:
    st.markdown("### ⚠️ Top Risky Components")
    st.plotly_chart(top_risky_components(filtered), use_container_width=True)

# ── UNRESOLVED ESCALATIONS ───────────────────────────────────────────────────────
st.markdown("### 🚨 Unresolved Escalations")
unresolved = unresolved_escalations(filtered)
if unresolved.empty:
    st.success("✅ No unresolved escalations in current filter.")
else:
    st.error(f"**{len(unresolved)} unresolved escalation(s) require immediate attention.**")
    st.dataframe(unresolved, use_container_width=True)

# ── RAW DATA ─────────────────────────────────────────────────────────────────────
st.markdown("### 📋 Full Defect Log")
with st.expander("View Raw Defect Log"):
    st.dataframe(
        filtered.sort_values("severity_score", ascending=False),
        use_container_width=True,
    )
    csv = filtered.to_csv(index=False).encode()
    st.download_button("⬇️ Download CSV", csv, "defect_log_filtered.csv", "text/csv")
