---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs/operations
Summary: Canonical human-facing summary of the shared ecosystem productization boundary model, minimum journeys, rollback posture, and readiness vocabulary.
Tags:
  - ecosystem
  - productization
  - plugin
  - mcp
  - federation
  - rollback
  - governance
---

# Ecosystem Productization Profile

This is the canonical landing page for SharedBrain ecosystem productization. It defines the boundary between the runtime core default path and the three governed ecosystem growth surfaces (plugin, MCP, federation).

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责定义 runtime core default path 与 plugin / MCP / federation 三条增长面的边界模型。
它面向 builder、operator 和 governance 解释最小支持旅程、fail-close posture 与 readiness vocabulary，是生态产品化的运营侧总览页。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `ecosystem-productization-profile.md` | 边界模型总览 | 需要先判断 surface 是否属于增长面时 |
| `ecosystem-rollback-runbook.md` | 回滚与 fail-close 执行 | 需要执行 stop / rollback / demotion 时 |
| `ecosystem-governance-readiness.md` | 升级放行与证据门 | 需要做 readiness / approval 决策时 |
| `../01-users/03-guides/role-ecosystem-packaging.md` | 统一 onboarding packet | 需要 builder-facing quickstart source map 时 |

## Runtime core default path

- CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers
- This path remains the only baseline runtime core route.
- All ecosystem surfaces must declare their fallback to this core path or to a lower-risk ecosystem tier.

## Ecosystem growth surfaces

| Surface | Maturity | Default route | Core fallback | Human owner |
|---|---|---|---|---|
| Plugin | emerging | opt-in package lifecycle | disable plugin and return to core task/call route | builder + governance |
| MCP | emerging | bounded bridge via `bos mcp` / MCP server | route through CLI/API/core call path | builder + gateway owner |
| Federation | usable-but-narrow to emerging, tiered by deployment | `single-node` default, tier promotion only by approval | demote to lower tier, ending at `single-node` | operator + governance |

## Productization rules

1. Ecosystem surfaces are growth paths, never baseline runtime core.
2. Production-critical ecosystem routes require explicit readiness + rollback evidence.
3. Missing readiness, compatibility, or rollback evidence causes fail-close for production-critical use.

## Minimum supported journeys

Each surface has exactly one labeled minimum supported journey. See the machine-readable artifact for the full SSOT.

### Minimum supported journey — Plugin

`discover -> install -> verify -> activate`

Fallback: disable plugin, restore known-good version, return to core task/call route

Reference journey ID: `plugin-min-supported-journey`  
Primary actor: builder  
Entrypoint: `docs/02-developers/04-plugin-dev/plugin-migration.md`  
Proof artifact: `docs/04-releases/_truth/plugin-lifecycle-productization.json`

### Minimum supported journey — MCP

`start -> health-check -> list-resources -> invoke-bounded-request`

Fallback: stop MCP-dependent route and use CLI/API/core call path

Reference journey ID: `mcp-min-supported-journey`  
Primary actor: builder  
Entrypoint: `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`  
Proof artifacts: `docs/04-releases/_truth/ecosystem-surface-manifest.json`, `docs/03-operations/ecosystem-productization-profile.md`

### Minimum supported journey — Federation

`single-node-baseline -> promotion-review -> trusted-cluster-rollout -> tier-health-check`

Fallback: demote from current tier to a lower-risk tier, ending at single-node

Reference journey ID: `federation-min-supported-journey`  
Primary actor: operator  
Entrypoint: `docs/03-operations/federation-productization-profile.md`  
Proof artifacts: `docs/04-releases/_truth/federation-productization-profile.json`, `docs/03-operations/federation-productization-profile.md`

## Fail-close posture summary

| Surface | Production-critical policy | Rollback target |
|---|---|---|
| Plugin | fail-close | disable plugin / restore known-good / core task-call route |
| MCP | fail-close when readiness/schema/approval missing | disable MCP route / use CLI-API-core path |
| Federation | fail-close to lower tier on partition-risk breach or evidence gap | demote tier toward single-node |

Full contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`

## Operator and governance readiness

Before promoting any ecosystem route to production-critical, the following fields are required:

- surface, journey_id, readiness_level (must be `r3-production` or explicitly approved equivalent)
- owner, on_call
- default_path, fallback_path, fail_close_mode
- proof_artifacts
- rollback_rehearsed (must be true)
- operator_runbook, governance_approval_record

Runbook: `docs/03-operations/ecosystem-rollback-runbook.md`  
Governance checklist: `docs/03-operations/ecosystem-governance-readiness.md`  
Machine-readable SSOT: `docs/04-releases/_truth/ecosystem-operator-readiness.json`

## Operator Acceptance View

Use this table to confirm that each surface is proof-complete before a production-critical promotion. Each row is one acceptance check; all must pass.

Machine-readable proof bundle: `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`

| Surface | Success evidence | Fail-close evidence | Rollback evidence | Gate |
|---|---|---|---|---|
| **plugin** | `plugin-lifecycle-productization.json` present; smoke commands (`bos ext validate / install / info / activate`) documented | `ecosystem-fail-close-contract.json` lists 4 triggers; rollback target is core task/call route | `ecosystem-rollback-runbook.md` §Plugin rollback path; `bos ext deactivate` + `bos pulse` verification | All three checks must pass before r3 promotion |
| **mcp** | `ecosystem-surface-manifest.json` + `ecosystem-productization-profile.md` present; health + resources/list + prompts/get smoke commands documented | `ecosystem-fail-close-contract.json` lists 4 triggers; `never_sole_production_critical_policy` stated | `ecosystem-rollback-runbook.md` §MCP rollback path; `bos mcp stop` + health endpoint verification | All three checks must pass; MCP must never be sole production-critical route |
| **federation** | `federation-productization-profile.json` + `federation-productization-profile.md` present; `bos health` + `bos pulse --follow --metrics --slo` + kubectl smoke commands documented | `ecosystem-fail-close-contract.json` lists 4 triggers; rollback target is single-node demotion | `ecosystem-rollback-runbook.md` §Federation rollback path; `bos pulse --follow --metrics --slo` + `bos health` verification | All three checks must pass; tier promotion requires governance approval |

**Runtime core default path (unchanged):** `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`

For full machine-readable details see `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`.

## Canonical artifact map

| Concern | Human-facing doc | Machine-readable truth |
|---|---|---|
| Onboarding quickstart | `docs/01-users/03-guides/role-ecosystem-packaging.md` | `docs/04-releases/_truth/ecosystem-supported-journeys.json` |
| Boundary model | `docs/03-operations/ecosystem-productization-profile.md` | `docs/04-releases/_truth/ecosystem-supported-journeys.json` |
| Rollback + fail-close | `docs/03-operations/ecosystem-rollback-runbook.md` | `docs/04-releases/_truth/ecosystem-fail-close-contract.json` |
| Readiness + approval | `docs/03-operations/ecosystem-governance-readiness.md` | `docs/04-releases/_truth/ecosystem-operator-readiness.json` |
| Scenario proof bundle | `docs/03-operations/ecosystem-productization-profile.md` | `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json` |
| Adoption gate | `docs/03-operations/ecosystem-governance-readiness.md` | `docs/04-releases/_truth/ecosystem-adoption-gate.json` |
| Plugin lifecycle | `docs/02-developers/04-plugin-dev/plugin-migration.md` | `docs/04-releases/_truth/plugin-lifecycle-productization.json` |
| Federation tiers | `docs/03-operations/federation-productization-profile.md` | `docs/04-releases/_truth/federation-productization-profile.json` |

## Source-map cross-reference

| Source | Route |
|---|---|
| Ecosystem readiness policy | `docs/04-releases/_truth/ecosystem-readiness-policy.json` |
| Role/federation/plugin mapping | `docs/04-releases/_truth/role-federation-plugin-mapping.json` |
| Role ecosystem packaging guide | `docs/01-users/03-guides/role-ecosystem-packaging.md` |
| Operations runbook | `docs/03-operations/runbook.md` |
| Ops governance workflow | `docs/03-operations/ops-governance-workflow.md` |

## ✍️ 操作规范

- 本页只定义边界、最小支持旅程和术语，不承载 surface-specific 执行细节。
- 所有 onboarding 或 FAQ 层叙事应回指本页，但不能覆盖机读 truth 的字段。
- surface contract 变化时，先更新 truth artifact，再同步本页和 user-facing guide。

## 🔗 依赖关系

- 上级入口：`docs/03-operations/README.md`
- 用户 quickstart：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- 机读真值：`docs/04-releases/_truth/ecosystem-supported-journeys.json`
- 回滚与放行：`docs/03-operations/ecosystem-rollback-runbook.md`、`docs/03-operations/ecosystem-governance-readiness.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/ecosystem-productization-profile.md
python3 -m json.tool docs/04-releases/_truth/ecosystem-supported-journeys.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-fail-close-contract.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-operator-readiness.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json
python3 -m pytest tests/unit/test_ecosystem_scenario_proof_bundle.py -q
```

## 📚 文档位置

- 运营总览：`docs/03-operations/ecosystem-productization-profile.md`
- 用户 quickstart：`docs/01-users/03-guides/role-ecosystem-packaging.md`
- rollback：`docs/03-operations/ecosystem-rollback-runbook.md`
- readiness：`docs/03-operations/ecosystem-governance-readiness.md`

## 🔄 如何更新本文件

- 新增/移除 ecosystem surface 时同步更新 growth surfaces、minimum supported journeys 和 artifact map。
- source-map 或 onboarding 路径变化时同步更新对 `role-ecosystem-packaging.md` 的引用。
- 修改后运行本页列出的结构校验和 JSON 校验。

## Validation

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/ecosystem-productization-profile.md
python3 -m json.tool docs/04-releases/_truth/ecosystem-supported-journeys.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-fail-close-contract.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-operator-readiness.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json
python3 -m pytest tests/unit/test_ecosystem_scenario_proof_bundle.py -q
```
