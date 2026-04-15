# 🛸 Digital Knowledge Twin for Spacecraft Manufacturing and Quality Assurance

> **A knowledge-level digital twin built with Python, NLP, NetworkX, and Streamlit.**
> Designed as a university PBL (Project-Based Learning) demonstration of NLP + AI + Knowledge Graphs applied to aerospace manufacturing QA.

---

## 📌 Project Overview

This project builds an **end-to-end production-style Knowledge Twin** for a spacecraft manufacturing program. It:

- Ingests manufacturing and QA documents (CSV, TXT)
- Extracts entities and relationships using a rule-based NLP pipeline
- Builds a **dynamic knowledge graph** using NetworkX + pyvis
- Applies **explainable QA rules** based on aerospace standards (AS9100D, NASA-STD-5019, MIL-STD-810, IEC 62133)
- Visualises defects, workflows, compliance, and risk via a **multi-page Streamlit dashboard**
- Exports a **PDF QA report** using ReportLab

This is a **Knowledge-Level Digital Twin** — it models information, decisions, and relationships, not physics.

---

## 🗂️ Project Structure

```
spacecraft_twin/
│
├── app.py                          ← Main entry point (Executive Overview)
├── requirements.txt                ← Python dependencies
├── README.md                       ← This file
│
├── .streamlit/
│   └── config.toml                 ← Streamlit dark aerospace theme
│
├── data/                           ← Synthetic spacecraft datasets
│   ├── manufacturing_steps.csv     ← 30 manufacturing steps with status
│   ├── defect_logs.csv             ← 20 defect records with severity
│   ├── qa_rules.csv                ← 15 explainable QA rules
│   ├── inspection_reports.txt      ← 8 narrative inspection reports
│   ├── subsystem_metadata.csv      ← 8 subsystems with engineer mapping
│   └── compliance_rules.csv        ← 15 aerospace standards compliance
│
├── pages/                          ← Streamlit multi-page dashboard
│   ├── 1_manufacturing_workflow.py ← Gantt + stage defect explorer
│   ├── 2_defect_analytics.py       ← Heatmaps, timelines, sunburst
│   ├── 3_compliance_monitor.py     ← Standards tracking
│   ├── 4_knowledge_graph.py        ← Interactive pyvis graph
│   ├── 5_qa_assistant.py           ← "Why did this fail?" assistant
│   └── 6_report_export.py          ← PDF report generator
│
├── modules/                        ← Core Python modules
│   ├── __init__.py
│   ├── data_loader.py              ← Dataset loading + KPI computation
│   ├── nlp_pipeline.py             ← NER, relation extraction, evidence mining
│   ├── knowledge_graph.py          ← NetworkX graph + pyvis export
│   ├── rule_engine.py              ← Explainable rule evaluator
│   ├── analytics.py                ← All Plotly chart functions
│   └── report_generator.py         ← ReportLab PDF generator
│
├── assets/                         ← Static assets (logos, images)
└── exports/                        ← Generated files (PDF reports, graph HTML)
```

---

## ⚙️ VS Code Setup — Step by Step

### Prerequisites
- Python 3.10 or 3.11 recommended
- VS Code with Python extension installed
- Git (optional)

---

### Step 1 — Clone or Download the Project

```bash
# If using Git
git clone <your-repo-url>
cd spacecraft_twin

# Or just open the folder in VS Code
code spacecraft_twin/
```

---

### Step 2 — Create Virtual Environment

Open the VS Code terminal (`Ctrl + `` ` ``) and run:

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On macOS / Linux:
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

---

### Step 3 — Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
| Package | Purpose |
|---|---|
| `streamlit` | Dashboard framework |
| `pandas` | Data manipulation |
| `plotly` | Interactive charts |
| `networkx` | Knowledge graph engine |
| `pyvis` | Interactive graph visualisation |
| `scikit-learn` | ML utilities |
| `reportlab` | PDF generation |
| `matplotlib` | Supporting charts |
| `numpy` | Numerical operations |

---

### Step 4 — Create Required Directories

```bash
mkdir -p exports assets
```

---

### Step 5 — Run the Dashboard

```bash
streamlit run app.py
```

The dashboard opens at **http://localhost:8501**

---

## 🖥️ Dashboard Pages

| Page | Description |
|---|---|
| 🏠 Executive Overview | KPIs, gauges, critical alerts, subsystem status |
| ⚙️ Manufacturing Workflow | Gantt chart, stage selector, linked defects |
| 🔬 Defect Analytics | Heatmaps, severity histograms, timelines, recurrence |
| 📋 Compliance Monitor | Standards coverage, violated rules, failed inspections |
| 🕸️ Knowledge Graph | Interactive pyvis graph, node filtering, NLP upload |
| 🤖 QA Assistant | "Why did this component fail?" with rule + evidence |
| 📄 Report Export | PDF download, individual CSV exports |

---

## 🧠 NLP Pipeline

The `nlp_pipeline.py` module performs rule-based NLP (no large model download required):

**Entity Types Extracted:**
| Label | Examples |
|---|---|
| `COMPONENT` | Thermal Panel, Propulsion Nozzle, Battery Module |
| `SUBSYSTEM` | Propulsion, Avionics, Power, Thermal Management |
| `DEFECT` | Crack, Delamination, Corrosion, Overheating |
| `PROCESS` | Welding, Bonding, Machining, Assembly |
| `TEST` | Ultrasonic Inspection, X-Ray, Thermal Cycling |
| `RULE` | AS9100D, NASA-STD-5019, IEC 62133 |
| `SEVERITY` | CRITICAL, HIGH, MEDIUM, LOW |

**Relation Types Extracted:**
`belongs_to`, `tested_by`, `detected_in`, `violates`, `caused_by`, `escalated_to`, `resolved_by`

---

## 🕸️ Knowledge Graph

Built with **NetworkX** (DiGraph), visualised with **pyvis**.

**Node Types:**
`component` · `subsystem` · `defect` · `process` · `qa_test` · `rule` · `severity` · `corrective_action`

**Edge Types:**
`belongs_to` · `tested_by` · `detected_in` · `violates` · `caused_by` · `escalated_to` · `resolved_by`

Graph updates dynamically when you upload a document on the Knowledge Graph page.

---

## ⚙️ Rule Engine

7 explainable QA rules are implemented in `rule_engine.py`:

| Rule ID | Condition | Action | Standard |
|---|---|---|---|
| R001 | severity_score > 8 | FAIL | AS9100D |
| R002 | recurrence_count > 2 | ESCALATE | AS9100D |
| R003 | Propulsion defect detected | CRITICAL | NASA-STD-5019 |
| R004 | Avionics + overheating | HIGH_RISK | MIL-STD-810 |
| R005 | Ultrasonic failure + open | NON_COMPLIANT | AS9100D |
| R007 | Power subsystem + overheating | FAIL | IEC 62133 |
| R012 | Short circuit detected | ISOLATE | IEC 62133 |

Each rule returns:
- Plain-English **explanation**
- **Evidence** string from defect record
- **Corrective action** recommendation
- **Standard** reference

---

## 📊 Synthetic Dataset Summary

| Dataset | Records | Key Fields |
|---|---|---|
| `manufacturing_steps.csv` | 30 | step, component, subsystem, status, duration |
| `defect_logs.csv` | 20 | defect type, severity score/label, recurrence |
| `qa_rules.csv` | 15 | rule, standard, threshold, action |
| `inspection_reports.txt` | 8 blocks | narrative text with entities and rules |
| `subsystem_metadata.csv` | 8 | engineer, criticality, thermal/power limits |
| `compliance_rules.csv` | 15 | standard, clause, status, evidence doc |

**Spacecraft Components Covered:**
Thermal Panel · Propulsion Nozzle · Antenna Mount · Battery Module · Avionics Casing · Weld Joint · Bonding Layer · Spacecraft Bus

**Defect Types:**
Delamination · Micro-Crack · Corrosion · Misalignment · Overheating · Porosity · Adhesion Failure · Resonance · Deformation · Short Circuit

---

## 🔮 Future Enhancements

- [ ] Integrate spaCy transformer model for production-grade NER
- [ ] Add machine learning anomaly detection (Isolation Forest / Autoencoder)
- [ ] Connect live sensor data via MQTT or REST API
- [ ] Add SPARQL-compatible ontology export (OWL/RDF)
- [ ] Implement graph neural network for defect prediction
- [ ] Add user authentication (Streamlit Auth)
- [ ] Real-time collaboration via Supabase backend
- [ ] Integrate CAD model viewer for 3D component visualisation

---

## 🎓 Viva Explanation Notes

### Q: What is a Digital Knowledge Twin?
A: A knowledge twin is a digital model that captures the **information, relationships, and decision rules** of a real system — not its physics. It uses structured data, NLP-extracted knowledge, and rule engines to mirror how experts reason about manufacturing quality.

### Q: How does the NLP pipeline work?
A: It uses **dictionary-based entity matching** — a curated vocabulary of spacecraft components, defect types, processes, tests, and standards. Relations are extracted using **regex pattern matching** on sentences. This approach is deterministic and explainable — every extraction can be traced back to a rule.

### Q: Why use a Knowledge Graph?
A: Knowledge graphs encode **multi-hop relationships** that flat databases cannot express. For example: "Battery Module → tested_by → Thermal Sensor → detected_in → Overheating → violates → IEC 62133 → escalated_to → CRITICAL". This enables complex queries and explainable reasoning.

### Q: What makes the QA rule engine "explainable"?
A: Each rule is a named Python function with a documented condition, standard reference, and a natural-language explanation. The rule engine never uses a black-box model — every decision can be fully traced to a specific aerospace standard clause.

### Q: What datasets are used?
A: A hybrid approach — the main datasets are **synthetic** (generated to match real aerospace manufacturing scenarios). The design is inspired by Kaggle surface defect datasets, AS9100D QA standards, and NASA failure report patterns.

---

## 🛡️ Standards Reference

| Standard | Domain |
|---|---|
| AS9100D | Aerospace Quality Management Systems |
| NASA-STD-5019 | Fracture Control for Spaceflight Hardware |
| MIL-STD-810 | Environmental Engineering and Testing |
| MIL-STD-1540 | Test Requirements for Space Vehicles |
| IEC 62133 | Battery Safety Requirements |
| ECSS-Q-ST-70 | Space Product Assurance Materials |
| ECSS-E-ST-10 | Space Engineering System Engineering |
| AWS D17.1 | Aerospace Fusion Welding Specification |
| ASTM D1876 | Adhesive Peel Resistance Test |

---

## 👥 Team

Built for academic demonstration of NLP + Knowledge Graphs + Digital Twin concepts.

---

*Digital Knowledge Twin v1.0 | Spacecraft QA Division | Built with Streamlit + NetworkX + Plotly*
