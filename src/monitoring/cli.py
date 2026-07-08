"""Command-line entrypoint for ``monstack``.

Validates the Prometheus rule files and Grafana dashboards that ship with this
repository. Exits non-zero when any error-severity finding is present so it can
gate CI.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import click

from . import __version__, dashboards, rules


def _configure_logging() -> None:
    logging.basicConfig(
        level=os.environ.get("MONSTACK_LOG_LEVEL", "INFO"),
        format="%(levelname)s %(name)s: %(message)s",
    )


def _report(findings: list, kind: str) -> bool:
    """Print findings; return True if any error-severity finding is present."""
    if not findings:
        click.echo(f"{kind}: no issues found.")
        return False
    has_error = False
    for finding in findings:
        marker = finding.severity.upper()
        if finding.severity == "error":
            has_error = True
        click.echo(f"[{marker}] {finding.source}: {finding.message}")
    errors = sum(1 for f in findings if f.severity == "error")
    click.echo(f"{kind}: {len(findings)} finding(s), {errors} error(s).")
    return has_error


@click.group()
@click.version_option(__version__, prog_name="monstack")
def main() -> None:
    """Validate monitoring-stack configuration assets."""
    _configure_logging()


@main.command("validate-rules")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def validate_rules(path: Path) -> None:
    """Validate Prometheus rule files under PATH."""
    if _report(rules.validate_path(path), "rules"):
        sys.exit(1)


@main.command("validate-dashboards")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def validate_dashboards(path: Path) -> None:
    """Validate Grafana dashboard JSON under PATH."""
    if _report(dashboards.validate_path(path), "dashboards"):
        sys.exit(1)


@main.command("lint")
@click.argument("rules_path", type=click.Path(exists=True, path_type=Path))
@click.argument("dashboards_path", type=click.Path(exists=True, path_type=Path))
def lint(rules_path: Path, dashboards_path: Path) -> None:
    """Validate both rule files (RULES_PATH) and dashboards (DASHBOARDS_PATH)."""
    rules_error = _report(rules.validate_path(rules_path), "rules")
    dashboards_error = _report(dashboards.validate_path(dashboards_path), "dashboards")
    if rules_error or dashboards_error:
        sys.exit(1)


if __name__ == "__main__":  # pragma: no cover
    main()
