"""
analytics.py
============
All analytics, chart generation, and heatmap logic for the spacecraft dashboard.
Uses Plotly for interactive charts.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict


AEROSPACE_COLORS = {
    "bg":       "#0d1117",
    "card":     "#161b22",
    "accent1":  "#58a6ff",
    "accent2":  "#3fb950",
    "accent3":  "#f78166",
    "accent4":  "#d2a8ff",
    "text":     "#e6edf3",
    "grid":     "#30363d",
    "CRITICAL": "#EF5350",
    "HIGH":     "#FF7043",
    "MEDIUM":   "#FFA726",
    "LOW":      "#66BB6A",
}

PLOTLY_TEMPLATE = "plotly_dark"


# ──────────────────────────────────────────────────────────────────────────────
# DEFECT CHARTS
# ──────────────────────────────────────────────────────────────────────────────

def defect_frequency_by_subsystem(defect_logs: pd.DataFrame) -> go.Figure:
    """Bar chart: number of defects per subsystem."""
    counts = defect_logs.groupby("subsystem").size().reset_index(name="count")
    counts = counts.sort_values("count", ascending=False)
    fig = px.bar(
        counts, x="subsystem", y="count",
        color="count",
        color_continuous_scale="Reds",
        title="Defect Frequency by Subsystem",
        template=PLOTLY_TEMPLATE,
        labels={"count": "Defect Count", "subsystem": "Subsystem"},
    )
    fig.update_layout(showlegend=False, coloraxis_showscale=False)
    return fig


def severity_histogram(defect_logs: pd.DataFrame) -> go.Figure:
    """Histogram of severity scores."""
    fig = px.histogram(
        defect_logs, x="severity_score",
        color="severity_label",
        nbins=10,
        title="Severity Score Distribution",
        template=PLOTLY_TEMPLATE,
        color_discrete_map={
            "CRITICAL": AEROSPACE_COLORS["CRITICAL"],
            "HIGH":     AEROSPACE_COLORS["HIGH"],
            "MEDIUM":   AEROSPACE_COLORS["MEDIUM"],
            "LOW":      AEROSPACE_COLORS["LOW"],
        },
    )
    return fig


def defect_timeline(defect_logs: pd.DataFrame) -> go.Figure:
    """Line chart: defects over time."""
    df = defect_logs.copy()
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date
    timeline = df.groupby(["date", "severity_label"]).size().reset_index(name="count")
    fig = px.line(
        timeline, x="date", y="count",
        color="severity_label",
        title="Defect Timeline by Severity",
        template=PLOTLY_TEMPLATE,
        markers=True,
        color_discrete_map={
            "CRITICAL": AEROSPACE_COLORS["CRITICAL"],
            "HIGH":     AEROSPACE_COLORS["HIGH"],
            "MEDIUM":   AEROSPACE_COLORS["MEDIUM"],
            "LOW":      AEROSPACE_COLORS["LOW"],
        },
    )
    return fig


def recurring_defects_chart(defect_logs: pd.DataFrame) -> go.Figure:
    """Bar chart: components with highest recurrence counts."""
    top = defect_logs.sort_values("recurrence_count", ascending=False).head(10)
    fig = px.bar(
        top, x="component", y="recurrence_count",
        color="severity_label",
        title="Top Recurring Defects by Component",
        template=PLOTLY_TEMPLATE,
        color_discrete_map={
            "CRITICAL": AEROSPACE_COLORS["CRITICAL"],
            "HIGH":     AEROSPACE_COLORS["HIGH"],
            "MEDIUM":   AEROSPACE_COLORS["MEDIUM"],
            "LOW":      AEROSPACE_COLORS["LOW"],
        },
    )
    return fig


def defect_type_sunburst(defect_logs: pd.DataFrame) -> go.Figure:
    """Sunburst: subsystem → defect type hierarchy."""
    fig = px.sunburst(
        defect_logs,
        path=["subsystem", "defect_type", "severity_label"],
        title="Defect Hierarchy: Subsystem → Type → Severity",
        template=PLOTLY_TEMPLATE,
        color="severity_score",
        color_continuous_scale="RdYlGn_r",
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# SUBSYSTEM HEATMAP
# ──────────────────────────────────────────────────────────────────────────────

def subsystem_defect_heatmap(defect_logs: pd.DataFrame) -> go.Figure:
    """Heatmap: subsystem vs defect_type vs avg severity."""
    pivot = defect_logs.pivot_table(
        index="subsystem", columns="defect_type",
        values="severity_score", aggfunc="mean"
    ).fillna(0)
    fig = px.imshow(
        pivot,
        color_continuous_scale="RdYlGn_r",
        title="Subsystem × Defect Type Severity Heatmap",
        template=PLOTLY_TEMPLATE,
        text_auto=".1f",
        aspect="auto",
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# PASS/FAIL ANALYTICS
# ──────────────────────────────────────────────────────────────────────────────

def pass_fail_pie(manufacturing_steps: pd.DataFrame) -> go.Figure:
    """Pie chart: pass/fail/in-progress manufacturing steps."""
    counts = manufacturing_steps["status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    color_map = {
        "Completed":   AEROSPACE_COLORS["accent2"],
        "Failed":      AEROSPACE_COLORS["CRITICAL"],
        "In Progress": AEROSPACE_COLORS["accent4"],
        "Rework":      AEROSPACE_COLORS["MEDIUM"],
    }
    fig = px.pie(
        counts, names="status", values="count",
        title="Manufacturing Step Status Distribution",
        template=PLOTLY_TEMPLATE,
        color="status",
        color_discrete_map=color_map,
        hole=0.4,
    )
    return fig


def pass_fail_by_subsystem(manufacturing_steps: pd.DataFrame) -> go.Figure:
    """Grouped bar: pass/fail by subsystem."""
    df = manufacturing_steps.copy()
    df["result"] = df["status"].apply(
        lambda x: "Pass" if x == "Completed" else ("Fail" if x == "Failed" else "Other")
    )
    counts = df.groupby(["subsystem", "result"]).size().reset_index(name="count")
    fig = px.bar(
        counts, x="subsystem", y="count", color="result",
        barmode="group",
        title="Pass/Fail by Subsystem",
        template=PLOTLY_TEMPLATE,
        color_discrete_map={
            "Pass":  AEROSPACE_COLORS["accent2"],
            "Fail":  AEROSPACE_COLORS["CRITICAL"],
            "Other": AEROSPACE_COLORS["accent4"],
        },
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# COMPLIANCE ANALYTICS
# ──────────────────────────────────────────────────────────────────────────────

def compliance_status_chart(compliance_rules: pd.DataFrame) -> go.Figure:
    """Donut chart: compliance status distribution."""
    counts = compliance_rules["current_status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    color_map = {
        "Compliant":         AEROSPACE_COLORS["accent2"],
        "Non-Compliant":     AEROSPACE_COLORS["CRITICAL"],
        "Partial Compliance": AEROSPACE_COLORS["MEDIUM"],
        "In Progress":       AEROSPACE_COLORS["accent1"],
    }
    fig = px.pie(
        counts, names="status", values="count",
        title="Compliance Status Overview",
        template=PLOTLY_TEMPLATE,
        color="status",
        color_discrete_map=color_map,
        hole=0.5,
    )
    return fig


def compliance_by_standard(compliance_rules: pd.DataFrame) -> go.Figure:
    """Bar chart: compliance rate per standard."""
    df = compliance_rules.copy()
    df["is_compliant"] = (df["current_status"] == "Compliant").astype(int)
    by_std = df.groupby("standard").agg(
        total=("is_compliant", "count"),
        compliant=("is_compliant", "sum"),
    ).reset_index()
    by_std["rate"] = (by_std["compliant"] / by_std["total"] * 100).round(1)
    fig = px.bar(
        by_std, x="standard", y="rate",
        color="rate",
        color_continuous_scale="RdYlGn",
        title="Compliance Rate by Standard (%)",
        template=PLOTLY_TEMPLATE,
        range_y=[0, 110],
        text="rate",
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# MANUFACTURING WORKFLOW
# ──────────────────────────────────────────────────────────────────────────────

def workflow_gantt(manufacturing_steps: pd.DataFrame) -> go.Figure:
    """Gantt-style chart for manufacturing steps."""
    df = manufacturing_steps.copy()
    df["start"] = pd.to_datetime(df["timestamp"])
    df["finish"] = df["start"] + pd.to_timedelta(df["duration_hours"], unit="h")
    df["color"] = df["status"].map({
        "Completed":   "green",
        "Failed":      "red",
        "In Progress": "blue",
        "Rework":      "orange",
    }).fillna("gray")

    fig = px.timeline(
        df, x_start="start", x_end="finish",
        y="step_name", color="status",
        title="Manufacturing Workflow Timeline",
        template=PLOTLY_TEMPLATE,
        hover_data=["component", "subsystem", "notes"],
        color_discrete_map={
            "Completed":   AEROSPACE_COLORS["accent2"],
            "Failed":      AEROSPACE_COLORS["CRITICAL"],
            "In Progress": AEROSPACE_COLORS["accent1"],
            "Rework":      AEROSPACE_COLORS["MEDIUM"],
        },
    )
    fig.update_yaxes(autorange="reversed")
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# RISK ANALYTICS
# ──────────────────────────────────────────────────────────────────────────────

def top_risky_components(defect_logs: pd.DataFrame) -> go.Figure:
    """Horizontal bar: top 10 riskiest components by combined score."""
    df = defect_logs.copy()
    risk = df.groupby("component").agg(
        avg_severity=("severity_score", "mean"),
        total_defects=("defect_id", "count"),
        max_recurrence=("recurrence_count", "max"),
    ).reset_index()
    risk["risk_score"] = (
        risk["avg_severity"] * 0.5 +
        risk["total_defects"] * 0.3 +
        risk["max_recurrence"] * 0.2
    ).round(2)
    risk = risk.sort_values("risk_score", ascending=True).tail(10)
    fig = px.bar(
        risk, x="risk_score", y="component",
        orientation="h",
        color="risk_score",
        color_continuous_scale="RdYlGn_r",
        title="Top Risky Components (Composite Score)",
        template=PLOTLY_TEMPLATE,
        text="risk_score",
    )
    return fig


def unresolved_escalations(defect_logs: pd.DataFrame) -> pd.DataFrame:
    """Return all escalated and unresolved defects."""
    return defect_logs[
        (defect_logs["resolution_status"].isin(["Escalated", "Pending"]))
        & (defect_logs["status"] == "Open")
    ][["defect_id", "component", "subsystem", "defect_type",
       "severity_label", "recurrence_count", "corrective_action"]]


def executive_kpi_gauge(value: float, title: str, max_val: float = 100) -> go.Figure:
    """Gauge chart for KPI display."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"color": AEROSPACE_COLORS["text"]}},
        gauge={
            "axis": {"range": [0, max_val], "tickcolor": AEROSPACE_COLORS["text"]},
            "bar":  {"color": AEROSPACE_COLORS["accent2"]},
            "steps": [
                {"range": [0, max_val * 0.5],   "color": "#3a1a1a"},
                {"range": [max_val * 0.5, max_val * 0.8], "color": "#1a2a1a"},
                {"range": [max_val * 0.8, max_val],       "color": "#0d1f0d"},
            ],
            "threshold": {
                "line": {"color": AEROSPACE_COLORS["CRITICAL"], "width": 4},
                "thickness": 0.75,
                "value": max_val * 0.7,
            },
        },
    ))
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        height=250,
        margin=dict(t=50, b=20, l=20, r=20),
        paper_bgcolor=AEROSPACE_COLORS["card"],
        font_color=AEROSPACE_COLORS["text"],
    )
    return fig
