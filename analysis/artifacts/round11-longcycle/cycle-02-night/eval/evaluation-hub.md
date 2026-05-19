---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Phase5 Evaluation Hub Report

- Timestamp: `2026-04-25T16:14:16.269175+00:00`
- Gate Passed: `True`
- Trend Delta: `+0.00`

## Scorecard

| Dimension | Score | Floor |
|---|---:|---:|
| Quality | 90.00 | 70.00 |
| SLO | 100.00 | 70.00 |
| Risk | 90.00 | 60.00 |
| DX | 100.00 | 65.00 |
| Total | 94.00 | 80.00 |

## Gate Reasons

- All thresholds satisfied.

## Scenario Gates

| Scenario | Metric | Score | Floor | Passed | Evidence |
|---|---|---:|---:|---|---|
| release-readiness | quality | 90.00 | 70.00 | True | release baseline checks and risks |
| runtime-resilience | slo | 100.00 | 70.00 | True | fault stress pass ratio |
| governance-risk-control | risk | 90.00 | 60.00 | True | governance signals and risk penalties |
| ecosystem-dx | dx | 100.00 | 65.00 | True | dependency/startup hygiene + compatibility coverage 81.25 |

## Trend Snapshot

- Direction: `steady`
- Samples: `2`
- Recent Average (last 5): `94.00`

## Release Gate Evidence

- [PASS] baseline-overall: overall_status=warning (/Volumes/Workspace/SharedBrain/analysis/artifacts/round11-longcycle/cycle-02-night/baseline/release-baseline.json)
- [PASS] fault-stress: failed=0, total=3 (/Volumes/Workspace/SharedBrain/analysis/artifacts/round11-longcycle/cycle-02-night/fault-stress-summary.json)
- [PASS] evaluation-gate: score_total=94.00 (evaluation-hub)
- [PASS] governance-decision: decision=auto_approved, risk=low (governance-observability-bridge)
- [PASS] compatibility-coverage: coverage=81.25 (/Volumes/Workspace/SharedBrain/analysis/artifacts/round11-longcycle/cycle-02-night/compat/protocol-compatibility.json)

## Governance Decision

- Decision: `auto_approved`
- Risk Level: `low`
- Approval Required: `False`
- Approval Request ID: ``
