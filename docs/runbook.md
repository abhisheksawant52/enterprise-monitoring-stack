# Alert Runbook

This runbook describes each alert shipped in `prometheus/rules/`, what it means,
and the recommended first response. Alerts route through Alertmanager to the
Slack/email receivers defined in `alertmanager/alertmanager.yml`.

## Node alerts (`node.rules.yml`)

### HighCpuUsage (warning)
- **Meaning:** CPU utilization above 85% for 10 minutes on a node.
- **First response:** Identify the top processes (`top`, `pidstat`). Check for a
  runaway job or deploy. Scale out or throttle the workload if sustained.

### HighMemoryUsage (warning)
- **Meaning:** Memory utilization above 90% for 10 minutes.
- **First response:** Inspect memory by process. Look for leaks or cache growth.
  Restart the offending service or add capacity if legitimate demand.

### DiskSpaceLow (critical)
- **Meaning:** A non-tmpfs filesystem has less than 10% free space.
- **First response:** Find large directories (`du -sh /*`). Rotate/compress logs,
  clean package caches, expand the volume. Do not delete unknown data blindly.

### NodeDown (critical)
- **Meaning:** `node-exporter` on a host has been unreachable for 5 minutes.
- **First response:** Confirm the host is reachable (`ping`, SSH). Check the
  exporter service and firewall. If the host is truly down, follow the
  host-recovery procedure.

## Service alerts (`service.rules.yml`)

### HighErrorRate (critical)
- **Meaning:** More than 5% of requests to a service return 5xx over 5 minutes.
- **First response:** Check recent deploys and roll back if correlated. Inspect
  application logs and downstream dependencies (DB, cache, upstream APIs).

### HighLatencyP99 (warning)
- **Meaning:** p99 request latency above 1s for 10 minutes.
- **First response:** Look for saturation (CPU, DB connections, GC). Check slow
  queries and downstream latency. Consider scaling or shedding load.

### ServiceDown (critical)
- **Meaning:** A service scrape target has been down for 2 minutes.
- **First response:** Verify the service is running and the `/metrics` endpoint
  responds. Check the deployment, container health, and readiness probes.

### TargetMissing (warning)
- **Meaning:** Any Prometheus scrape target has been unreachable for 5 minutes.
- **First response:** Confirm the target address and port. Check network policy
  and that the exporter is exposed. Update scrape config if the target moved.

## Escalation

Critical alerts page the on-call engineer. If an alert cannot be resolved within
the SLA, escalate to the service owner listed in `.github/CODEOWNERS`.
