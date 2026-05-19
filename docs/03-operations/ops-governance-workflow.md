---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-12'
Authority: docs/AGENTS.md
Layer: L2
Summary: Canonical ops governance workflow from trigger intake to post-incident artifacts.
Tags:
- operations
- governance
- workflow
- incident-response
---

# Ops Governance Workflow (Canonical)

## 1) Journey friction this page resolves

Historical links under `docs/40-operations/` still exist for compatibility, while canonical
operations guidance is in `docs/03-operations/`. This split creates friction during incidents:
operators often find command docs, but not a single governance workflow with required outputs.

This page is the canonical path for **ops/governance/workflow** execution.

## 2) Entry point

- Start here for new workflows: `docs/03-operations/ops-governance-workflow.md`
- If you arrived from legacy paths, use `docs/40-operations/47-ops-governance-workflow.md`
  and return to this canonical page.
- For executable operations, use canonical runbook `docs/03-operations/runbook.md`.
- Legacy runbook path `docs/40-operations/46-runbook.md` is compatibility-only.

## 3) Step-by-step path and expected artifacts

| Step | Action | Source docs | Expected output / artifact |
|---|---|---|---|
| 1 | Intake and classify incident/change (P0/P1/P2) | [runbook.md](runbook.md) | Incident severity + owner assigned (ticket/issue) |
| 2 | Validate runtime health and blast radius | [health-check.md](health-check.md), [monitoring.md](monitoring.md) | Health snapshot (metrics/alerts/log excerpts) attached to incident |
| 3 | Execute remediation or rollback | [deployment.md](deployment.md), [runbook.md](runbook.md) | Action log with exact commands and timestamps |
| 4 | Verify recovery against SLO baselines | [../40-operations/43-slo-baseline.md](../40-operations/43-slo-baseline.md) | Recovery validation note: latency/error/SLA status |
| 5 | Close loop with post-incident governance | [troubleshooting.md](troubleshooting.md) | Post-incident record with root cause, follow-up actions, due dates |

## 4) Executable command chain (copy/paste baseline)

Run this baseline chain to close the workflow without path ambiguity:

```bash
# Step 1/2: canonical live pulse + latest service evidence
bos pulse --follow
kubectl logs -n sharedbrain -l app=sharedbrain-bos --tail=50

# Step 3: execute remediation / controlled restart
kubectl rollout restart deploy/sharedbrain-bos -n sharedbrain
kubectl rollout status deploy/sharedbrain-bos -n sharedbrain

# Step 4: record dashboard/slo validation context
bos pulse --follow --metrics --slo
```

Attach command output snippets (or screenshots) to the same incident/change record.

## 6) Ecosystem promotion approval

When approving an ecosystem surface (plugin, MCP, or federation) for production-critical use, the governance workflow requires the following artifacts to be referenced in the approval record:

- `docs/04-releases/_truth/ecosystem-supported-journeys.json`
- `docs/04-releases/_truth/ecosystem-fail-close-contract.json`
- `docs/04-releases/_truth/ecosystem-operator-readiness.json`

The approval decision must explicitly answer:

| Question | Required answer |
|---|---|
| Default path? | Exact default route for this surface |
| Fallback path? | Exact fallback to runtime core or lower tier |
| Fail-close posture? | fail-close or bounded degrade with risk label |
| Rollback rehearsal complete? | true (required for r3-production) |
| Proof artifacts attached? | list of evidence logs or truth artifacts |

For surface-specific rollback procedures, see `docs/03-operations/ecosystem-rollback-runbook.md`.  
For the governance readiness checklist, see `docs/03-operations/ecosystem-governance-readiness.md`.

## 5) Done criteria (workflow productization boundary)

Before marking an ops/governance workflow complete, ensure:

1. A single incident/change record links all evidence.
2. Step 2 and Step 4 artifacts are attached (health snapshot + SLO validation).
3. Follow-up items have owners and deadlines.
4. Command transcript proves canonical chain execution (`bos pulse --follow` + rollout steps).
