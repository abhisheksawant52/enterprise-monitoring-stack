# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- Prometheus configuration with node, service, and recording rule files.
- Alertmanager routing tree, Slack/email receivers, and inhibition rules.
- Grafana provisioning (Prometheus + Alertmanager datasources, dashboard
  provider) and Node Overview / Service SLO dashboards.
- `docker-compose.yml` running Prometheus, Alertmanager, Grafana, and
  node-exporter with consistent ports and mounted configuration.
- `monstack` CLI (`validate-rules`, `validate-dashboards`, `lint`) with unit
  tests validating the shipped rule files and dashboards.
- Alert runbook, README with architecture diagram, and `.env.example`.
- Open-source project files: LICENSE (MIT), CONTRIBUTING, SECURITY,
  CODE_OF_CONDUCT, CI workflow, pre-commit hooks, issue/PR templates,
  CODEOWNERS, and Dependabot.
