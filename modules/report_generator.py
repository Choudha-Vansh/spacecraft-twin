"""
report_generator.py
===================
Generates PDF QA summary reports using ReportLab.
"""

import os
import pandas as pd
from datetime import datetime
from typing import Dict


def generate_qa_report(
    defect_logs: pd.DataFrame,
    manufacturing_steps: pd.DataFrame,
    compliance_rules: pd.DataFrame,
    kpis: Dict,
    rule_results_df: pd.DataFrame,
    output_path: str = "exports/qa_report.pdf",
) -> str:
    """Generate a PDF QA summary report. Returns the output path."""

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
            HRFlowable, PageBreak,
        )
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
    except ImportError:
        return "ERROR: reportlab not installed. Run: pip install reportlab"

    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#1a73e8"),
        spaceAfter=10,
        alignment=TA_CENTER,
    )
    h1_style = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=14,
        textColor=colors.HexColor("#1a73e8"),
        spaceBefore=14,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=11,
        textColor=colors.HexColor("#e53935"),
        spaceBefore=10,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#212121"),
    )
    small_style = ParagraphStyle(
        "Small",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#555555"),
    )

    story = []

    # ── COVER ──────────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.5 * cm))
    story.append(Paragraph("Digital Knowledge Twin", title_style))
    story.append(Paragraph("Spacecraft Manufacturing QA Report", title_style))
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#1a73e8")))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
        f"Classification: INTERNAL QA USE ONLY",
        small_style
    ))
    story.append(Spacer(1, 1 * cm))

    # ── KPIs ───────────────────────────────────────────────────────────────
    story.append(Paragraph("1. Executive KPI Summary", h1_style))
    kpi_data = [
        ["Metric", "Value"],
        ["Total Defects Logged",       str(kpis.get("total_defects", "N/A"))],
        ["Critical Defects",           str(kpis.get("critical_defects", "N/A"))],
        ["Escalated Cases",            str(kpis.get("escalated_count", "N/A"))],
        ["Open Defects",               str(kpis.get("open_defects", "N/A"))],
        ["Resolved Defects",           str(kpis.get("resolved_defects", "N/A"))],
        ["Manufacturing Pass Rate",    f"{kpis.get('pass_rate', 0)}%"],
        ["Average Severity Score",     str(kpis.get("avg_severity", "N/A"))],
        ["Total Manufacturing Steps",  str(kpis.get("total_steps", "N/A"))],
        ["Failed Steps",               str(kpis.get("failed_steps", "N/A"))],
    ]
    kpi_table = Table(kpi_data, colWidths=[9 * cm, 5 * cm])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#1a73e8")),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor("#f5f5f5"), colors.white]),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── DEFECT LOG TABLE ────────────────────────────────────────────────────
    story.append(Paragraph("2. Defect Log Summary (Top 15)", h1_style))
    top_defects = defect_logs.head(15)[
        ["defect_id", "component", "defect_type", "severity_label",
         "severity_score", "status", "recurrence_count"]
    ]
    defect_table_data = [list(top_defects.columns)] + top_defects.values.tolist()
    defect_table = Table(defect_table_data, colWidths=[2*cm, 3.5*cm, 3*cm, 2.5*cm, 2*cm, 2*cm, 1.5*cm])
    sev_colors = {
        "CRITICAL": colors.HexColor("#ffcdd2"),
        "HIGH":     colors.HexColor("#ffe0b2"),
        "MEDIUM":   colors.HexColor("#fff9c4"),
        "LOW":      colors.HexColor("#dcedc8"),
    }
    defect_ts = TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), colors.HexColor("#37474f")),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 8),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#bbbbbb")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor("#fafafa"), colors.white]),
    ])
    for i, row in enumerate(top_defects.itertuples(index=False), start=1):
        sev = str(row.severity_label)
        if sev in sev_colors:
            defect_ts.add("BACKGROUND", (3, i), (3, i), sev_colors[sev])
    defect_table.setStyle(defect_ts)
    story.append(defect_table)
    story.append(Spacer(1, 0.5 * cm))

    # ── RULE ENGINE RESULTS ─────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("3. Rule Engine Violations", h1_style))
    if not rule_results_df.empty:
        top_rules = rule_results_df.head(10)[
            ["rule_id", "rule_name", "component", "action", "standard"]
        ]
        rule_td = [list(top_rules.columns)] + top_rules.values.tolist()
        rule_table = Table(rule_td, colWidths=[1.5*cm, 5*cm, 4*cm, 3*cm, 3*cm])
        rule_table.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, 0), colors.HexColor("#b71c1c")),
            ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
            ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",     (0, 0), (-1, -1), 8),
            ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#bbbbbb")),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1),
             [colors.HexColor("#fff3f3"), colors.white]),
            ("LEFTPADDING",  (0, 0), (-1, -1), 5),
            ("TOPPADDING",   (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ]))
        story.append(rule_table)
    else:
        story.append(Paragraph("No rule violations detected.", body_style))

    story.append(Spacer(1, 0.5 * cm))

    # ── COMPLIANCE ──────────────────────────────────────────────────────────
    story.append(Paragraph("4. Compliance Summary", h1_style))
    non_compliant = compliance_rules[
        compliance_rules["current_status"].isin(["Non-Compliant", "Partial Compliance"])
    ][["compliance_id", "standard", "requirement", "current_status"]].head(10)

    if not non_compliant.empty:
        comp_td = [list(non_compliant.columns)] + non_compliant.values.tolist()
        comp_table = Table(comp_td, colWidths=[2*cm, 3*cm, 8*cm, 3*cm])
        comp_table.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, 0), colors.HexColor("#f57f17")),
            ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
            ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",     (0, 0), (-1, -1), 8),
            ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#bbbbbb")),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1),
             [colors.HexColor("#fff8e1"), colors.white]),
            ("LEFTPADDING",  (0, 0), (-1, -1), 5),
            ("TOPPADDING",   (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
            ("WORDWRAP",     (2, 1), (2, -1), True),
        ]))
        story.append(comp_table)

    story.append(Spacer(1, 1 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cccccc")))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(
        "END OF REPORT — Digital Knowledge Twin | EOD-SPACECRAFT-QA-001",
        small_style
    ))

    doc.build(story)
    return output_path
