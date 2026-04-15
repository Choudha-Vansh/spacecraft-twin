"""
pages/4_knowledge_graph.py
===========================
Knowledge Graph Explorer — interactive pyvis graph with node/edge filtering.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from modules.data_loader import load_all
from modules.knowledge_graph import KnowledgeGraph
from modules.nlp_pipeline import run_pipeline
import streamlit.components.v1 as components

st.set_page_config(page_title="Knowledge Graph", page_icon="🕸️", layout="wide")

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0d1117; }
    [data-testid="stSidebar"]          { background-color: #161b22; }
    h1, h2, h3 { color: #58a6ff !important; }
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def load_data():
    return load_all()

@st.cache_resource(ttl=600)
def build_graph():
    data = load_all()
    kg = KnowledgeGraph()
    kg.build_from_data(
        defect_logs=data["defect_logs"],
        manufacturing_steps=data["manufacturing_steps"],
        qa_rules=data["qa_rules"],
        compliance_rules=data["compliance_rules"],
        subsystem_metadata=data["subsystem_metadata"],
    )
    return kg

data = load_data()
kg   = build_graph()

st.markdown("# 🕸️ Knowledge Graph Explorer")
st.markdown("Explore the Digital Knowledge Twin graph: components, defects, rules, and relationships.")
st.markdown("---")

# ── GRAPH STATS ──────────────────────────────────────────────────────────────────
stats = kg.get_stats()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Nodes",  stats["total_nodes"])
col2.metric("Total Edges",  stats["total_edges"])
col3.metric("Graph Density", stats["density"])
col4.metric("Node Types",   len(stats["node_type_counts"]))

st.markdown("**Node Type Breakdown:**")
type_cols = st.columns(len(stats["node_type_counts"]))
for i, (t, c) in enumerate(stats["node_type_counts"].items()):
    type_cols[i].metric(t.title(), c)

st.markdown("---")

# ── GRAPH CONTROLS ────────────────────────────────────────────────────────────────
col_ctrl1, col_ctrl2 = st.columns([1, 3])

with col_ctrl1:
    st.markdown("### 🎛️ Graph Controls")
    node_types = ["All", "component", "subsystem", "defect", "process",
                  "qa_test", "rule", "severity", "corrective_action"]
    filter_type = st.selectbox("Filter by Node Type:", node_types)
    graph_height = st.slider("Graph Height (px)", 400, 900, 600, step=50)

    st.markdown("---")
    st.markdown("### 🔍 Node Search")
    search_query = st.text_input("Search node name:")
    if search_query:
        matching = [n for n in kg.G.nodes() if search_query.lower() in n.lower()]
        if matching:
            selected_node = st.selectbox("Matching Nodes:", matching)
            node_info = kg.get_node_info(selected_node)
            st.markdown("**Node Properties:**")
            for k, v in node_info.items():
                st.text(f"{k}: {v}")
            neighbors = kg.get_neighbors(selected_node)
            if neighbors:
                st.markdown("**Connected To:**")
                for n in neighbors[:10]:
                    st.text(f"→ {n}")
        else:
            st.warning("No matching nodes.")

    st.markdown("---")
    st.markdown("### 📤 Upload Document")
    st.caption("Upload a TXT file to dynamically extend the graph via NLP.")
    uploaded = st.file_uploader("Upload inspection report (TXT)", type=["txt"])
    if uploaded:
        text = uploaded.read().decode("utf-8", errors="ignore")
        nlp_result = run_pipeline(text)
        kg.update_from_nlp(nlp_result)
        st.success(
            f"✅ Graph updated: {len(nlp_result['entities']['COMPONENT'])} components, "
            f"{len(nlp_result['entities']['DEFECT'])} defects extracted."
        )
        st.json({k: v for k, v in nlp_result["entities"].items() if v})

with col_ctrl2:
    st.markdown("### 🌐 Interactive Knowledge Graph")

    # Generate pyvis HTML
    os.makedirs("exports", exist_ok=True)
    html_content = kg.to_pyvis_html(
        filter_type=filter_type,
        height=f"{graph_height}px",
        output_path="exports/knowledge_graph.html",
    )

    if html_content.startswith("<p>"):
        st.error(html_content)
        st.info("Install pyvis: `pip install pyvis`")
    else:
        components.html(html_content, height=graph_height + 50, scrolling=True)

# ── LEGEND ────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🗺️ Graph Legend")
legend_cols = st.columns(4)
legend = [
    ("🔵 Component",           "#4FC3F7", "Physical spacecraft component"),
    ("🟢 Subsystem",           "#81C784", "Functional spacecraft subsystem"),
    ("🔴 Defect",              "#E57373", "Detected manufacturing defect"),
    ("🟠 Process",             "#FFB74D", "Manufacturing or rework process"),
    ("🟣 QA Test",             "#CE93D8", "Inspection or test method"),
    ("🩵 Rule",                "#80CBC4", "QA or compliance rule"),
    ("🟤 Severity",            "#FF8A65", "Severity classification"),
    ("💚 Corrective Action",   "#A5D6A7", "Remediation action"),
]
for i, (label, color, desc) in enumerate(legend):
    with legend_cols[i % 4]:
        st.markdown(f"**{label}**")
        st.caption(desc)

st.markdown("---")
st.markdown("### 🔗 Edge Relation Types")
edge_cols = st.columns(4)
edges = [
    ("belongs_to",   "Component → Subsystem membership"),
    ("tested_by",    "Component → Inspection method"),
    ("detected_in",  "Defect → Component location"),
    ("violates",     "Component/Defect → Rule violation"),
    ("caused_by",    "Defect → Root cause"),
    ("escalated_to", "Defect → Severity escalation"),
    ("resolved_by",  "Defect → Corrective action"),
]
for i, (rel, desc) in enumerate(edges):
    with edge_cols[i % 4]:
        st.markdown(f"**`{rel}`**")
        st.caption(desc)
