from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml


def score_results(results_dir: Path, labels_path: Path) -> dict[str, float]:
    labels = yaml.safe_load(labels_path.read_text(encoding="utf-8"))["documents"]

    red_expected = 0
    red_found = 0
    flag_expected = 0
    flag_found = 0
    clean_docs = 0
    false_positives = 0

    for doc_name, expected in labels.items():
        result_path = results_dir / f"{Path(doc_name).stem}.json"
        report = json.loads(result_path.read_text(encoding="utf-8"))
        findings = {(f["rule_id"], f["severity"]) for f in report["findings"]}
        required = {(item["rule_id"], item["severity"]) for item in expected["required_flags"]}
        forbidden = set(expected.get("forbidden_flags", []))

        for rule_id, severity in required:
            flag_expected += 1
            if (rule_id, severity) in findings:
                flag_found += 1
            if severity == "red":
                red_expected += 1
                if (rule_id, severity) in findings:
                    red_found += 1

        if expected["expected_verdict"] == "green":
            clean_docs += 1
            flagged_ids = {rule_id for rule_id, _ in findings}
            if flagged_ids.intersection(forbidden):
                false_positives += 1

    return {
        "red_flag_recall": red_found / red_expected if red_expected else 1.0,
        "overall_flag_recall": flag_found / flag_expected if flag_expected else 1.0,
        "false_positive_rate_clean": false_positives / clean_docs if clean_docs else 0.0,
        "red_expected": float(red_expected),
        "red_found": float(red_found),
        "flag_expected": float(flag_expected),
        "flag_found": float(flag_found),
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    results_dir = root / "results"
    labels_path = root / "evals" / "labels.yaml"
    metrics = score_results(results_dir, labels_path)

    docs_dir = root / "docs"
    docs_dir.mkdir(exist_ok=True)
    report = (
        "# Playbook triage eval results\n\n"
        f"- Red-flag recall: {metrics['red_flag_recall'] * 100:.1f}% "
        f"({int(metrics['red_found'])}/{int(metrics['red_expected'])})\n"
        f"- Overall flag recall (amber+red): {metrics['overall_flag_recall'] * 100:.1f}% "
        f"({int(metrics['flag_found'])}/{int(metrics['flag_expected'])})\n"
        f"- False positive rate on clean documents: {metrics['false_positive_rate_clean'] * 100:.1f}%\n"
    )
    (docs_dir / "results.md").write_text(report, encoding="utf-8")
    print(report)

    if metrics["red_flag_recall"] < 1.0:
        sys.exit(1)


if __name__ == "__main__":
    main()
