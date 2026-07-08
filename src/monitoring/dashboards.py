"""Load and validate Grafana dashboard JSON files.

A dashboard must be a JSON object with a non-empty ``title``, a list of
``panels``, and an integer ``schemaVersion``. Findings mirror the shape used by
:mod:`monitoring.rules` so the CLI can render both uniformly.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Finding:
    """A single validation problem discovered in a dashboard file."""

    severity: str  # "warning" | "error"
    message: str
    source: str


def discover_dashboards(root: Path) -> list[Path]:
    """Return all ``*.json`` files under *root* (a dir or a file)."""
    if root.is_file():
        return [root]
    return sorted(p for p in root.rglob("*.json") if p.is_file())


def _load(path: Path) -> dict | None:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        logger.warning("Invalid dashboard JSON %s: %s", path, exc)
        return None
    return document if isinstance(document, dict) else None


def validate_document(document: dict, source: str) -> list[Finding]:
    """Validate a parsed dashboard document and return any findings."""
    findings: list[Finding] = []

    if not document.get("title"):
        findings.append(Finding("error", "dashboard has no 'title'", source))

    panels = document.get("panels")
    if not isinstance(panels, list):
        findings.append(Finding("error", "dashboard has no 'panels' list", source))
    elif not panels:
        findings.append(Finding("warning", "dashboard has an empty 'panels' list", source))
    else:
        for index, panel in enumerate(panels):
            if not isinstance(panel, dict) or not panel.get("title"):
                findings.append(Finding("warning", f"panel #{index} has no 'title'", source))

    if not isinstance(document.get("schemaVersion"), int):
        findings.append(Finding("error", "dashboard has no integer 'schemaVersion'", source))

    return findings


def validate_file(path: Path) -> list[Finding]:
    """Load and validate a single dashboard file."""
    document = _load(path)
    if document is None:
        return [Finding("error", "file is not a valid JSON object", str(path))]
    return validate_document(document, str(path))


def validate_path(root: Path) -> list[Finding]:
    """Validate every dashboard under *root* and aggregate the findings."""
    findings: list[Finding] = []
    for path in discover_dashboards(root):
        findings.extend(validate_file(path))
    return findings
