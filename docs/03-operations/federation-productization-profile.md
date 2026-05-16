---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L2
Summary: Canonical federation productization tiers with default path, risk boundary, and SLO expectations.
Tags:
  - federation
  - operations
  - governance
  - slo
---

## Ecosystem boundary notice

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`
>
> Federation is an **ecosystem growth surface** (maturity: `usable-but-narrow` to `emerging`, tiered by deployment). The `single-node` tier is the only baseline default. Promotion to higher tiers requires explicit governance approval. Federation tiers are never runtime core.
>
> **Minimum supported journey — Federation**: `single-node-baseline -> promotion-review -> trusted-cluster-rollout -> tier-health-check`  
> **Fallback**: demote from current tier to a lower-risk tier, ending at `single-node`  
> **Journey ID**: `federation-min-supported-journey`  
> **Primary actor**: operator  
> **Proof artifact**: `analysis/wave5_evidence/S11_federation_multinode.log`
>
> For readiness, rollback, and fail-close posture, see:
> - `docs/03-operations/ecosystem-productization-profile.md`
> - `docs/03-operations/ecosystem-rollback-runbook.md` (Federation rollback path section)

## Fail-close and rollback

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Partition health breach | Fail-close to lower tier | Demote tier; confirm SLO recovery | Lower tier, ending at single-node | Health snapshot + partition log |
| Tier promotion evidence missing | Fail-close (block promotion) | Do not promote; require evidence | Hold at current lower tier | Evidence gap record |
| Cross-domain trust contract gap | Fail-close on affected domain | Isolate domain; demote | Lower tier or single-node | Trust contract audit |
| Rollback rehearsal missing for promoted tier | Fail-close (block) | Require rehearsal before production-critical use | n/a | Rehearsal record |

Machine-readable contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`

# Federation Productization Profile

This page defines the canonical federation productization tiers for operations and release governance.

Machine-readable source of truth: `docs/04-releases/_truth/federation-productization-profile.json`.

## Tier summary

| Tier | Default path | Risk boundary | SLO expectation |
|---|---|---|---|
| `single-node` | ✅ Yes | One node/instance owned by one control domain; blast radius remains local | Availability 99.5%, p95 latency ≤ 500ms, RTO 30m, RPO 15m |
| `trusted-cluster` | No | Trusted multi-node cluster in one administrative domain with coordinated failover | Availability 99.9%, p95 latency ≤ 350ms, RTO 20m, RPO 10m |
| `wan-federation` | No | Multi-domain WAN federation with explicit trust contracts and partition risk | Availability 99.95%, p95 latency ≤ 700ms, RTO 45m, RPO 20m |

## Federation Golden Path

The canonical sequence every operator follows from first deployment through trusted rollout. Federation is an **ecosystem growth surface** — it is never runtime core.

| Step | ID | Description |
|---|---|---|
| 1 | `single-node-baseline` | Deploy and validate a single-node instance. Confirm SLO baseline. |
| 2 | `promotion-review` | Open a governance approval record. Supply proof artifacts and rollback rehearsal evidence. |
| 3 | `trusted-cluster-rollout` | Roll out to `trusted-cluster` tier only after explicit governance approval. |
| 4 | `tier-health-check` | Confirm SLO recovery and partition health. Close the promotion record. |

**Fallback / demotion path**: demote from the current tier to a lower-risk tier, ending at `single-node`.  
See `docs/03-operations/ecosystem-rollback-runbook.md` (Federation rollback path section) for the full demotion procedure.

### Acceptance checks per step

Run these commands to confirm each golden-path step before advancing.

```bash
# Step 1 – single-node-baseline
bos health                          # system health green
bos pulse --follow --metrics --slo  # SLO baseline confirmed

# Step 2 – promotion-review (run before submitting approval record)
bos health                          # no degradation
# verify proof artifact exists:
ls analysis/wave5_evidence/S11_federation_multinode.log

# Step 3 – trusted-cluster-rollout
kubectl get pods -n sharedbrain      # all pods stable
bos pulse --follow --metrics --slo   # burn rate within budget

# Step 4 – tier-health-check
bos pulse --follow --metrics --slo   # SLO recovered / sustained
bos health                           # single post-rollout health confirmation
kubectl get pods -n sharedbrain       # confirm stable pod count
```

## Default path and governance boundary

1. **Default deployment path** is `single-node`.
2. Promotion to `trusted-cluster` or `wan-federation` requires explicit governance approval and rollback evidence.
3. `wan-federation` is treated as a bounded productionization tier, not a universal default.

## Operational expectations by tier

### `single-node`
- Use as the baseline operational route for first production success.
- Weekly error-budget review is sufficient when health is stable.

### `trusted-cluster`
- Require coordinated maintenance windows and rollback rehearsal.
- Perform daily burn-rate checks and cross-node failover validation.

### `wan-federation`
- Require staged rollouts by domain/region.
- Continuously monitor partition health and burn-rate signals.
- Keep explicit fallback contracts per federated domain.

## Alignment with existing governance artifacts

- Ops governance workflow: `docs/03-operations/ops-governance-workflow.md`
- SLO baseline: `docs/40-operations/43-slo-baseline.md`
- Ecosystem readiness policy: `docs/04-releases/_truth/ecosystem-readiness-policy.json`
- Federation profile truth artifact: `docs/04-releases/_truth/federation-productization-profile.json`

Use this document for human-facing operations guidance and the JSON artifact for CI/governance automation.
