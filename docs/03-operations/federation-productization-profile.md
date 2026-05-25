---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs/operations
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
> **Proof artifacts**: `docs/04-releases/_truth/federation-productization-profile.json`, `docs/03-operations/federation-productization-profile.md`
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

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责定义 federation growth surface 的 tier model、golden path、governance boundary 与 acceptance checks。
它面向 operator 与 governance owner，帮助他们判断 federation 何时只能停留在 `single-node`，何时可以受控提升到更高 tier。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `federation-productization-profile.md` | federation 产品化主入口 | 需要查看 tier、golden path 与 acceptance checks 时 |
| `ecosystem-productization-profile.md` | ecosystem 边界模型 | 需要先确认 federation 不是 runtime core 时 |
| `ecosystem-rollback-runbook.md` | demotion / rollback 执行 | 需要从高 tier 降级回 `single-node` 时 |
| `ecosystem-governance-readiness.md` | readiness / approval gate | 需要确认 promotion 证据与治理条件时 |

## ✍️ 操作规范

- 本页只定义 federation tier、promotion 与 demotion 语义，不把 federation 写成 runtime core default path。
- tier 定义、proof artifact、acceptance checks 变化时，先更新 truth artifact，再同步本页。
- promotion 叙事必须保持与 rollback runbook 和 governance readiness 一致。

## 🔗 依赖关系

- 上级入口：`README.md`
- 边界模型：`ecosystem-productization-profile.md`
- rollback：`ecosystem-rollback-runbook.md`
- readiness：`ecosystem-governance-readiness.md`
- 机读真值：`../04-releases/_truth/federation-productization-profile.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/federation-productization-profile.md
python3 -m json.tool docs/04-releases/_truth/federation-productization-profile.json
```

## 📚 文档位置

- 运营入口：`docs/03-operations/README.md`
- 边界模型：`docs/03-operations/ecosystem-productization-profile.md`
- rollback：`docs/03-operations/ecosystem-rollback-runbook.md`
- readiness：`docs/03-operations/ecosystem-governance-readiness.md`
- 机读真值：`docs/04-releases/_truth/federation-productization-profile.json`

## 🔄 如何更新本文件

- tier、golden path 或 acceptance checks 变化时同步更新本页与 JSON truth。
- demotion 逻辑或 proof artifact 变化时同步核对 rollback runbook 与 readiness guide。
- 修改后运行本页列出的结构校验与 JSON 校验。

This page defines the canonical federation productization tiers for operations and release governance.

Machine-readable source of truth: `docs/04-releases/_truth/federation-productization-profile.json`.

## Starter Pack at a Glance

| Field | Value |
|---|---|
| **Starter mode** | `directory_sample` |
| **Starter asset** | `demos/examples/ecosystem/federation_single_node/` |
| **Minimal modification points** | target tier selection, proof artifact path, health / SLO command surface, promotion-review owner and approval record |
| **Smoke validation** | `bos health` -> `bos pulse --follow --metrics --slo` -> `kubectl get pods -n sharedbrain` |
| **Rollback ref** | `docs/03-operations/ecosystem-rollback-runbook.md` |
| **Readiness / proof** | `docs/03-operations/ecosystem-governance-readiness.md`, `docs/04-releases/_truth/federation-productization-profile.json`, `docs/03-operations/federation-productization-profile.md` |

The real starter asset lives in `demos/examples/ecosystem/federation_single_node/`; this document remains the canonical operator-facing entrypoint for promotion and demotion policy.

CLI-first chain: `bos federation guide` -> `bos federation doctor`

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
# verify proof artifacts exist:
python3 -m json.tool docs/04-releases/_truth/federation-productization-profile.json
test -f docs/03-operations/federation-productization-profile.md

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
