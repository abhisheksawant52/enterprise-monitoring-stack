"""Path settings for the monitoring stack assets.

Kept dependency-free (plain dataclass + environment variables) so the CLI can be
run without installing pydantic. Paths default to the repository layout and can
be overridden via ``MONSTACK_*`` environment variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env_path(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default))


@dataclass(frozen=True)
class Settings:
    """Filesystem locations for the monitoring configuration assets."""

    repo_root: Path = field(default_factory=lambda: _env_path("MONSTACK_ROOT", "."))
    rules_dir: Path = field(default_factory=lambda: _env_path("MONSTACK_RULES_DIR", "prometheus/rules"))
    dashboards_dir: Path = field(
        default_factory=lambda: _env_path("MONSTACK_DASHBOARDS_DIR", "grafana/dashboards")
    )

    def resolved_rules_dir(self) -> Path:
        return self.rules_dir if self.rules_dir.is_absolute() else self.repo_root / self.rules_dir

    def resolved_dashboards_dir(self) -> Path:
        return (
            self.dashboards_dir
            if self.dashboards_dir.is_absolute()
            else self.repo_root / self.dashboards_dir
        )


def load_settings() -> Settings:
    """Return settings populated from the environment (or defaults)."""
    return Settings()
