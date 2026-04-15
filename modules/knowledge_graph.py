"""
knowledge_graph.py
==================
Builds and manages the Digital Knowledge Twin graph using NetworkX.
Nodes: component, subsystem, defect, process, qa_test, rule, severity, corrective_action
Edges: belongs_to, tested_by, detected_in, violates, caused_by, escalated_to, resolved_by
"""

import networkx as nx
import pandas as pd
from typing import List, Tuple, Dict, Optional
import json
import os

# Node type color mapping for visualization
NODE_COLORS = {
    "component":          "#4FC3F7",   # light blue
    "subsystem":          "#81C784",   # green
    "defect":             "#E57373",   # red
    "process":            "#FFB74D",   # orange
    "qa_test":            "#CE93D8",   # purple
    "rule":               "#80CBC4",   # teal
    "severity":           "#FF8A65",   # deep orange
    "corrective_action":  "#A5D6A7",   # light green
}

EDGE_COLORS = {
    "belongs_to":    "#90A4AE",
    "tested_by":     "#CE93D8",
    "detected_in":   "#EF9A9A",
    "violates":      "#EF5350",
    "caused_by":     "#FF7043",
    "escalated_to":  "#FFA726",
    "resolved_by":   "#66BB6A",
}


class KnowledgeGraph:
    def __init__(self):
        self.G = nx.DiGraph()

    def add_node(self, node_id: str, node_type: str, **attrs):
        color = NODE_COLORS.get(node_type, "#B0BEC5")
        self.G.add_node(
            node_id,
            node_type=node_type,
            color=color,
            label=node_id,
            **attrs,
        )

    def add_edge(self, src: str, dst: str, relation: str, **attrs):
        color = EDGE_COLORS.get(relation, "#CFD8DC")
        self.G.add_edge(src, dst, relation=relation, color=color, **attrs)

    # ──────────────────────────────────────────────────────────────
    # BUILD FROM DATAFRAMES
    # ──────────────────────────────────────────────────────────────

    def build_from_data(
        self,
        defect_logs: pd.DataFrame,
        manufacturing_steps: pd.DataFrame,
        qa_rules: pd.DataFrame,
        compliance_rules: pd.DataFrame,
        subsystem_metadata: pd.DataFrame,
    ):
        """Build full knowledge graph from all datasets."""
        self._add_subsystems(subsystem_metadata)
        self._add_components_and_defects(defect_logs)
        self._add_processes(manufacturing_steps)
        self._add_qa_rules(qa_rules)
        self._add_compliance(compliance_rules)
        self._link_defects_to_rules(defect_logs, qa_rules)
        return self

    def _add_subsystems(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            sid = row["subsystem_name"]
            self.add_node(sid, "subsystem",
                          criticality=row["criticality_level"],
                          engineer=row["responsible_engineer"],
                          status=row["status"])

    def _add_components_and_defects(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            comp = row["component"]
            sub  = row["subsystem"]
            defect_id = row["defect_id"]
            defect_type = row["defect_type"]
            severity = row["severity_label"]
            ca = row["corrective_action"] if pd.notna(row["corrective_action"]) else "TBD"
            detection = row["detection_method"]

            # Component node
            if not self.G.has_node(comp):
                self.add_node(comp, "component", subsystem=sub)

            # Subsystem node (if not already)
            if not self.G.has_node(sub):
                self.add_node(sub, "subsystem")

            # Defect node
            defect_label = f"{defect_type} [{defect_id}]"
            self.add_node(defect_label, "defect",
                          severity=severity,
                          score=row["severity_score"],
                          status=row["status"],
                          recurrence=row["recurrence_count"])

            # Severity node
            if not self.G.has_node(severity):
                self.add_node(severity, "severity")

            # Corrective action node
            ca_label = f"CA: {ca[:40]}"
            if not self.G.has_node(ca_label):
                self.add_node(ca_label, "corrective_action")

            # QA Test node
            if not self.G.has_node(detection):
                self.add_node(detection, "qa_test")

            # Edges
            self.add_edge(comp, sub, "belongs_to")
            self.add_edge(defect_label, comp, "detected_in")
            self.add_edge(defect_label, severity, "escalated_to")
            self.add_edge(comp, detection, "tested_by")
            self.add_edge(defect_label, ca_label, "resolved_by")

    def _add_processes(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            proc_label = f"{row['process_type']}: {row['step_name']}"
            comp = row["component"]
            sub  = row["subsystem"]

            if not self.G.has_node(proc_label):
                self.add_node(proc_label, "process",
                              status=row["status"],
                              step_id=row["step_id"])

            if not self.G.has_node(comp):
                self.add_node(comp, "component")

            self.add_edge(proc_label, comp, "belongs_to")

    def _add_qa_rules(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            rule_label = f"Rule: {row['rule_id']} - {row['rule_name'][:30]}"
            standard = row["standard"]

            self.add_node(rule_label, "rule",
                          standard=standard,
                          action=row["action"],
                          priority=row["priority"])

    def _add_compliance(self, df: pd.DataFrame):
        for _, row in df.iterrows():
            rule_label = f"Rule: {row['compliance_id']} - {row['standard']}"
            comp = row["applicable_component"]

            if not self.G.has_node(rule_label):
                self.add_node(rule_label, "rule",
                              standard=row["standard"],
                              status=row["current_status"])

            if not self.G.has_node(comp):
                self.add_node(comp, "component")

            if row["current_status"] in ["Non-Compliant", "Partial Compliance"]:
                self.add_edge(comp, rule_label, "violates")
            else:
                self.add_edge(comp, rule_label, "belongs_to")

    def _link_defects_to_rules(self, defect_df: pd.DataFrame, rule_df: pd.DataFrame):
        """Link defects to rules that would trigger on them."""
        for _, defect_row in defect_df.iterrows():
            defect_label = f"{defect_row['defect_type']} [{defect_row['defect_id']}]"
            for _, rule_row in rule_df.iterrows():
                rule_label = f"Rule: {rule_row['rule_id']} - {rule_row['rule_name'][:30]}"
                # Simple heuristic: component match
                if (
                    defect_row["component"].lower() in rule_row["component"].lower()
                    or "All" in rule_row["component"]
                ):
                    self.add_edge(defect_label, rule_label, "violates")

    # ──────────────────────────────────────────────────────────────
    # UPDATE FROM NLP PIPELINE OUTPUT
    # ──────────────────────────────────────────────────────────────

    def update_from_nlp(self, nlp_output: dict):
        """Dynamically extend graph from NLP pipeline results."""
        entities = nlp_output.get("entities", {})
        relations = nlp_output.get("relations", [])

        type_map = {
            "COMPONENT": "component",
            "SUBSYSTEM": "subsystem",
            "DEFECT": "defect",
            "PROCESS": "process",
            "TEST": "qa_test",
            "RULE": "rule",
            "SEVERITY": "severity",
        }

        for ent_type, values in entities.items():
            node_type = type_map.get(ent_type, "component")
            for val in values:
                if val and not self.G.has_node(val):
                    self.add_node(val, node_type, source="nlp_extracted")

        for subj, rel, obj in relations:
            if subj and obj and len(subj) > 2 and len(obj) > 2:
                if not self.G.has_node(subj):
                    self.add_node(subj, "component", source="nlp_extracted")
                if not self.G.has_node(obj):
                    self.add_node(obj, "component", source="nlp_extracted")
                self.add_edge(subj, obj, rel)

    # ──────────────────────────────────────────────────────────────
    # QUERY HELPERS
    # ──────────────────────────────────────────────────────────────

    def get_node_info(self, node_id: str) -> dict:
        if self.G.has_node(node_id):
            return dict(self.G.nodes[node_id])
        return {}

    def get_neighbors(self, node_id: str) -> List[str]:
        return list(self.G.neighbors(node_id))

    def get_defect_nodes(self) -> List[str]:
        return [n for n, d in self.G.nodes(data=True) if d.get("node_type") == "defect"]

    def get_critical_paths(self) -> List[List[str]]:
        """Return all paths from critical defects to components."""
        paths = []
        critical_defects = [
            n for n, d in self.G.nodes(data=True)
            if d.get("node_type") == "defect" and d.get("severity") == "CRITICAL"
        ]
        components = [n for n, d in self.G.nodes(data=True) if d.get("node_type") == "component"]
        for cd in critical_defects[:5]:
            for comp in components[:5]:
                try:
                    p = nx.shortest_path(self.G.to_undirected(), cd, comp)
                    if len(p) > 1:
                        paths.append(p)
                except nx.NetworkXNoPath:
                    pass
        return paths

    def get_stats(self) -> dict:
        return {
            "total_nodes": self.G.number_of_nodes(),
            "total_edges": self.G.number_of_edges(),
            "node_type_counts": self._count_by_type(),
            "density": round(nx.density(self.G), 4),
        }

    def _count_by_type(self) -> dict:
        counts = {}
        for _, d in self.G.nodes(data=True):
            t = d.get("node_type", "unknown")
            counts[t] = counts.get(t, 0) + 1
        return counts

    # ──────────────────────────────────────────────────────────────
    # PYVIS EXPORT (returns HTML string)
    # ──────────────────────────────────────────────────────────────

    def to_pyvis_html(
        self,
        filter_type: Optional[str] = None,
        height: str = "600px",
        output_path: str = "exports/knowledge_graph.html",
    ) -> str:
        try:
            from pyvis.network import Network
        except ImportError:
            return "<p>pyvis not installed. Run: pip install pyvis</p>"

        net = Network(height=height, width="100%", directed=True,
                      bgcolor="#0d1117", font_color="white")
        net.set_options("""
        {
          "physics": {
            "barnesHut": {
              "gravitationalConstant": -8000,
              "springLength": 120
            }
          },
          "interaction": {"hover": true},
          "nodes": {"borderWidth": 2, "shadow": true},
          "edges": {"smooth": {"type": "curvedCW", "roundness": 0.2}, "shadow": true}
        }
        """)

        G_to_render = self.G
        if filter_type and filter_type != "All":
            nodes_to_keep = [
                n for n, d in self.G.nodes(data=True)
                if d.get("node_type") == filter_type.lower()
            ] + [
                neighbor
                for n, d in self.G.nodes(data=True)
                if d.get("node_type") == filter_type.lower()
                for neighbor in self.G.neighbors(n)
            ]
            G_to_render = self.G.subgraph(set(nodes_to_keep))

        for node, data in G_to_render.nodes(data=True):
            label = str(node)[:25]
            color = data.get("color", "#90A4AE")
            title = "<br>".join([f"<b>{k}</b>: {v}" for k, v in data.items()])
            net.add_node(str(node), label=label, color=color, title=title, size=20)

        for src, dst, data in G_to_render.edges(data=True):
            rel = data.get("relation", "")
            color = data.get("color", "#CFD8DC")
            net.add_edge(str(src), str(dst), title=rel, label=rel,
                         color=color, arrows="to", width=2)

        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        net.save_graph(output_path)
        with open(output_path, "r") as f:
            return f.read()
