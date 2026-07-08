# Enterprise Monitoring Stack

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/enterprise-monitoring-stack/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/enterprise-monitoring-stack/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A production-shaped observability stack — **Prometheus**, **Alertmanager**, and
**Grafana** — shipped with real alert rules, recording rules, provisioned
dashboards, and **`monstack`**, a small Python CLI that validates the
configuration before it reaches a cluster.

## Overview

Monitoring repositories tend to rot: alert rules drift from valid PromQL,
dashboards lose their `schemaVersion`, and nobody notices until an alert fails
to fire. This project treats the monitoring configuration as code — every rule
file and dashboard is validated in CI, and the whole stack can be brought up
locally with a single `docker compose up`.

It is aimed at platform, SRE, and DevOps engineers who want a batteries-included
starting point that is safe to extend: no secrets in the repo, sensible alert
thresholds, and a validation gate that keeps the configuration honest.

## Architecture

```mermaid
flowchart LR
    subgraph Targets
        NE[node-exporter]
        SVC[Application services]
    end
    NE --> PROM[Prometheus]
    SVC --> PROM
    PROM -->|fires alerts| AM[Alertmanager]
    AM -->|routes| SLACK[Slack]
    AM -->|routes| EMAIL[Email]
    PROM -->|data source| GRAF[Grafana]
    AM -->|data source| GRAF
```

Components:

- **Prometheus** — scrapes targets, evaluates alert and recording rules, and
  forwards firing alerts to Alertmanager.
- **Alertmanager** — deduplicates, groups, inhibits, and routes alerts to Slack
  and email receivers by severity.
- **Grafana** — provisioned with Prometheus and Alertmanager data sources plus
  the Node Overview and Service SLO dashboards.
- **node-exporter** — exposes host CPU, memory, disk, and network metrics.
- **`monstack` CLI** — validates rule files and dashboards; wired into CI.

## Features

- Real alert rules for nodes (CPU, memory, disk, node-down) and services (error
  rate, p99 latency, service-down, target-missing).
- Recording rules that pre-compute common utilization and error-rate ratios.
- Alertmanager route tree with severity-based receivers and inhibition rules;
  secrets are injected via environment variables, never committed.
- Grafana provisioning for data sources and dashboards, plus two valid,
  templated dashboards.
- `monstack lint` validates every rule file and dashboard and exits non-zero on
  errors, gating CI.
- Open-source hygiene: MIT license, contributing/security policies, pre-commit
  hooks, issue/PR templates, CODEOWNERS, and Dependabot.

## Tech Stack

Prometheus · Alertmanager · Grafana · node-exporter · Python 3.11+ · Click ·
PyYAML · jsonschema · pytest · ruff · black · Docker Compose · GitHub Actions

## Getting Started

### Prerequisites

- Docker and Docker Compose (to run the stack)
- Python 3.11+ (to run the validation CLI)

### Run the stack

```bash
cp .env.example .env   # fill in real values before starting
docker compose up -d
```

Then browse to:

- Prometheus — http://localhost:9090
- Alertmanager — http://localhost:9093
- Grafana — http://localhost:3000 (admin / `$GRAFANA_ADMIN_PASSWORD`)

### Install and run the validator

```bash
make install                                  # pip install -e ".[dev]"
monstack lint prometheus/rules grafana/dashboards
make validate                                 # same, via make
make test                                     # run the unit tests
```

`monstack` also exposes `validate-rules <dir>` and `validate-dashboards <dir>`
for targeted checks.

## Project Structure

```text
enterprise-monitoring-stack/
├── prometheus/
│   ├── prometheus.yml              # global scrape + alerting config
│   └── rules/
│       ├── node.rules.yml          # host alerts
│       ├── service.rules.yml       # service alerts
│       └── recording.rules.yml     # precomputed series
├── alertmanager/
│   └── alertmanager.yml            # routes, receivers, inhibit rules
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/datasources.yaml
│   │   └── dashboards/dashboards.yaml
│   └── dashboards/
│       ├── node-overview.json
│       └── service-slo.json
├── src/monitoring/                 # monstack CLI + validators
│   ├── cli.py
│   ├── config.py
│   ├── dashboards.py
│   └── rules.py
├── tests/                          # unit tests over the shipped configs
├── docs/runbook.md                 # alert runbook
├── docker-compose.yml
├── pyproject.toml
└── .env.example
```

## Configuration

Runtime secrets are supplied through environment variables (see
[`.env.example`](.env.example)). Copy it to `.env` and fill in real values.

| Variable                  | Used by      | Description                              |
| ------------------------- | ------------ | ---------------------------------------- |
| `GRAFANA_ADMIN_PASSWORD`  | Grafana      | Initial admin password                   |
| `SLACK_WEBHOOK_URL`       | Alertmanager | Incoming webhook for Slack notifications |
| `SMTP_HOST`               | Alertmanager | SMTP server host                         |
| `SMTP_PORT`               | Alertmanager | SMTP server port                         |
| `SMTP_FROM`               | Alertmanager | From address for alert emails            |
| `SMTP_USERNAME`           | Alertmanager | SMTP auth username                       |
| `SMTP_PASSWORD`           | Alertmanager | SMTP auth password                       |
| `ALERT_EMAIL_TO`          | Alertmanager | Destination address for critical alerts  |

## Deployment

The included `docker-compose.yml` is the reference deployment: it mounts the
configuration read-only and persists Prometheus, Alertmanager, and Grafana data
in named volumes.

For Kubernetes, the same assets map cleanly onto the community Helm charts —
mount `prometheus/rules/*` as rule ConfigMaps, `alertmanager/alertmanager.yml`
as the Alertmanager config, and the Grafana `provisioning/` and `dashboards/`
trees as sidecar-loaded ConfigMaps. The `monstack lint` gate runs the same way
in any CI system, keeping the configuration valid regardless of the runtime.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request.

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md). Do not
open public issues for security reports.

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
