from triage.engine import triage_with_rules
from triage.playbook import load_playbook


def test_clean_invoice_is_green():
    playbook = load_playbook(__import__("pathlib").Path("playbooks/invoice_policy.yaml"))
    document = (__import__("pathlib").Path("samples/invoice-clean-01.txt")).read_text()
    report = triage_with_rules(playbook, document, "invoice-clean-01.txt")
    assert report["verdict"] == "green"
    assert not report["findings"]
