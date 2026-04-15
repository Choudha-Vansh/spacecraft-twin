"""
pages/1_manufacturing_workflow.py
==================================
Manufacturing Workflow Twin — Process flow, stage-level defect linking.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all
from modules.analytics import workflow_gantt, pass_fail_by_subsystem
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="Manufacturing Workflow", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

data = load_data()
steps = data["manufacturing_steps"]
defects = data["defect_logs"]

st.markdown("# ⚙️ Manufacturing Workflow Twin")
st.markdown("Explore each manufacturing stage, its status, and linked defects and QA rules.")
st.markdown("---")

# ── PROCESS FLOW OVERVIEW ─────────────────────────────────────────────────────
st.markdown("### 📅 Manufacturing Timeline (Gantt View)")
st.plotly_chart(workflow_gantt(steps), use_container_width=True)

st.markdown("---")

# ── STAGE SELECTOR ────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("### 🔍 Explore Manufacturing Stage")
    selected_step = st.selectbox(
        "Select a manufacturing step:",
        options=steps["step_name"].tolist(),
        index=0,
    )
    step_row = steps[steps["step_name"] == selected_step].iloc[0]

    status_icon = {
        "Completed": "✅", "Failed": "❌", "In Progress": "🔄", "Rework": "🔧"
    }.get(step_row["status"], "⚪")

    st.markdown(f"**Step ID:** {step_row['step_id']}")
    st.markdown(f"**Component:** {step_row['component']}")
    st.markdown(f"**Subsystem:** {step_row['subsystem']}")
    st.markdown(f"**Process Type:** {step_row['process_type']}")
    st.markdown(f"**Duration:** {step_row['duration_hours']} hrs")
    st.markdown(f"**Technician:** {step_row['technician_id']}")
    st.markdown(f"**Timestamp:** {step_row['timestamp']}")
    st.markdown(f"**Status:** {status_icon} **{step_row['status']}**")
    if step_row["notes"]:
        st.info(f"📝 {step_row['notes']}")

with col2:
    st.markdown(f"### 🐛 Defects Linked to: {step_row['component']}")
    linked_defects = defects[
        defects["component"].str.lower() == step_row["component"].lower()
    ]
    if linked_defects.empty:
        st.success("No defects linked to this component. ✅")
    else:
        for _, d in linked_defects.iterrows():
            sev_color = {
                "CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"
            }.get(d["severity_label"], "⚪")
            with st.expander(f"{sev_color} [{d['defect_id']}] {d['defect_type']} — {d['severity_label']}"):
                c1, c2 = st.columns(2)
                c1.markdown(f"**Detection:** {d['detection_method']}")
                c1.markdown(f"**Severity Score:** {d['severity_score']}/10")
                c1.markdown(f"**Status:** {d['status']}")
                c1.markdown(f"**Recurrence:** {d['recurrence_count']}x")
                c2.markdown(f"**Detected By:** {d['detected_by']}")
                c2.markdown(f"**Inspector:** {d['inspector_id']}")
                c2.markdown(f"**Resolution:** {d['resolution_status']}")
                st.markdown(f"**Corrective Action:** {d['corrective_action']}")

st.markdown("---")

# ── PROCESS TYPE ANALYSIS ───────────────────────────────────────────────────────
st.markdown("### 📊 Process Type vs Step Status")
col3, col4 = st.columns(2)

with col3:
    proc_status = steps.groupby(["process_type", "status"]).size().reset_index(name="count")
    fig = px.bar(
        proc_status, x="process_type", y="count", color="status",
        barmode="stack",
        title="Steps by Process Type and Status",
        template="plotly_dark",
        color_discrete_map={
            "Completed": "#3fb950", "Failed": "#f85149",
            "In Progress": "#58a6ff", "Rework": "#d29922",
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.plotly_chart(pass_fail_by_subsystem(steps), use_container_width=True)

# ── FAILED STEPS TABLE ───────────────────────────────────────────────────────────
st.markdown("### ❌ All Failed Manufacturing Steps")
failed = steps[steps["status"] == "Failed"][
    ["step_id", "step_name", "component", "subsystem", "process_type",
     "technician_id", "timestamp", "notes"]
]
if failed.empty:
    st.success("No failed steps. All clear!")
else:
    st.dataframe(failed, use_container_width=True)
