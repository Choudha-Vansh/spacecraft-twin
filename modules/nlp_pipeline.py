"""
nlp_pipeline.py
===============
NLP pipeline for entity extraction, relation detection, and defect evidence mining
from spacecraft manufacturing documents.
"""

import re
from typing import Dict, List, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# ENTITY DICTIONARIES  (rule-based, no large model download needed)
# ─────────────────────────────────────────────────────────────────────────────

COMPONENTS = [
    "thermal panel", "propulsion nozzle", "antenna mount", "battery module",
    "avionics casing", "weld joint", "bonding layer", "vibration test rig",
    "spacecraft bus", "cold plate", "pcb", "bracket", "shim",
]

SUBSYSTEMS = [
    "thermal management", "propulsion", "communication", "power", "avionics",
    "structure", "attitude control", "payload",
]

DEFECTS = [
    "delamination", "micro-crack", "crack", "corrosion", "misalignment",
    "overheating", "porosity", "resonance", "adhesion failure", "deformation",
    "short circuit", "fracture", "debonding", "disbond", "void", "inclusion",
]

PROCESSES = [
    "machining", "welding", "bonding", "assembly", "curing", "coating",
    "integration", "fabrication", "rework", "re-weld", "re-bond",
]

TESTS = [
    "ultrasonic inspection", "x-ray inspection", "visual inspection",
    "penetrant testing", "thermal cycling", "vibration test",
    "pressure test", "peel test", "electrical test", "thermal vacuum",
    "laser alignment", "emi test",
]

RULES = [
    "as9100", "as9100d", "nasa-std-5019", "mil-std-810", "mil-std-1540",
    "iec 62133", "ecss-q-st-70", "ecss-e-st-10", "aws d17.1", "astm d1876",
    "astm e595", "nasa-std-8739",
]

SEVERITIES = ["critical", "high", "medium", "low", "non-compliant", "escalated"]


# ─────────────────────────────────────────────────────────────────────────────
# TEXT CLEANING
# ─────────────────────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Basic text cleaning."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s\-\.\,\:\;\(\)\+\/°]", "", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    """Simple word tokenizer."""
    return re.findall(r"\b\w[\w\-]*\b", text.lower())


# ─────────────────────────────────────────────────────────────────────────────
# NAMED ENTITY RECOGNITION  (rule-based dictionary matching)
# ─────────────────────────────────────────────────────────────────────────────

def extract_entities(text: str) -> Dict[str, List[str]]:
    """
    Extract named entities from text using dictionary matching.

    Returns dict with keys: COMPONENT, SUBSYSTEM, DEFECT, PROCESS, TEST, RULE, SEVERITY
    """
    text_lower = text.lower()
    entities: Dict[str, List[str]] = {
        "COMPONENT": [],
        "SUBSYSTEM": [],
        "DEFECT": [],
        "PROCESS": [],
        "TEST": [],
        "RULE": [],
        "SEVERITY": [],
    }

    for comp in COMPONENTS:
        if comp in text_lower:
            entities["COMPONENT"].append(comp.title())

    for sub in SUBSYSTEMS:
        if sub in text_lower:
            entities["SUBSYSTEM"].append(sub.title())

    for defect in DEFECTS:
        if defect in text_lower:
            entities["DEFECT"].append(defect.title())

    for proc in PROCESSES:
        if proc in text_lower:
            entities["PROCESS"].append(proc.title())

    for test in TESTS:
        if test in text_lower:
            entities["TEST"].append(test.title())

    for rule in RULES:
        if rule in text_lower:
            entities["RULE"].append(rule.upper())

    for sev in SEVERITIES:
        if sev in text_lower:
            entities["SEVERITY"].append(sev.upper())

    # Deduplicate
    for k in entities:
        entities[k] = list(dict.fromkeys(entities[k]))

    return entities


# ─────────────────────────────────────────────────────────────────────────────
# RELATION EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

RELATION_PATTERNS = [
    # (regex pattern, relation_type)
    (r"(\w[\w\s]+?)\s+detected\s+in\s+(\w[\w\s]+)", "detected_in"),
    (r"(\w[\w\s]+?)\s+belongs\s+to\s+(\w[\w\s]+)", "belongs_to"),
    (r"(\w[\w\s]+?)\s+tested\s+by\s+(\w[\w\s]+)", "tested_by"),
    (r"(\w[\w\s]+?)\s+violates\s+(\w[\w\s]+)", "violates"),
    (r"(\w[\w\s]+?)\s+caused\s+by\s+(\w[\w\s]+)", "caused_by"),
    (r"(\w[\w\s]+?)\s+escalated\s+to\s+(\w[\w\s]+)", "escalated_to"),
    (r"(\w[\w\s]+?)\s+resolved\s+by\s+(\w[\w\s]+)", "resolved_by"),
    (r"(\w[\w\s]+?)\s+requires?\s+(\w[\w\s]+?)\s+inspection", "tested_by"),
    (r"(\w[\w\s]+?)\s+failed\s+(?:due to|because of)\s+(\w[\w\s]+)", "caused_by"),
]


def extract_relations(text: str) -> List[Tuple[str, str, str]]:
    """
    Extract (subject, relation, object) triples from text.
    Returns list of triples.
    """
    relations = []
    sentences = re.split(r"[\.!\?;]", text)
    for sent in sentences:
        sent_lower = sent.strip().lower()
        for pattern, rel_type in RELATION_PATTERNS:
            matches = re.findall(pattern, sent_lower)
            for match in matches:
                if len(match) == 2:
                    subj = match[0].strip()[:40]
                    obj = match[1].strip()[:40]
                    if subj and obj and subj != obj:
                        relations.append((subj.title(), rel_type, obj.title()))
    return relations


# ─────────────────────────────────────────────────────────────────────────────
# DEFECT EVIDENCE EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

def extract_defect_evidence(text: str) -> List[Dict]:
    """
    Extract structured defect evidence from inspection report text.
    Returns list of dicts with component, defect, severity, action.
    """
    evidence = []
    blocks = re.split(r"REPORT ID:", text)

    for block in blocks[1:]:  # skip header
        item = {}

        # Component
        comp_match = re.search(r"COMPONENT:\s*(.+)", block)
        item["component"] = comp_match.group(1).strip() if comp_match else "Unknown"

        # Subsystem
        sub_match = re.search(r"SUBSYSTEM:\s*(.+)", block)
        item["subsystem"] = sub_match.group(1).strip() if sub_match else "Unknown"

        # Defect types found
        found_defects = [d.title() for d in DEFECTS if d in block.lower()]
        item["defects"] = found_defects

        # Severity
        sev_match = re.search(
            r"severity score[:\s]+(\d+)\s*\((\w+)\)", block, re.IGNORECASE
        )
        if sev_match:
            item["severity_score"] = int(sev_match.group(1))
            item["severity_label"] = sev_match.group(2).upper()
        else:
            item["severity_score"] = 0
            item["severity_label"] = "UNKNOWN"

        # Rules triggered
        rules_found = [r.upper() for r in RULES if r in block.lower()]
        item["rules"] = rules_found

        # Action
        action_match = re.search(r"ACTION REQUIRED:\s*(.+)", block)
        item["action"] = action_match.group(1).strip() if action_match else "Review"

        # Compliance status
        comp_status_match = re.search(r"COMPLIANCE STATUS:\s*(.+)", block)
        item["compliance_status"] = (
            comp_status_match.group(1).strip() if comp_status_match else "Unknown"
        )

        evidence.append(item)

    return evidence


# ─────────────────────────────────────────────────────────────────────────────
# SUBSYSTEM IDENTIFICATION FROM FREE TEXT
# ─────────────────────────────────────────────────────────────────────────────

def identify_subsystem(text: str) -> str:
    """Identify the primary subsystem mentioned in a text snippet."""
    text_lower = text.lower()
    for sub in SUBSYSTEMS:
        if sub in text_lower:
            return sub.title()
    return "Unknown"


# ─────────────────────────────────────────────────────────────────────────────
# COMPLIANCE EVIDENCE EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

def extract_compliance_evidence(text: str) -> List[Dict]:
    """Extract compliance standard references and their context from text."""
    evidence = []
    for rule in RULES:
        pattern = re.compile(
            r"(.{0,80}" + re.escape(rule) + r".{0,80})", re.IGNORECASE
        )
        matches = pattern.findall(text)
        for m in matches:
            evidence.append({"standard": rule.upper(), "context": m.strip()})
    return evidence


# ─────────────────────────────────────────────────────────────────────────────
# FULL PIPELINE RUNNER
# ─────────────────────────────────────────────────────────────────────────────

def run_pipeline(text: str) -> Dict:
    """Run the full NLP pipeline on a text document."""
    cleaned = clean_text(text)
    entities = extract_entities(cleaned)
    relations = extract_relations(cleaned)
    defect_evidence = extract_defect_evidence(text)  # keep original formatting
    compliance_evidence = extract_compliance_evidence(cleaned)

    return {
        "entities": entities,
        "relations": relations,
        "defect_evidence": defect_evidence,
        "compliance_evidence": compliance_evidence,
        "token_count": len(tokenize(cleaned)),
    }
