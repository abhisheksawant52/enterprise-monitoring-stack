"""Load and validate Prometheus rule files.

A rule file is a mapping with a top-level ``groups`` list. Each group has a
``name`` and a list of ``rules``. Alerting rules must define ``alert``, ``expr``,
``labels.severity`` and ``annotations.summary``; recording rules define
``record`` and ``expr``. Each check is a pure function returning findings so it
is trivial to unit test.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

_VALID_SEVERITIES = {"info", "warning", "critical"}


@dataclass(frozen=True)
class Finding:
    """A single validation problem discovered in a rule file."""

    severity: str  # "warning" | "error"
    message: str
    source: str


def discover_rule_files(root: Path) -> list[Path]:
    """Return all ``*.yml`` / ``*.yaml`` files under *root* (a dir or a file)."""
    if root.is_file():
        return [root]
    return sorted(p for p in root.rglob("*") if p.suffix in {".yml", ".yaml"} and p.is_file())


def _load(path: Path) -> dict | None:
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        logger.warning("Unparseable rule file %s: %s", path, exc)
        return None
    return document if isinstance(document, dict) else None


def validate_document(document: dict, source: str) -> list[Finding]:
    """Validate a parsed rule document and return any findings."""
    findings: list[Finding] = []
    groups = document.get("groups")
    if not isinstance(groups, list) or not groups:
        return [Finding("error", "no 'groups' list found", source)]

    for group in groups:
        if not isinstance(group, dict) or not group.get("name"):
            findings.append(Finding("error", "group is missing a 'name'", source))
            continue
        rules = group.get("rules")
        if not isinstance(rules, list) or not rules:
            findings.append(Finding("warning", f"group '{group['name']}' has no rules", source))
            continue
        for rule in rules:
            findings.extend(_validate_rule(rule, group["name"], source))
    return findings


def _validate_rule(rule: object, group: str, source: str) -> list[Finding]:
    findings: list[Finding] = []
    if not isinstance(rule, dict):
        return [Finding("error", f"group '{group}': rule is not a mapping", source)]

    if "record" in rule:
        if not rule.get("expr"):
            findings.append(Finding("error", f"recording rule '{rule['record']}' has no 'expr'", source))
        return findings

    alert = rule.get("alert")
    if not alert:
        findings.append(Finding("error", f"group '{group}': rule has neither 'alert' nor 'record'", source))
        return findings
    if not rule.get("expr"):
        findings.append(Finding("error", f"alert '{alert}' has no 'expr'", source))

    labels = rule.get("labels") or {}
    severity = labels.get("severity") if isinstance(labels, dict) else None
    if not severity:
        findings.append(Finding("error", f"alert '{alert}' has no 'labels.severity'", source))
    elif severity not in _VALID_SEVERITIES:
        findings.append(
            Finding("warning", f"alert '{alert}' has unusual severity '{severity}'", source)
        )

    annotations = rule.get("annotations") or {}
    if not (isinstance(annotations, dict) and annotations.get("summary")):
        findings.append(Finding("error", f"alert '{alert}' has no 'annotations.summary'", source))
    return findings


def validate_file(path: Path) -> list[Finding]:
    """Load and validate a single rule file."""
    document = _load(path)
    if document is None:
        return [Finding("error", "file is not valid YAML mapping", str(path))]
    return validate_document(document, str(path))


def validate_path(root: Path) -> list[Finding]:
    """Validate every rule file under *root* and aggregate the findings."""
    findings: list[Finding] = []
    for path in discover_rule_files(root):
        findings.extend(validate_file(path))
    return findings
