---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L2
Domain: docs/operations
Summary: Governance and operator readiness checklist for ecosystem surface promotion, production-critical approval, and evidence gates.
Tags:
  - ecosystem
  - governance
  - readiness
  - promotion
  - plugin
  - mcp
  - federation
---

# Ecosystem Governance Readiness

This is the canonical governance and operator readiness checklist for the three ecosystem growth surfaces: plugin, MCP, and federation.

**Runtime core default path (never changes):**  
`CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`

Machine-readable SSOT: `docs/04-releases/_truth/ecosystem-operator-readiness.json`  
Canonical surface manifest: `docs/04-releases/_truth/ecosystem-surface-manifest.json`  
Adoption gate: `docs/04-releases/_truth/ecosystem-adoption-gate.json`  
Rollback runbook: `docs/03-operations/ecosystem-rollback-runbook.md`  
Boundary model: `docs/03-operations/ecosystem-productization-profile.md`  
Scenario proof bundle: `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`

---

## 🗺️ 位置与职责

本页位于 `docs/03-operations/`，负责把生态扩展的 readiness gate、promotion criteria、evidence requirements 与 adoption class 解释成一个可执行的治理入口。
它服务于 operator 与 governance owner，帮助他们判断某条 growth surface 是否可以继续推广，以及缺失的证据与回滚条件是什么。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `ecosystem-governance-readiness.md` | 人类可读放行指南 | 需要人工审批、复核 promotion criteria 或确认 rollout class 时 |
| `docs/04-releases/_truth/ecosystem-operator-readiness.json` | readiness 字段契约 + 当前 per-surface records | 需要 CI / automation 读取 gate 字段，或查看 plugin/MCP/federation 当前 readiness record 时 |
| `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json` | proof source-map | 需要核对 success / fail-close / rollback 证据时 |
| `docs/04-releases/_truth/ecosystem-adoption-gate.json` | adoption gate SSOT | 需要决定 `recommended-default-trial` / `limited-trial` / `experimental-only` 时 |

## Release gate questions

Before approving any ecosystem route for a higher readiness level or production-critical use, the approver must explicitly answer all of the following:

- Is this still a growth path and not the runtime core default?
- What is the minimum supported journey ID?
- What is the fallback to the runtime core path or lower-risk tier?
- What evidence proves compatibility, health, and rollback readiness?
- Who owns production decisions and who is on call?

---

## Readiness level definitions

| Level | Label | Packaging intent | Fail-close posture |
|---|---|---|---|
| `r0-experimental` | Explore only | Never package as default production route | Hard fallback to core path required; never route production-critical flows here |
| `r1-pilot` | Controlled pilot | Bounded pilots only | Rollback path must be pre-declared and tested |
| `r2-production-candidate` | Pre-production candidate | Broad pre-production usage | Rollback rehearsal + operational evidence required |
| `r3-production` | Production-approved | Approved for production-critical workflows | Conditional fail-close; production-critical routes fail-close on any readiness/compatibility/rollback gap |

## Promotion rules

- r0/r1 never become the only production-critical route
- r2 requires compatibility evidence and rollback rehearsal
- r3 requires operator runbook, approval record, and continuous checks

## Adoption gate and promotion criteria

Use `docs/04-releases/_truth/ecosystem-adoption-gate.json` as the machine-readable SSOT for rollout class and promotion criteria.

| Surface | Rollout class | What it means now | Promotion criteria |
|---|---|---|---|
| Plugin | `recommended-default-trial` | Default first ecosystem try for builders, while still remaining a growth surface with explicit core fallback | starter/sample path works, smoke commands pass, rollback to core is rehearsed, lifecycle truth and scenario proof bundle are current |
| MCP | `limited-trial` | Bounded bridge only; do not broaden until operator/governance discipline stays stable | `bos mcp start` + smoke validation succeed, CLI/API/core fallback remains active, approval handling is explicit, never-sole-production-critical policy stays enforced |
| Federation | `experimental-only` | Higher-tier rollout remains under explicit operator/governance sponsorship; do not recommend as a default ecosystem try | single-node remains the only baseline default, trusted-cluster rehearsal exists, demotion path is ready, federation truth and proof bundle remain aligned |

Promotion criteria must always include:

1. current proof bundle reference
2. explicit rollout class
3. rehearsed fallback / rollback path or a blocked decision
4. unchanged runtime core default path

---

## Required readiness fields (all surfaces)

Each ecosystem route seeking production-critical approval must supply:

| Field | Requirement |
|---|---|
| `surface` | plugin, mcp, or federation |
| `journey_id` | Must reference a journey from `ecosystem-supported-journeys.json` |
| `readiness_level` | `r3-production` or explicitly approved equivalent |
| `owner` | Named individual or team |
| `on_call` | Named on-call contact |
| `default_path` | Exact default route for this surface |
| `fallback_path` | Exact fallback to runtime core or lower tier |
| `fail_close_mode` | explicit fail-close or bounded degrade with risk label |
| `proof_artifacts` | References to evidence logs, truth artifacts, or test records |
| `rollback_rehearsed` | `true` — must be confirmed before r3 approval |
| `operator_runbook` | Link to `docs/03-operations/ecosystem-rollback-runbook.md` or surface-specific equivalent |
| `governance_approval_record` | Link to approval ticket, issue, or record |

---

## Current per-surface readiness records

The current machine-readable readiness records live in `docs/04-releases/_truth/ecosystem-operator-readiness.json` under:

- `surfaces.plugin`
- `surfaces.mcp`
- `surfaces.federation`

Treat those records as the current operator/governance snapshot for owner, on-call, default path, fallback path, proof artifacts, rollback rehearsal, and approval state. Update the JSON first when a surface changes state, then sync this page if the narrative guidance also changes.

---

## Per-surface checklist

### Plugin

- [ ] Journey ID `plugin-min-supported-journey` is documented and referenced
- [ ] Plugin has a named owner and on-call contact
- [ ] Scorecard passed (integrity, compatibility, policy)
- [ ] Rollback rehearsal completed: deactivate + restore known-good + core path verification
- [ ] Error budget monitoring is active
- [ ] Production-critical risk declaration is present if risk level is `critical`
- [ ] Approval record created in governance system

Entrypoint: `docs/02-developers/04-plugin-dev/plugin-migration.md`  
Proof artifact: `docs/04-releases/_truth/plugin-lifecycle-productization.json`  
Current record: `docs/04-releases/_truth/ecosystem-operator-readiness.json` -> `surfaces.plugin`

### MCP

- [ ] Journey ID `mcp-min-supported-journey` is documented and referenced
- [ ] MCP bridge has a named owner and on-call contact
- [ ] Health check passes (`/health` endpoint returns `{"status": "ok"}`)
- [ ] Schema/compatibility verified against current runtime
- [ ] MCP is not the sole production-critical route (CLI/API/core fallback must exist)
- [ ] Rollback rehearsal completed: stop bridge + confirm core path handles traffic
- [ ] High-risk requests have explicit approval before enabling
- [ ] Approval record created in governance system

Entrypoint: `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`  
Proof artifacts: `docs/04-releases/_truth/ecosystem-surface-manifest.json`, `docs/03-operations/ecosystem-productization-profile.md`  
Current record: `docs/04-releases/_truth/ecosystem-operator-readiness.json` -> `surfaces.mcp`

### Federation

- [ ] Journey ID `federation-min-supported-journey` is documented and referenced
- [ ] Current tier is named (`single-node`, `trusted-cluster`, or `wan-federation`)
- [ ] Operator owns the tier with named on-call contact
- [ ] Tier promotion approved by governance before rollout
- [ ] Rollback rehearsal completed: demote to lower tier + confirm SLO recovery
- [ ] Partition health monitoring is active
- [ ] Cross-domain trust contracts are documented and current
- [ ] Approval record created in governance system

Entrypoint: `docs/03-operations/federation-productization-profile.md`  
Proof artifacts: `docs/04-releases/_truth/federation-productization-profile.json`, `docs/03-operations/federation-productization-profile.md`  
Current record: `docs/04-releases/_truth/ecosystem-operator-readiness.json` -> `surfaces.federation`

---

## Governance approval decision template

When creating an approval record, the approver must explicitly state:

```text
Surface: [plugin | mcp | federation]
Journey ID: [journey ID from ecosystem-supported-journeys.json]
Readiness level approved: [r0 | r1 | r2 | r3 | explicitly-approved-equivalent]
Default path: [exact default route]
Fallback path: [exact fallback to runtime core or lower tier]
Fail-close posture: [fail-close | bounded degrade with risk label]
Rollback rehearsal complete: [true | false — must be true for r3]
Proof artifacts attached: [list]
Owner: [named individual or team]
On-call: [named on-call contact]
Decision: [APPROVED | REJECTED | CONDITIONAL]
Conditions (if conditional): [list]
```

---

## Required artifacts for promotion review

Each promotion decision must reference all five ecosystem SSOT artifacts:

- `docs/04-releases/_truth/ecosystem-supported-journeys.json`
- `docs/04-releases/_truth/ecosystem-fail-close-contract.json`
- `docs/04-releases/_truth/ecosystem-operator-readiness.json`
- `docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`
- `docs/04-releases/_truth/ecosystem-adoption-gate.json`

---

## ✍️ 操作规范

- 本页负责治理判断与 rollout class 解释，不复制 rollback runbook 的执行细节。
- adoption gate 的 class 或 promotion criteria 变化时，先更新 `ecosystem-adoption-gate.json`，再同步本页。
- 所有 promotion 决策都必须回指机读 truth，而不是只停留在 narrative 文档。

## 🔗 依赖关系

- 上级入口：`docs/03-operations/README.md`
- 边界模型：`docs/03-operations/ecosystem-productization-profile.md`
- rollback 执行：`docs/03-operations/ecosystem-rollback-runbook.md`
- 机读真值：`docs/04-releases/_truth/ecosystem-operator-readiness.json`、`docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`、`docs/04-releases/_truth/ecosystem-adoption-gate.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/03-operations/ecosystem-governance-readiness.md
python3 -m json.tool docs/04-releases/_truth/ecosystem-operator-readiness.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json
python3 -m json.tool docs/04-releases/_truth/ecosystem-adoption-gate.json
rg -n "runtime core default|growth path|fallback path|rollback rehearsal" \
  docs/03-operations/ecosystem-governance-readiness.md \
  docs/03-operations/ops-governance-workflow.md \
  docs/01-users/03-guides/role-ecosystem-packaging.md
python3 -m pytest tests/unit/test_ecosystem_scenario_proof_bundle.py tests/unit/test_ecosystem_adoption_gate.py -q
```

## 📚 文档位置

- readiness gate：`docs/03-operations/ecosystem-governance-readiness.md`
- proof bundle：`docs/04-releases/_truth/ecosystem-scenario-proof-bundle.json`
- adoption gate：`docs/04-releases/_truth/ecosystem-adoption-gate.json`
- readiness fields：`docs/04-releases/_truth/ecosystem-operator-readiness.json`

## 🔄 如何更新本文件

- rollout class 或 promotion criteria 变化时，先更新 adoption gate truth，再更新本页。
- required artifacts、owner/on-call 字段或 approval 模板变化时，同步更新本页相应段落。
- 修改后运行本页列出的结构校验与 JSON / pytest 校验。
