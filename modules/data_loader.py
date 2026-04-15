"""
data_loader.py
==============
Handles loading of all synthetic spacecraft datasets and uploaded documents.
"""

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def load_manufacturing_steps() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "manufacturing_steps.csv")
    df = pd.read_csv(path, parse_dates=["timestamp"])
    return df


def load_defect_logs() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "defect_logs.csv")
    df = pd.read_csv(path, parse_dates=["timestamp"])
    return df


def load_qa_rules() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "qa_rules.csv")
    return pd.read_csv(path)


def load_inspection_reports() -> str:
    path = os.path.join(DATA_DIR, "inspection_reports.txt")
    with open(path, "r") as f:
        return f.read()


def load_subsystem_metadata() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "subsystem_metadata.csv")
    return pd.read_csv(path)


def load_compliance_rules() -> pd.DataFrame:
    path = os.path.join(DATA_DIR, "compliance_rules.csv")
    return pd.read_csv(path)


def load_all() -> dict:
    """Load all datasets and return as a dictionary."""
    return {
        "manufacturing_steps": load_manufacturing_steps(),
        "defect_logs": load_defect_logs(),
        "qa_rules": load_qa_rules(),
        "inspection_reports": load_inspection_reports(),
        "subsystem_metadata": load_subsystem_metadata(),
        "compliance_rules": load_compliance_rules(),
    }


def parse_uploaded_text(uploaded_file) -> str:
    """Parse uploaded TXT or PDF file content."""
    if uploaded_file is not None:
        content = uploaded_file.read()
        if isinstance(content, bytes):
            return content.decode("utf-8", errors="ignore")
        return content
    return ""


def parse_uploaded_csv(uploaded_file) -> pd.DataFrame:
    """Parse uploaded CSV file."""
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    return pd.DataFrame()


def get_kpis(defect_logs: pd.DataFrame, manufacturing_steps: pd.DataFrame) -> dict:
    """Compute top-level KPIs."""
    total_defects = len(defect_logs)
    critical_defects = len(defect_logs[defect_logs["severity_label"] == "CRITICAL"])
    escalated = len(defect_logs[defect_logs["resolution_status"] == "Escalated"])
    open_defects = len(defect_logs[defect_logs["status"] == "Open"])
    resolved = len(defect_logs[defect_logs["resolution_status"] == "Completed"])

    total_steps = len(manufacturing_steps)
    passed_steps = len(manufacturing_steps[manufacturing_steps["status"] == "Completed"])
    failed_steps = len(manufacturing_steps[manufacturing_steps["status"] == "Failed"])
    pass_rate = round((passed_steps / total_steps) * 100, 1) if total_steps > 0 else 0

    avg_severity = round(defect_logs["severity_score"].mean(), 2)

    return {
        "total_defects": total_defects,
        "critical_defects": critical_defects,
        "escalated_count": escalated,
        "open_defects": open_defects,
        "resolved_defects": resolved,
        "total_steps": total_steps,
        "passed_steps": passed_steps,
        "failed_steps": failed_steps,
        "pass_rate": pass_rate,
        "avg_severity": avg_severity,
    }
