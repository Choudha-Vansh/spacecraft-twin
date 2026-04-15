"""
pages/6_report_export.py
=========================
PDF Report Export — generate and download a full QA summary report.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all, get_kpis
from modules.rule_engine import evaluate_all_defects, get_rule_summary
from modules.report_generator import generate_qa_report
import pandas as pd

st.set_page_config(page_title="Report Export", page_icon="📄", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
    .report-box {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
    }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

data = load_data()

st.markdown("# 📄 QA Report Export Center")
st.markdown("Generate and download a full PDF Quality Assurance summary report for the spacecraft manufacturing program.")
st.markdown("---")

col_main, col_preview = st.columns([1, 1])

with col_main:
    st.markdown("### ⚙️ Report Configuration")

    report_title = st.text_input("Report Title", value="Spacecraft Manufacturing QA Summary")
    program_name = st.text_input("Program Name", value="SPACECRAFT-001 Digital Knowledge Twin")

    st.markdown("**Include Sections:**")
    inc_kpis       = st.checkbox("✅ Executive KPI Summary",      value=True)
    inc_defects    = st.checkbox("✅ Defect Log Table",            value=True)
    inc_rules      = st.checkbox("✅ Rule Engine Violations",      value=True)
    inc_compliance = st.checkbox("✅ Compliance Summary",          value=True)

    st.markdown("---")
    st.markdown("### 📊 Report Preview Stats")

    defect_logs         = data["defect_logs"]
    manufacturing_steps = data["manufacturing_steps"]
    compliance_rules    = data["compliance_rules"]
    kpis                = get_kpis(defect_logs, manufacturing_steps)
    rule_results_df     = evaluate_all_defects(defect_logs)
    rule_summary        = get_rule_summary(defect_logs)

    col_s1, col_s2 = st.columns(2)
    col_s1.metric("Total Defects",       kpis["total_defects"])
    col_s1.metric("Critical Defects",    kpis["critical_defects"])
    col_s1.metric("Pass Rate",           f"{kpis['pass_rate']}%")
    col_s2.metric("Rules Triggered",     rule_summary.get("total_triggered", 0))
    col_s2.metric("Non-Compliant Items",
                  len(compliance_rules[compliance_rules["current_status"] == "Non-Compliant"]))
    col_s2.metric("Avg Severity Score",  kpis["avg_severity"])

    st.markdown("---")

    # ── GENERATE BUTTON ────────────────────────────────────────────────────────
    if st.button("🚀 Generate PDF Report", type="primary", use_container_width=True):
        os.makedirs("exports", exist_ok=True)

        with st.spinner("Generating PDF... this may take a few seconds."):
            output_path = generate_qa_report(
                defect_logs=defect_logs,
                manufacturing_steps=manufacturing_steps,
                compliance_rules=compliance_rules,
                kpis=kpis,
                rule_results_df=rule_results_df,
                output_path="exports/qa_report.pdf",
            )

        if output_path.startswith("ERROR"):
            st.error(output_path)
        elif os.path.exists(output_path):
            st.success(f"✅ Report generated successfully!")
            with open(output_path, "rb") as f:
                pdf_bytes = f.read()
            st.download_button(
                label="⬇️ Download QA Report PDF",
                data=pdf_bytes,
                file_name="spacecraft_qa_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
            file_size = os.path.getsize(output_path) / 1024
            st.caption(f"File size: {file_size:.1f} KB")
        else:
            st.error("Report generation failed. Check exports/ directory permissions.")

    st.markdown("---")

    # ── CSV EXPORTS ────────────────────────────────────────────────────────────
    st.markdown("### 📦 Export Individual Datasets")
    col_e1, col_e2 = st.columns(2)

    with col_e1:
        st.download_button(
            "⬇️ Defect Logs CSV",
            defect_logs.to_csv(index=False).encode(),
            "defect_logs.csv", "text/csv",
            use_container_width=True,
        )
        st.download_button(
            "⬇️ Manufacturing Steps CSV",
            manufacturing_steps.to_csv(index=False).encode(),
            "manufacturing_steps.csv", "text/csv",
            use_container_width=True,
        )

    with col_e2:
        st.download_button(
            "⬇️ Compliance Rules CSV",
            compliance_rules.to_csv(index=False).encode(),
            "compliance_rules.csv", "text/csv",
            use_container_width=True,
        )
        if not rule_results_df.empty:
            st.download_button(
                "⬇️ Rule Engine Results CSV",
                rule_results_df.to_csv(index=False).encode(),
                "rule_engine_results.csv", "text/csv",
                use_container_width=True,
            )

with col_preview:
    st.markdown("### 📋 Report Contents Preview")

    with st.expander("1. 📊 Executive KPI Summary", expanded=True):
        kpi_df = pd.DataFrame([
            {"Metric": "Total Defects",          "Value": kpis["total_defects"]},
            {"Metric": "Critical Defects",        "Value": kpis["critical_defects"]},
            {"Metric": "Escalated Cases",          "Value": kpis["escalated_count"]},
            {"Metric": "Open Defects",             "Value": kpis["open_defects"]},
            {"Metric": "Resolved Defects",         "Value": kpis["resolved_defects"]},
            {"Metric": "Manufacturing Pass Rate",  "Value": f"{kpis['pass_rate']}%"},
            {"Metric": "Average Severity Score",   "Value": kpis["avg_severity"]},
            {"Metric": "Total Manufacturing Steps","Value": kpis["total_steps"]},
            {"Metric": "Failed Steps",             "Value": kpis["failed_steps"]},
        ])
        st.dataframe(kpi_df, use_container_width=True, hide_index=True)

    with st.expander("2. 🐛 Top Defects (first 10)"):
        st.dataframe(
            defect_logs.head(10)[
                ["defect_id", "component", "defect_type", "severity_label",
                 "severity_score", "status"]
            ],
            use_container_width=True, hide_index=True,
        )

    with st.expander("3. ⚙️ Rule Engine Violations (first 10)"):
        if not rule_results_df.empty:
            st.dataframe(
                rule_results_df.head(10)[
                    ["rule_id", "rule_name", "component", "action", "severity"]
                ],
                use_container_width=True, hide_index=True,
            )
        else:
            st.success("No rule violations found.")

    with st.expander("4. 📋 Non-Compliant Standards"):
        non_c = compliance_rules[
            compliance_rules["current_status"].isin(["Non-Compliant", "Partial Compliance"])
        ][["compliance_id", "standard", "current_status", "applicable_component"]]
        st.dataframe(non_c, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### ℹ️ Report Information")
    st.info(
        "The PDF report is generated using **ReportLab** and includes:\n"
        "- Cover page with timestamp\n"
        "- KPI summary table\n"
        "- Top 15 defects with severity color coding\n"
        "- Rule engine violation table\n"
        "- Non-compliant standards list\n"
        "- Footer with document ID"
    )
    st.caption("Standards: AS9100D · NASA-STD-5019 · MIL-STD-810 · IEC 62133 · ECSS")
