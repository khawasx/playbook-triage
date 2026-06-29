# Playbook schema

Each playbook YAML file contains:

```yaml
name: string
domain: string
document_types: [string]
rules:
  - id: string            # stable identifier, e.g. INV-001
    title: string
    expected: string      # what "good" looks like in plain English
    escalate_when: string # human-readable trigger condition
    severity: amber|red   # severity when rule fires
    suggested_fix: string
    matchers:             # optional machine-checkable hints for the rules engine
      must_contain: [string]
      must_not_contain: [string]
      pattern: string     # optional regex
```

Rules are owned by domain experts. Developers implement the runner; experts
maintain the YAML.
