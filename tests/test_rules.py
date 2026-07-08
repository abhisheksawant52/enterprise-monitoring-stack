"""Unit tests for Prometheus rule validation against the shipped rule files."""

from pathlib import Path

from monitoring import rules

RULES_DIR = Path(__file__).resolve().parents[1] / "prometheus" / "rules"

GOOD_ALERT = {
    "groups": [
        {
            "name": "node.rules",
            "rules": [
                {
                    "alert": "HighCpuUsage",
                    "expr": "cpu > 85",
                    "for": "10m",
                    "labels": {"severity": "warning"},
                    "annotations": {"summary": "High CPU"},
                }
            ],
        }
    ]
}

MISSING_FIELDS = {
    "groups": [
        {
            "name": "broken.rules",
            "rules": [{"alert": "NoExpr", "labels": {}, "annotations": {}}],
        }
    ]
}


def test_shipped_rule_files_have_no_errors():
    findings = rules.validate_path(RULES_DIR)
    errors = [f for f in findings if f.severity == "error"]
    assert errors == [], errors


def test_shipped_rule_files_are_discovered():
    assert len(rules.discover_rule_files(RULES_DIR)) == 3


def test_valid_alert_produces_no_findings():
    assert rules.validate_document(GOOD_ALERT, "test") == []


def test_missing_expr_severity_and_summary_are_errors():
    findings = rules.validate_document(MISSING_FIELDS, "test")
    messages = " ".join(f.message for f in findings)
    assert "expr" in messages
    assert "severity" in messages
    assert "summary" in messages
    assert all(f.severity == "error" for f in findings)


def test_missing_groups_is_error():
    findings = rules.validate_document({}, "test")
    assert findings and findings[0].severity == "error"
