# Playbook Triage

**A general framework for triaging documents against plain-English rules a
domain expert owns, not a developer.**

## Why this exists

Built originally to triage legal contracts (FirstPass). Generalised here
because the pattern — a non-technical owner maintains a YAML playbook, the
tool does recognition, a human keeps judgement — applies well beyond legal:
compliance review, support ticket routing, invoice checking, anything with a
queue and known-good/known-bad patterns.

## The pattern

```
document in
    |
    v
[1] classify document type
    |
    v
[2] compare against a PLAYBOOK (plain-English rules, YAML, owned by a domain expert)
    |
    v
[3] triage report: green (standard) / amber (known deviation, drafted fix) / red (needs a human)
```

The tool never approves anything on its own. It sorts the queue and drafts
the boring 80% of the response. A human decides everything that matters.

## Demonstrated on: invoice anomaly detection (accounts payable)

The example playbook [`playbooks/invoice_policy.yaml`](playbooks/invoice_policy.yaml)
checks vendor invoices against finance policy: valid PO references, approved
vendors, standard payment terms, line-item detail, and tax identifiers on
high-value invoices. Synthetic sample invoices in `samples/` include one clean
document and three with deliberately seeded violations.

## Evaluation

The metric that matters is **recall on the worst-case category** ("red") — a
false positive costs a few minutes of human review; a false negative lets
something bad through. See `evals/` for the labelled test set and scorer, and
[`docs/results.md`](docs/results.md) for the numbers.

| Metric | Result |
|---|---|
| Red-flag recall | 100.0% (3/3) |
| Overall flag recall (amber+red) | 100.0% (4/4) |
| False positive rate on clean documents | 0.0% |

## Reproduce it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
PYTHONPATH=src python -m triage.run samples/ --playbook playbooks/invoice_policy.yaml --out results/
python evals/run_evals.py
pytest
```

## Repo structure

```
src/triage/     triage engine, report rendering, CLI
playbooks/      plain-English rule sets (YAML) + schema
samples/        synthetic example documents
evals/          labelled expectations + scorer
docs/           eval results
```

## Design decisions worth reading the code for

- **Why the playbook is YAML and not code**: Finance or legal owners can edit
  rules without a deploy. The runner stays stable; policy changes are data.
- **Why one model call per document instead of a multi-step pipeline**: Triage
  is a single holistic judgement against all rules. One structured pass keeps
  latency predictable and makes evals reproducible. A rules engine path is
  included for deterministic regression tests; swap `--provider anthropic` when
  documents are messier than structured invoices.
- **Why every finding must quote the source document verbatim**: Reviewers need
  to verify flags in seconds. A quote anchors trust and prevents the model from
  inventing violations.
