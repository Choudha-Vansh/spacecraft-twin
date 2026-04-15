"""
pages/5_qa_assistant.py
========================
Explainable QA Assistant — answer "why did this component fail?" with rule + evidence.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all
from modules.rule_engine import answer_why_failed, evaluate_all_defects, get_rule_summary
from modules.nlp_pipeline import run_pipeline, extract_defect_evidence

st.set_page_config(page_title="QA Assistant", page_icon="🤖", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
    .rule-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    .critical { border-left: 4px solid #f85149; }
    .high     { border-left: 4px solid #e3b341; }
    .medium   { border-left: 4px solid #58a6ff; }
    .low      { border-left: 4px solid #3fb950; }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

data    = load_data()
defects = data["defect_logs"]

st.markdown("# 🤖 Explainable QA Assistant")
st.markdown("Ask why a component failed. Get rule-based explanations with evidence and corrective actions.")
st.markdown("---")

col_main, col_side = st.columns([2, 1])

with col_main:
    st.markdown("### 🔍 Component Failure Investigator")

    # Component selector
    all_components = sorted(defects["component"].unique().tolist())
    col_q1, col_q2 = st.columns([2, 1])
    with col_q1:
        selected_component = st.selectbox(
            "Select a component to investigate:",
            ["— Select —"] + all_components,
        )
    with col_q2:
        free_query = st.text_input("Or type a component name:")

    query_component = free_query if free_query else (
        selected_component if selected_component != "— Select —" else None
    )

    if st.button("🔎 Investigate", type="primary") and query_component:
        st.markdown(f"---")
        st.markdown(f"## Investigation Results: `{query_component}`")

        answers = answer_why_failed(query_component, defects)

        if len(answers) == 1 and answers[0]["rule_id"] == "N/A":
            st.success(f"✅ {answers[0]['explanation']}")
        else:
            st.error(f"**{len(answers)} QA Rule Violation(s) Found**")

            for ans in answers:
                sev_class = ans["severity"].lower() if ans["severity"].lower() in ["critical", "high", "medium", "low"] else "medium"
                icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(ans["severity"], "⚪")

                with st.expander(
                    f"{icon} [{ans['rule_id']}] {ans['rule_name']} → **{ans['action']}**",
                    expanded=True
                ):
                    tab1, tab2, tab3 = st.tabs(["📖 Explanation", "🔬 Evidence", "🔧 Corrective Action"])

                    with tab1:
                        st.markdown(f"**Standard:** `{ans['standard']}`")
                        st.markdown(f"**Severity:** `{ans['severity']}`")
                        st.markdown(f"**Triggered Action:** `{ans['action']}`")
                        st.info(ans["explanation"])

                    with tab2:
                        st.code(ans["evidence"], language=None)

                    with tab3:
                        st.success(f"✅ {ans['corrective_action']}")

    elif not query_component:
        st.info("Select or type a component name above, then click **Investigate**.")

    # ── NLP DOCUMENT ANALYSIS ─────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📄 Upload & Analyze Inspection Document")
    uploaded = st.file_uploader(
        "Upload a TXT inspection report for NLP analysis:",
        type=["txt"],
        key="nlp_uploader",
    )

    if uploaded:
        text = uploaded.read().decode("utf-8", errors="ignore")
        result = run_pipeline(text)
        evidence_blocks = extract_defect_evidence(text)

        st.success(f"✅ Document analyzed. {result['token_count']} tokens processed.")

        tab_ent, tab_rel, tab_evi, tab_comp = st.tabs([
            "🏷️ Entities", "🔗 Relations", "🐛 Defect Evidence", "📋 Compliance Refs"
        ])

        with tab_ent:
            entities = result["entities"]
            for ent_type, values in entities.items():
                if values:
                    st.markdown(f"**{ent_type}**")
                    st.write(", ".join(values))

        with tab_rel:
            relations = result["relations"]
            if relations:
                import pandas as pd
                rel_df = pd.DataFrame(relations, columns=["Subject", "Relation", "Object"])
                st.dataframe(rel_df, use_container_width=True)
            else:
                st.info("No explicit relations extracted from this document.")

        with tab_evi:
            if evidence_blocks:
                for i, ev in enumerate(evidence_blocks, 1):
                    with st.expander(f"Evidence Block {i}: {ev.get('component', 'Unknown')}"):
                        c1, c2 = st.columns(2)
                        c1.markdown(f"**Component:** {ev.get('component', 'N/A')}")
                        c1.markdown(f"**Subsystem:** {ev.get('subsystem', 'N/A')}")
                        c1.markdown(f"**Defects Found:** {', '.join(ev.get('defects', []))}")
                        c2.markdown(f"**Severity Score:** {ev.get('severity_score', 'N/A')}")
                        c2.markdown(f"**Severity Label:** {ev.get('severity_label', 'N/A')}")
                        c2.markdown(f"**Rules Triggered:** {', '.join(ev.get('rules', []))}")
                        st.markdown(f"**Action Required:** `{ev.get('action', 'Review')}`")
                        st.markdown(f"**Compliance Status:** `{ev.get('compliance_status', 'Unknown')}`")
            else:
                st.info("No structured defect evidence blocks found.")

        with tab_comp:
            comp_refs = result.get("compliance_evidence", [])
            if comp_refs:
                for ref in comp_refs[:20]:
                    st.markdown(f"**`{ref['standard']}`** — _{ref['context']}_")
            else:
                st.info("No compliance standard references found.")


with col_side:
    # ── RULE ENGINE SUMMARY ──────────────────────────────────────────────────────
    st.markdown("### 📊 Rule Engine Summary")
    summary = get_rule_summary(defects)

    if summary:
        st.metric("Total Rules Triggered", summary.get("total_triggered", 0))
        st.metric("Most Violated Standard", summary.get("most_violated_standard", "N/A"))

        st.markdown("**Actions Distribution:**")
        for action, count in summary.get("by_action", {}).items():
            color = {"CRITICAL": "🔴", "FAIL": "❌", "ESCALATE": "⚠️", "HIGH_RISK": "🟠",
                     "NON_COMPLIANT": "🟡", "ISOLATE": "🚨"}.get(action, "⚪")
            st.markdown(f"{color} `{action}`: **{count}**")

        st.markdown("**Top Components Failing Rules:**")
        for comp, count in list(summary.get("top_components", {}).items())[:5]:
            st.markdown(f"• {comp}: **{count} violations**")

    st.markdown("---")
    st.markdown("### 🗂️ All Rule Results")
    if st.button("Generate Full Rule Report"):
        results_df = evaluate_all_defects(defects)
        st.dataframe(
            results_df[["defect_id", "component", "rule_id", "action", "severity"]],
            use_container_width=True,
        )
        csv = results_df.to_csv(index=False).encode()
        st.download_button(
            "⬇️ Download Rule Results CSV",
            csv,
            "rule_engine_results.csv",
            "text/csv",
        )

    st.markdown("---")
    st.markdown("### 💡 How It Works")
    st.caption(
        "The QA Assistant uses a deterministic rule engine based on "
        "AS9100D, NASA-STD-5019, IEC 62133, and MIL-STD-810. "
        "Each rule returns a plain-English explanation with evidence "
        "extracted from the defect database."
    )
    st.markdown("**Rules Active:**")
    rules_info = [
        ("R001", "Crack Severity > 8 → FAIL"),
        ("R002", "Recurrence > 2 → ESCALATE"),
        ("R003", "Propulsion Defect → CRITICAL"),
        ("R004", "Avionics Overheat → HIGH RISK"),
        ("R005", "Ultrasonic Failure → NON-COMPLIANT"),
        ("R007", "Battery Thermal → FAIL"),
        ("R012", "Short Circuit → ISOLATE"),
    ]
    for rid, desc in rules_info:
        st.markdown(f"`{rid}` {desc}")
