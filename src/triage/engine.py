from __future__ import annotations

import re

from triage.playbook import Finding, Playbook, PlaybookRule


def _extract_quote(document: str, needle: str) -> str:
    lines = document.splitlines()
    for line in lines:
        if needle.lower() in line.lower():
            return line.strip()
    return needle[:120]


def _rule_violated(rule: PlaybookRule, document: str) -> tuple[bool, str]:
    matchers = rule.matchers
    upper_doc = document.upper()

    if matchers.pattern and not re.search(matchers.pattern, document):
        return True, "No valid PO reference found" if "PO" in rule.id else rule.escalate_when

    for token in matchers.must_contain:
        if token.lower() not in document.lower():
            return True, f"Missing required element: {token}"

    for token in matchers.must_not_contain:
        if token.lower() in document.lower():
            return True, _extract_quote(document, token)

    if rule.id == "INV-005":
        total_match = re.search(r"Total:\s*\$?([\d,]+(?:\.\d+)?)", document)
        tax_line = next((line for line in document.splitlines() if "tax id" in line.lower()), "")
        tax_missing = not tax_line or "n/a" in tax_line.lower() or tax_line.strip().endswith(":")
        if total_match:
            total = float(total_match.group(1).replace(",", ""))
            if total > 1000 and tax_missing:
                return True, tax_line or "No tax identifier provided"

    return False, ""


def triage_with_rules(playbook: Playbook, document: str, document_name: str) -> dict:
    findings: list[Finding] = []
    clean_rules: list[str] = []

    for rule in playbook.rules:
        violated, evidence = _rule_violated(rule, document)
        if violated:
            quote = _extract_quote(document, evidence) if evidence else rule.escalate_when
            findings.append(
                Finding(
                    rule_id=rule.id,
                    title=rule.title,
                    severity=rule.severity,
                    quote=quote,
                    suggested_fix=rule.suggested_fix,
                )
            )
        else:
            clean_rules.append(rule.id)

    severities = [finding.severity for finding in findings]
    if "red" in severities:
        verdict = "red"
    elif "amber" in severities:
        verdict = "amber"
    else:
        verdict = "green"

    report = {
        "document_name": document_name,
        "document_type": playbook.document_types[0],
        "verdict": verdict,
        "findings": [finding.model_dump() for finding in findings],
        "clean_rules": clean_rules,
    }
    return report
