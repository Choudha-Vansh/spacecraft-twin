"""
pages/3_compliance_monitor.py
==============================
Compliance Monitor — standards coverage, violated rules, failed inspections.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all
from modules.analytics import compliance_status_chart, compliance_by_standard
import plotly.express as px

st.set_page_config(page_title="Compliance Monitor", page_icon="✅", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

data       = load_data()
compliance = data["compliance_rules"]
defects    = data["defect_logs"]

st.markdown("# 📋 Compliance Monitor")
st.markdown("Track aerospace standards coverage, violations, and inspection compliance.")
st.markdown("---")

# ── SUMMARY METRICS ──────────────────────────────────────────────────────────────
total   = len(compliance)
ok      = len(compliance[compliance["current_status"] == "Compliant"])
partial = len(compliance[compliance["current_status"] == "Partial Compliance"])
non_c   = len(compliance[compliance["current_status"] == "Non-Compliant"])
in_prog = len(compliance[compliance["current_status"] == "In Progress"])

col1, col2, col3, col4 = st.columns(4)
col1.metric("✅ Compliant",          ok,      delta=f"{round(ok/total*100)}%")
col2.metric("🟡 Partial Compliance", partial, delta=f"{round(partial/total*100)}%", delta_color="off")
col3.metric("❌ Non-Compliant",      non_c,   delta=f"{round(non_c/total*100)}%",   delta_color="inverse")
col4.metric("🔄 In Progress",        in_prog, delta=f"{round(in_prog/total*100)}%", delta_color="off")

st.markdown("---")

# ── CHARTS ───────────────────────────────────────────────────────────────────────
col_a, col_b = st.columns(2)
with col_a:
    st.plotly_chart(compliance_status_chart(compliance), use_container_width=True)
with col_b:
    st.plotly_chart(compliance_by_standard(compliance), use_container_width=True)

# ── NON-COMPLIANT ITEMS ──────────────────────────────────────────────────────────
st.markdown("### ❌ Non-Compliant Standards")
non_compliant = compliance[compliance["current_status"] == "Non-Compliant"]
if non_compliant.empty:
    st.success("✅ All standards are currently compliant!")
else:
    for _, row in non_compliant.iterrows():
        with st.expander(f"❌ [{row['compliance_id']}] {row['standard']} — {row['clause']}"):
            c1, c2 = st.columns(2)
            c1.markdown(f"**Standard:** {row['standard_full_name']}")
            c1.markdown(f"**Clause:** {row['clause']}")
            c1.markdown(f"**Requirement:** {row['requirement']}")
            c2.markdown(f"**Component:** {row['applicable_component']}")
            c2.markdown(f"**Verification:** {row['verification_method']}")
            c2.markdown(f"**Evidence Doc:** {row['evidence_document']}")
            c2.markdown(f"**Last Audit:** {row['last_audit_date']}")
            st.error(f"**Status:** {row['current_status']}")

# ── PARTIAL COMPLIANCE ITEMS ──────────────────────────────────────────────────────
st.markdown("### 🟡 Partial Compliance Items")
partial_comp = compliance[compliance["current_status"] == "Partial Compliance"]
if not partial_comp.empty:
    st.dataframe(
        partial_comp[["compliance_id", "standard", "clause", "requirement",
                      "applicable_component", "last_audit_date"]],
        use_container_width=True
    )

# ── FAILED INSPECTIONS ────────────────────────────────────────────────────────────
st.markdown("### 🔍 Related Failed Inspections")
failed_steps = data["manufacturing_steps"][data["manufacturing_steps"]["status"] == "Failed"]
col_c, col_d = st.columns(2)
with col_c:
    st.markdown("**Failed Manufacturing Steps:**")
    st.dataframe(
        failed_steps[["step_id", "step_name", "component", "subsystem", "timestamp"]],
        use_container_width=True
    )
with col_d:
    st.markdown("**Critical Open Defects:**")
    critical = defects[defects["severity_label"].isin(["CRITICAL", "HIGH"]) & (defects["status"] == "Open")]
    st.dataframe(
        critical[["defect_id", "component", "defect_type", "severity_label", "resolution_status"]],
        use_container_width=True
    )

# ── COMPLIANCE MATRIX ─────────────────────────────────────────────────────────────
st.markdown("### 📊 Full Compliance Matrix")
with st.expander("View All Compliance Rules"):
    display_cols = ["compliance_id", "standard", "clause", "requirement",
                    "applicable_component", "current_status", "last_audit_date"]
    styled = compliance[display_cols].copy()
    st.dataframe(styled, use_container_width=True)
    csv = styled.to_csv(index=False).encode()
    st.download_button("⬇️ Download Compliance Matrix", csv, "compliance_matrix.csv", "text/csv")
