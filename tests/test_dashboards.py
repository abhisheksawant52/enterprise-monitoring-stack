"""Unit tests for Grafana dashboard validation against the shipped dashboards."""

from pathlib import Path

from monitoring import dashboards

DASHBOARDS_DIR = Path(__file__).resolve().parents[1] / "grafana" / "dashboards"

GOOD = {
    "title": "Example",
    "schemaVersion": 39,
    "panels": [{"title": "CPU", "type": "timeseries"}],
}


def test_shipped_dashboards_have_no_errors():
    findings = dashboards.validate_path(DASHBOARDS_DIR)
    errors = [f for f in findings if f.severity == "error"]
    assert errors == [], errors


def test_shipped_dashboards_are_discovered():
    assert len(dashboards.discover_dashboards(DASHBOARDS_DIR)) == 2


def test_valid_dashboard_produces_no_findings():
    assert dashboards.validate_document(GOOD, "test") == []


def test_missing_title_and_schema_version_are_errors():
    findings = dashboards.validate_document({"panels": []}, "test")
    severities = {f.severity for f in findings}
    messages = " ".join(f.message for f in findings)
    assert "title" in messages
    assert "schemaVersion" in messages
    assert "error" in severities


def test_missing_panels_is_error():
    findings = dashboards.validate_document({"title": "x", "schemaVersion": 39}, "test")
    assert any("panels" in f.message and f.severity == "error" for f in findings)
