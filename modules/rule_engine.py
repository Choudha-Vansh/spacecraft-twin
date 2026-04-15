"""
rule_engine.py
==============
Explainable QA rule engine for spacecraft manufacturing.
Each rule returns a structured result with plain-English explanation.
"""

import pandas as pd
from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class RuleResult:
    rule_id: str
    rule_name: str
    triggered: bool
    action: str
    explanation: str
    evidence: str
    standard: str
    severity: str
    component: str = ""
    corrective_action: str = ""


# ──────────────────────────────────────────────────────────────────────────────
# INDIVIDUAL RULE EVALUATORS
# ──────────────────────────────────────────────────────────────────────────────

def rule_crack_severity(row: pd.Series) -> Optional[RuleResult]:
    """R001 – Crack Severity Threshold (AS9100D): severity_score > 8 → FAIL"""
    if row.get("severity_score", 0) > 8:
        return RuleResult(
            rule_id="R001",
            rule_name="Crack Severity Threshold",
            triggered=True,
            action="FAIL",
            standard="AS9100D",
            severity="CRITICAL",
            component=str(row.get("component", "")),
            explanation=(
                f"Component '{row.get('component')}' has a severity score of "
                f"{row.get('severity_score')} which exceeds the maximum allowable "
                f"threshold of 8. Per AS9100D clause 8.7, nonconforming outputs with "
                f"severity > 8 must be rejected and escalated to the chief engineer."
            ),
            evidence=(
                f"Defect: {row.get('defect_type')} | "
                f"Score: {row.get('severity_score')} | "
                f"Detected by: {row.get('detected_by')} via {row.get('detection_method')}"
            ),
            corrective_action=str(row.get("corrective_action", "Full component replacement required.")),
        )
    return None


def rule_repeated_anomaly(row: pd.Series) -> Optional[RuleResult]:
    """R002 – Repeated Anomaly Escalation (AS9100D): recurrence_count > 2 → ESCALATE"""
    if row.get("recurrence_count", 0) > 2:
        return RuleResult(
            rule_id="R002",
            rule_name="Repeated Anomaly Escalation",
            triggered=True,
            action="ESCALATE",
            standard="AS9100D",
            severity="HIGH",
            component=str(row.get("component", "")),
            explanation=(
                f"Component '{row.get('component')}' has experienced "
                f"{row.get('recurrence_count')} recurring defects of type "
                f"'{row.get('defect_type')}'. Per AS9100D clause 10.2, more than 2 "
                f"recurrences trigger a mandatory escalation and root cause analysis (RCA)."
            ),
            evidence=(
                f"Recurrence count: {row.get('recurrence_count')} | "
                f"Defect type: {row.get('defect_type')} | "
                f"Current status: {row.get('status')}"
            ),
            corrective_action="Initiate RCA. Halt production on affected component line.",
        )
    return None


def rule_propulsion_defect(row: pd.Series) -> Optional[RuleResult]:
    """R003 – Propulsion Nozzle Defect (AS9100D + NASA-STD-5019): any defect → CRITICAL"""
    if "propulsion" in str(row.get("subsystem", "")).lower():
        return RuleResult(
            rule_id="R003",
            rule_name="Propulsion Nozzle Defect",
            triggered=True,
            action="CRITICAL",
            standard="AS9100D + NASA-STD-5019",
            severity="CRITICAL",
            component=str(row.get("component", "")),
            explanation=(
                f"Any defect detected in the Propulsion subsystem component "
                f"'{row.get('component')}' is automatically classified CRITICAL "
                f"per NASA-STD-5019 fracture control requirements. Integration must halt "
                f"immediately. Full NDE suite required post-rework."
            ),
            evidence=(
                f"Subsystem: {row.get('subsystem')} | "
                f"Defect: {row.get('defect_type')} | "
                f"Score: {row.get('severity_score')}"
            ),
            corrective_action="Halt integration. NDE inspection. Chief engineer sign-off required.",
        )
    return None


def rule_avionics_overheating(row: pd.Series) -> Optional[RuleResult]:
    """R004 – Avionics Casing Overheating (MIL-STD-810): avionics + overheating → HIGH RISK"""
    if (
        "avionics" in str(row.get("subsystem", "")).lower()
        and "overheat" in str(row.get("defect_type", "")).lower()
    ):
        return RuleResult(
            rule_id="R004",
            rule_name="Avionics Casing Overheating",
            triggered=True,
            action="HIGH_RISK",
            standard="AS9100D + MIL-STD-810",
            severity="HIGH",
            component=str(row.get("component", "")),
            explanation=(
                f"Overheating detected in Avionics subsystem component "
                f"'{row.get('component')}'. Per MIL-STD-810 thermal limits, avionics "
                f"casing must not exceed 85°C. This condition may cause PCB damage, "
                f"connector failure, or loss of mission-critical functions."
            ),
            evidence=(
                f"Defect: {row.get('defect_type')} | "
                f"Component: {row.get('component')} | "
                f"Severity: {row.get('severity_label')}"
            ),
            corrective_action="Thermal interface redesign. Add heat spreader. Increase ventilation.",
        )
    return None


def rule_ultrasonic_failure(row: pd.Series) -> Optional[RuleResult]:
    """R005 – Ultrasonic Threshold Failure: ultrasonic method + fail → NON-COMPLIANT"""
    if (
        "ultrasonic" in str(row.get("detection_method", "")).lower()
        and row.get("status", "") == "Open"
    ):
        return RuleResult(
            rule_id="R005",
            rule_name="Ultrasonic Threshold Failure",
            triggered=True,
            action="NON_COMPLIANT",
            standard="AS9100D",
            severity="HIGH",
            component=str(row.get("component", "")),
            explanation=(
                f"Component '{row.get('component')}' failed ultrasonic inspection "
                f"with an open defect status. Per AS9100D, re-inspection is mandatory "
                f"before component can proceed to integration. The defect "
                f"'{row.get('defect_type')}' indicates internal structural compromise."
            ),
            evidence=(
                f"Detection method: {row.get('detection_method')} | "
                f"Defect: {row.get('defect_type')} | "
                f"Status: {row.get('status')}"
            ),
            corrective_action="Re-inspect after rework. Obtain QA sign-off before integration.",
        )
    return None


def rule_battery_thermal(row: pd.Series) -> Optional[RuleResult]:
    """R007 – Battery Thermal Limit (IEC 62133): power subsystem + overheating → FAIL"""
    if (
        "power" in str(row.get("subsystem", "")).lower()
        and "overheat" in str(row.get("defect_type", "")).lower()
    ):
        return RuleResult(
            rule_id="R007",
            rule_name="Battery Thermal Limit",
            triggered=True,
            action="FAIL",
            standard="IEC 62133",
            severity="HIGH",
            component=str(row.get("component", "")),
            explanation=(
                f"Battery component '{row.get('component')}' exceeded thermal limits. "
                f"Per IEC 62133, battery modules must not exceed 70°C during testing. "
                f"Thermal exceedance risks cell degradation, venting, or thermal runaway."
            ),
            evidence=(
                f"Subsystem: {row.get('subsystem')} | "
                f"Defect: {row.get('defect_type')} | "
                f"Recurrence: {row.get('recurrence_count')}"
            ),
            corrective_action="Replace TIM. Evaluate cell chemistry. Consider cell replacement.",
        )
    return None


def rule_short_circuit(row: pd.Series) -> Optional[RuleResult]:
    """R012 – Short Circuit Risk (IEC 62133): short circuit → ISOLATE CRITICAL"""
    if "short circuit" in str(row.get("defect_type", "")).lower():
        return RuleResult(
            rule_id="R012",
            rule_name="Short Circuit Risk",
            triggered=True,
            action="ISOLATE",
            standard="IEC 62133",
            severity="CRITICAL",
            component=str(row.get("component", "")),
            explanation=(
                f"CRITICAL SAFETY ALERT: Short circuit risk detected in "
                f"'{row.get('component')}'. Per IEC 62133 section 7.3, immediate "
                f"electrical isolation is mandatory. Risk of thermal runaway, fire, or "
                f"spacecraft bus damage."
            ),
            evidence=(
                f"Defect: {row.get('defect_type')} | "
                f"Severity: {row.get('severity_score')} | "
                f"Inspector: {row.get('inspector_id')}"
            ),
            corrective_action="IMMEDIATE ISOLATION. Safety officer notification. Battery quarantine.",
        )
    return None


# ──────────────────────────────────────────────────────────────────────────────
# RULE ENGINE MAIN EVALUATOR
# ──────────────────────────────────────────────────────────────────────────────

ALL_RULES = [
    rule_crack_severity,
    rule_repeated_anomaly,
    rule_propulsion_defect,
    rule_avionics_overheating,
    rule_ultrasonic_failure,
    rule_battery_thermal,
    rule_short_circuit,
]


def evaluate_defect(row: pd.Series) -> List[RuleResult]:
    """Evaluate all rules against a single defect record."""
    results = []
    for rule_fn in ALL_RULES:
        result = rule_fn(row)
        if result:
            results.append(result)
    return results


def evaluate_all_defects(defect_logs: pd.DataFrame) -> pd.DataFrame:
    """
    Run rule engine against all defect records.
    Returns a DataFrame of triggered rules with explanations.
    """
    all_results = []
    for _, row in defect_logs.iterrows():
        results = evaluate_defect(row)
        for r in results:
            all_results.append({
                "defect_id":         row.get("defect_id", ""),
                "component":         r.component,
                "rule_id":           r.rule_id,
                "rule_name":         r.rule_name,
                "action":            r.action,
                "severity":          r.severity,
                "standard":          r.standard,
                "explanation":       r.explanation,
                "evidence":          r.evidence,
                "corrective_action": r.corrective_action,
            })
    return pd.DataFrame(all_results)


def answer_why_failed(component: str, defect_logs: pd.DataFrame) -> List[Dict]:
    """
    QA Assistant: Explain why a component failed.
    Returns list of triggered rule explanations for the given component.
    """
    component_rows = defect_logs[
        defect_logs["component"].str.lower().str.contains(component.lower(), na=False)
    ]

    answers = []
    for _, row in component_rows.iterrows():
        results = evaluate_defect(row)
        for r in results:
            answers.append({
                "rule_id":           r.rule_id,
                "rule_name":         r.rule_name,
                "action":            r.action,
                "standard":          r.standard,
                "explanation":       r.explanation,
                "evidence":          r.evidence,
                "corrective_action": r.corrective_action,
                "severity":          r.severity,
            })

    if not answers:
        answers.append({
            "rule_id":           "N/A",
            "rule_name":         "No Rules Triggered",
            "action":            "PASS",
            "standard":          "AS9100D",
            "explanation":       f"No QA rule violations found for '{component}'. Component may be compliant.",
            "evidence":          "No matching defect records.",
            "corrective_action": "Continue with standard monitoring.",
            "severity":          "LOW",
        })
    return answers


def get_rule_summary(defect_logs: pd.DataFrame) -> Dict:
    """Summary statistics for rule engine results."""
    results_df = evaluate_all_defects(defect_logs)
    if results_df.empty:
        return {}
    return {
        "total_triggered": len(results_df),
        "by_action": results_df["action"].value_counts().to_dict(),
        "by_severity": results_df["severity"].value_counts().to_dict(),
        "most_violated_standard": results_df["standard"].value_counts().idxmax(),
        "top_components": results_df["component"].value_counts().head(5).to_dict(),
    }
