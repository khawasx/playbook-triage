from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class RuleMatcher(BaseModel):
    must_contain: list[str] = Field(default_factory=list)
    must_not_contain: list[str] = Field(default_factory=list)
    pattern: str | None = None


class PlaybookRule(BaseModel):
    id: str
    title: str
    expected: str
    escalate_when: str
    severity: Literal["amber", "red"]
    suggested_fix: str
    matchers: RuleMatcher = Field(default_factory=RuleMatcher)


class Playbook(BaseModel):
    name: str
    domain: str
    document_types: list[str]
    rules: list[PlaybookRule]


class Finding(BaseModel):
    rule_id: str
    title: str
    severity: Literal["green", "amber", "red"]
    quote: str
    suggested_fix: str | None = None


class TriageReport(BaseModel):
    document_name: str
    document_type: str
    verdict: Literal["green", "amber", "red"]
    findings: list[Finding]
    clean_rules: list[str]


def load_playbook(path: Path) -> Playbook:
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return Playbook.model_validate(data)
