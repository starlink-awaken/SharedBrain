---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L3
Summary: Operator runbook for tenant lifecycle and EU economy operations.
Tags:
- operations
- tenant
- economy
- runbook
- multi-tenant
---

# Tenant + Economy Package Runbook

**Audience**: Operators / SRE  
**Scope**: Tenant lifecycle, quota changes, and EU economy verification for D-Cloud deployments

## Purpose

Use this page when you need to create, inspect, resize, or reconcile a tenant.
It is human-facing only. Machine-facing truth lives in code, CLI parsers, and release artifacts.

## Human docs vs machine artifacts

| Class | Where to look |
|---|---|
| Human-facing runbook | this page |
| CLI contract | `bin/bos_cli/tenant.py`, `bin/bos_cli/economy.py` |
| Architecture decision | `docs/adr/0003-m3-cloud-beta-multi-tenant.md` |
| Release governance / registries | `docs/04-releases/` |

## Maturity and blast radius

| Operation | Maturity | Blast radius | Notes |
|---|---|---|---|
| List tenants / inspect a tenant | `core` | low | Read-only. Safe first step before any change. |
| Create tenant | `mature` | medium | New tenant only, but it allocates quota and establishes billing identity. |
| Update quota | `mature` | medium-high | Changes enforcement immediately for that tenant. |
| Reset EU usage | `usable-but-narrow` | high | Clears usage counters. Use only with explicit approval. |
| Reconcile EU ledger | `usable-but-narrow` | high | Impacts finance/audit records. Keep a ticket trail. |
| Global economy review | `mature` | low | Read-only check of balance, ledger, and stats. |
| Pricing / policy changes | `emerging` | platform-wide | Treat as controlled rollout only. |

## Preflight checklist

Before any write operation:

1. Confirm the tenant ID, owner, and requested change.
2. Capture the current state.
3. Confirm the blast radius matches the change request.
4. Record the previous quota or balance before editing anything.

### Read-only checks

```bash
bos tenant list
bos tenant info <tenant_id>
bos economy balance --account global
bos economy ledger --limit 20
bos economy stats
```

## Tenant workflows

### Create a tenant

Use this for a new customer, environment, or internal tenant.

```bash
bos tenant create <tenant_id> <name> --quota <eu_quota>
bos tenant info <tenant_id>
```

**Verify**

- The tenant appears in `bos tenant list`.
- The quota matches the approved request.
- The tenant owner and quota are captured in the change record.

### Change quota

Use this when a tenant needs more or less EU headroom.

```bash
bos tenant info <tenant_id>
bos tenant set-quota <tenant_id> <new_quota>
bos tenant info <tenant_id>
```

**Blast-radius note**: this can throttle or unblock work immediately for that tenant.
If the tenant is already near limit, expect user-visible impact.

### Reset usage

Use this only after billing close, a correction request, or an approved incident fix.

```bash
bos tenant info <tenant_id>
bos tenant reset <tenant_id>
bos tenant info <tenant_id>
```

**Blast-radius note**: this is high risk because it rewrites the tenant’s usage view.
Do not use it as a shortcut for capacity planning.

## Economy workflows

### Inspect the economy state

Start here for balance or ledger questions.

```bash
bos economy balance --json
bos economy ledger --json --limit 20
bos economy monitor
```

**What to look for**

- unexpected balance drops
- ledger gaps
- repeated transactions
- a mismatch between tenant activity and EU consumption

### Reconcile ledger drift

Use this when the ledger and reported usage disagree.

1. Freeze further changes for the affected tenant.
2. Capture `bos economy ledger --json`.
3. Capture `bos tenant info <tenant_id>`.
4. Compare against the ticket or finance record.
5. Escalate if the drift is not explained by an approved change.

**Blast-radius note**: reconciliation can affect audit and billing outcomes.
Treat it as a controlled operator action, not a casual fix.

## Rollback guidance

| Change | Safe rollback |
|---|---|
| Quota increase | set the previous quota back with `bos tenant set-quota` |
| Quota decrease | restore the previous quota with `bos tenant set-quota` |
| Usage reset | no automatic undo; recover from ledger/audit evidence |
| Ledger reconciliation | re-run validation and escalate if the records still disagree |

## Escalation

Escalate immediately if:

- a quota change affects multiple tenants
- a ledger check shows unexplained balance drift
- a reset was applied to the wrong tenant
- the requested change crosses tenant, billing, or platform boundaries

## Related docs

- [Operations index](README.md)
- [SharedBrain docs hub](../README.md)
- [Tenant architecture decision](../adr/0003-m3-cloud-beta-multi-tenant.md)
- [CLI guide](../01-users/03-guides/cli-guide.md)

