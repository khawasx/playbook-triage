from __future__ import annotations

from typing import Any


def render_markdown_report(report: dict[str, Any]) -> str:
    lines = [
        f"# Triage report: {report['document_name']}",
        "",
        f"**Verdict:** {report['verdict'].upper()}",
        f"**Document type:** {report['document_type']}",
        "",
    ]

    findings = report.get("findings", [])
    if findings:
        lines.append("## Flagged items")
        lines.append("")
        for item in findings:
            lines.extend(
                [
                    f"### {item['rule_id']} — {item['title']} ({item['severity'].upper()})",
                    f"> {item['quote']}",
                    f"Suggested fix: {item.get('suggested_fix', 'N/A')}",
                    "",
                ]
            )
    else:
        lines.append("No flags. Document matches all playbook rules.")
        lines.append("")

    clean = report.get("clean_rules", [])
    if clean:
        lines.append("<details>")
        lines.append("<summary>Rules matched cleanly</summary>")
        lines.append("")
        for rule_id in clean:
            lines.append(f"- {rule_id}")
        lines.append("")
        lines.append("</details>")

    return "\n".join(lines)
