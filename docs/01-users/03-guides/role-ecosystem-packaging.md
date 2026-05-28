---
Type: LeafNavigator
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L1
Domain: docs/users
Summary: Canonical human-facing guide for role-based capability packaging and plugin/MCP ecosystem rollout cues.
Tags:
  - roles
  - packaging
  - plugin
  - mcp
  - governance
---

# Role and Ecosystem Packaging Guide

This is the canonical human-facing narrative for Wave 3 role and ecosystem packaging.

## 🗺️ 位置与职责

本页位于 `docs/01-users/03-guides/`，负责把 role package、ecosystem growth surface 和统一 onboarding source map 收束到一个用户可读入口。
它回答“该走哪条扩展路径、先看哪个文档、如何验证和回滚”这类第一跳问题，不替代底层 truth artifact。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `role-ecosystem-packaging.md` | 统一入口与选择指南 | 需要在 Plugin / MCP / Federation 之间做路径判断时 |
| `cli-guide.md` | CLI 主入口 | 已确定走 core path 或需要命令面概览时 |
| `../../../demos/examples/ecosystem/README.md` | ecosystem starter landing | 需要先看 plugin/MCP/federation starter 资产索引时 |
| `../../03-operations/ecosystem-productization-profile.md` | 边界模型与最小支持旅程 | 需要看运营/治理语义时 |
| `../../04-releases/_truth/ecosystem-supported-journeys.json` | 机读 source map | 需要 automation / release gate 消费统一路径时 |

## Separation of concerns

- **Human-facing narrative docs** live here in `docs/01-users/03-guides/role-ecosystem-packaging.md`.
- **Machine-readable governance artifacts** live under `docs/04-releases/`, especially:
  - `docs/04-releases/_truth/ecosystem-surface-manifest.json`
  - `docs/04-releases/_truth/role-ecosystem-packaging.json`
  - `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
  - `docs/04-releases/_truth/ecosystem-operator-readiness.json`
  - `docs/04-releases/_maturity/registry.json`

Use this guide to understand packaging decisions. Use the JSON artifacts when CI, release governance, or automation needs enforceable truth. The canonical per-surface source-map now lives in `docs/04-releases/_truth/ecosystem-surface-manifest.json`, while starter-kit and operator-readiness remain specialized views.

## Role-based capability packaging

The packaging model groups command surfaces by the primary human job they support. The goal is navigation clarity, not a hard permission boundary.

| Role package | Primary outcome | Core capabilities | Command surfaces |
|---|---|---|---|
| `operator` | Run, observe, and recover the system | health checks, daemon lifecycle, live observability, operational status | `status`, `health`, `daemon`, `pulse`, `dashboard`, `monitor` |
| `builder` | Compose, extend, and automate workflows | task submission, direct routing, extension handling, local packaging | `task`, `call`, `ext`, `plugin`, `workflow`, `dev` |
| `governance` | Review policy, approvals, and release readiness | approvals, policy review, governance checks, audit-oriented decision flow | `governance`, `approval`, `committee`, `results` |
| `knowledge` | Query, harvest, and reuse system knowledge | fact retrieval, harvest flows, learning loops, knowledge-oriented inspection | `memory`, `knowledge`, `harvest`, `learn`, `results` |

### Notes on command surfaces

- Prefer `pulse` as the primary operator observability surface.
- Keep `monitor` only as a compatibility alias for older operator workflows.
- Treat role packages as onboarding and presentation layers. They do not change the underlying SSOT command contract.

## Core vs growth path boundary

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`  
> This path is the only baseline runtime core route. Plugin, MCP, and federation are growth surfaces with bounded rollout — they are not runtime core.
>
> For default route, readiness, and rollback posture, consult the canonical productization docs:
> - Boundary model: `docs/03-operations/ecosystem-productization-profile.md`
> - Rollback runbook: `docs/03-operations/ecosystem-rollback-runbook.md`
> - Governance readiness: `docs/03-operations/ecosystem-governance-readiness.md`

## CLI-first ecosystem entrypoint

Use the ecosystem CLI router when you want a read-only onboarding pass before opening the starter assets directly:

- `bos ecosystem recommend --use-case local_extension` — ask the CLI which bounded route to choose before reading a starter packet.
- `bos ecosystem recommend --use-case stay_core` — confirm when the workflow should remain on the runtime core path.
- `bos ecosystem list` — discover the available ecosystem growth surfaces without treating them as runtime core.
- `bos ecosystem show plugin` — inspect one surface packet at a time (`plugin`, `mcp`, or `federation`) before choosing a starter.
- `bos ecosystem doctor --surface mcp` — check the manifest-backed onboarding contract for a chosen surface; this is a docs/contract diagnostic, not a runtime smoke path.

`bos ecosystem show <surface>` is the guided next-step view. It answers:

1. **Choose this when** — whether the surface matches the problem you are solving.
2. **Start here** — which entrypoint and starter asset to open first.
3. **Do these next** — the next three actions before you widen rollout or trust.
4. **Smoke path / rollback / trust signals** — which bounded checks and references to use without confusing the surface for runtime core.

Use `bos ecosystem recommend --use-case local_extension` when you want the CLI to decide whether Plugin, MCP, Federation, or the runtime core path is the right first route before you read any starter packet.

## Ecosystem packaging guidance

SharedBrain keeps ecosystem surfaces visible, but maturity-governed.

| Ecosystem surface | Packaging intent | Maturity label | Command surfaces | Rollout policy cue |
|---|---|---|---|---|
| Plugin | Package productized integrations and local add-ons behind explicit manifests and lifecycle commands | `emerging` | `ext`, `plugin` | Start in POC or controlled pilot, keep the core task/daemon/pulse chain as the production fallback, and promote only with evidence-backed docs and tests |
| MCP | Package external tool/server integration behind explicit bridge surfaces instead of treating it as baseline runtime core | `emerging` | `mcp`, `call` | Use for bounded integrations, require owner review and rollback path, and avoid making MCP the only route for a production-critical workflow |

> **Naming note**: The surface historically called "Extension" is the Plugin packaging surface. Machine-readable keys use `plugin`; human-facing narrative may use "Extension" as a compatibility label when describing plugin/extension migration or legacy workflows.

## Ecosystem quickstart source map

Use this table as the single onboarding packet for choosing a surface, finding the first artifact, and validating the bounded path before promotion.

Machine-readable source map: `docs/04-releases/_truth/ecosystem-supported-journeys.json`

Canonical surface manifest: `docs/04-releases/_truth/ecosystem-surface-manifest.json`

Starter-kit baseline contract: `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`

Operator readiness records: `docs/04-releases/_truth/ecosystem-operator-readiness.json`

Human-facing starter landing: `demos/examples/ecosystem/README.md`

| Surface | Choose when | Canonical entrypoint | Starter / first artifact | Smoke validation | Rollback / fallback | Readiness / proof |
|---|---|---|---|---|---|---|
| Plugin | You need a local package-style extension with explicit lifecycle control | `docs/02-developers/04-plugin-dev/plugin-migration.md` | `config/plugins/examples/file_reader/` | `bos ext validate ./my-extension` -> `bos ext install ./my-extension --no-activate` -> `bos ext info my-extension` -> `bos ext activate my-extension` | `docs/03-operations/ecosystem-rollback-runbook.md` -> Plugin rollback path | `docs/03-operations/ecosystem-governance-readiness.md`, `docs/04-releases/_truth/plugin-lifecycle-productization.json` |
| MCP | You need a bounded bridge to an external tool/server without making it the only production path | `docs/02-developers/03-api/66-mcp-resources-and-prompts.md` | `demos/examples/ecosystem/mcp_minimal/` | `curl -s http://localhost:7421/health` -> `resources/list` -> `prompts/get` (`bos_query`) | `docs/03-operations/ecosystem-rollback-runbook.md` -> MCP rollback path, then return to CLI/API/core | `docs/03-operations/ecosystem-governance-readiness.md`, `docs/04-releases/_truth/ecosystem-surface-manifest.json`, `docs/03-operations/ecosystem-productization-profile.md` |
| Federation | You need operator-controlled promotion beyond a single node with explicit governance approval | `docs/03-operations/federation-productization-profile.md` | `demos/examples/ecosystem/federation_single_node/` | `bos health` -> `bos pulse --follow --metrics --slo` -> `kubectl get pods -n sharedbrain` | `docs/03-operations/ecosystem-rollback-runbook.md` -> Federation rollback path, demoting toward `single-node` | `docs/03-operations/ecosystem-governance-readiness.md`, `docs/04-releases/_truth/federation-productization-profile.json`, `docs/03-operations/federation-productization-profile.md` |

### Rollout cues by maturity

| Maturity | Presentation cue | Expected rollout posture |
|---|---|---|
| `core` | default path | safe as the primary documented production route |
| `mature` | production-ready with normal review | acceptable for broad adoption with standard operational checks |
| `usable-but-narrow` | scoped usage | document the boundary and avoid broad promises |
| `emerging` | controlled adoption | limit to POC, pilot, or explicitly reviewed expansions |
| `experimental` | explore only | do not present as a stable production contract |

### Production-readiness policy mapping (Plugin / MCP)

Use `docs/04-releases/_truth/ecosystem-readiness-policy.json` as the enforceable readiness contract.

| Readiness level | Packaging expectation | Compatibility expectation | Rollback / fail-close expectation |
|---|---|---|---|
| `r0-experimental` | Explore only; never package as default production route | No compatibility guarantee | Keep hard fallback to core path; do not route production-critical flows here |
| `r1-pilot` | Controlled packaging for bounded pilots | Best-effort compatibility during pilot window | Rollback path must be pre-declared and tested |
| `r2-production-candidate` | Candidate packaging for broad pre-production usage | Backward-compatible by default, with explicit migration notes when waived | Rollback rehearsal + operational evidence required |
| `r3-production` | Approved packaging for production-critical workflows | Stable compatibility contract | Conditional fail-close policy applies; production-critical routes fail-close on readiness/compatibility/rollback gaps |

## Choosing the right ecosystem path

## First builder win

If you want one explicit builder growth path after the runtime core first-success chain, start with
MCP:

`bos mcp start` -> `bos mcp status` -> `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`

This keeps the first builder win bounded: open the bridge, confirm health, then switch to the
developer-facing MCP API reference instead of widening directly into plugin or federation rollout.

### When should I choose Plugin?

Choose Plugin when the extension should live inside the local package lifecycle, expose explicit install/activate/deactivate control, and remain easy to fail closed back to the core task/call route.

### When should I choose MCP?

Choose MCP when the integration boundary is an external tool/server bridge and the safest path is a bounded request surface with `bos mcp start`, health checks, and a documented CLI/API/core fallback.

### When should I choose Federation?

Choose Federation when the rollout question is topology and trust-domain expansion rather than packaging. Start from `single-node-baseline`, then promote only with approval, health evidence, and a rehearsed demotion path.

### When should I stay on the runtime core path?

Stay on the runtime core path when the workflow does not need ecosystem-specific packaging, external bridge semantics, or multi-tier deployment promotion. The baseline route remains `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`.

## How to use this guide

1. Start with the role package that matches the user job.
2. If the workflow depends on Plugin or MCP, check the maturity label before presenting it as a default route.
3. For production routing, check readiness level (`r0`..`r3`) and fail-close posture from the readiness policy artifact.
4. For automation, read the matching machine-readable governance artifacts instead of parsing this guide.

## Role package mapping to federation + plugin productization

Use this table when selecting the initial productization path for each role package.

| Role package | Federation path mapping | Plugin productization mapping |
|---|---|---|
| `operator` | Primary tiers: `single-node` -> `trusted-cluster`; `wan-federation` only as a conditional tier with staged rollout/fallback contracts | Operational ownership path: `verify` -> `activate` -> `rollback`; treat as eligible up to `critical` risk only with strict scorecard + runtime alerting + incident-trace rollback evidence |
| `builder` | Build/test path starts at `single-node`, then `trusted-cluster`; use `wan-federation` only when integration constraints require it | Packaging path: `discover` -> `install` -> `verify`; cap at `high` risk for role-default workflows and require inventory + integrity + strict scorecard evidence |
| `governance` | Applies across all tiers (`single-node`, `trusted-cluster`, `wan-federation`) to approve promotion on the canonical federation path | Full lifecycle authority: `discover` -> `install` -> `verify` -> `activate` -> `rollback`; supports `critical` risk decisions with explicit risk declaration and change approval records |
| `knowledge` | Evidence and learning flows span all tiers to keep promotion/rollback knowledge consistent across domains | Evidence path: `discover` -> `verify` -> `rollback`; cap at `high` risk by default and require inventory, smoke/health verification, and post-rollback evidence |

Machine-readable source: `docs/04-releases/_truth/role-federation-plugin-mapping.json`

## Machine-readable counterparts

- Truth artifact: `docs/04-releases/_truth/role-ecosystem-packaging.json`
- Canonical surface manifest: `docs/04-releases/_truth/ecosystem-surface-manifest.json`
- Starter-kit baseline: `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- Operator readiness records: `docs/04-releases/_truth/ecosystem-operator-readiness.json`
- Role/federation/plugin mapping: `docs/04-releases/_truth/role-federation-plugin-mapping.json`
- Ecosystem readiness policy: `docs/04-releases/_truth/ecosystem-readiness-policy.json`
- Governance registry: `docs/04-releases/_maturity/registry.json`
- CLI command contract baseline: `docs/04-releases/_truth/cli-capability-baseline.json`

The guide is intentionally narrative. The JSON artifacts remain the enforceable source for automation and release governance checks.

## ✍️ 操作规范

- 本页提供人类可读的统一入口，不把 growth surface 写成 runtime core。
- 更新 quickstart source map 时，先核对 `ecosystem-supported-journeys.json`、rollback runbook 和 readiness guide 是否一致。
- 若路径选择规则变化，优先更新本页 FAQ 与 source map，再同步更底层 truth。

## 🔗 依赖关系

- 上级入口：`docs/01-users/README.md`
- 运营边界：`docs/03-operations/ecosystem-productization-profile.md`
- starter landing：`demos/examples/ecosystem/README.md`
- 回滚与放行：`docs/03-operations/ecosystem-rollback-runbook.md`、`docs/03-operations/ecosystem-governance-readiness.md`
- 机读真值：`docs/04-releases/_truth/ecosystem-supported-journeys.json`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/01-users/03-guides/role-ecosystem-packaging.md
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no -k "role_ecosystem_packaging or ecosystem_entry_unification"
```

## 📚 文档位置

- 用户入口：`docs/01-users/README.md`
- CLI guide：`docs/01-users/03-guides/cli-guide.md`
- starter landing：`demos/examples/ecosystem/README.md`
- 运营边界：`docs/03-operations/ecosystem-productization-profile.md`
- 机读 source map：`docs/04-releases/_truth/ecosystem-supported-journeys.json`

## 🔄 如何更新本文件

- 新增或下线 ecosystem surface 时同步更新 quickstart source map 与 FAQ。
- starter/sample、smoke、rollback、proof 任何一项变化时，同步核对表格和机读 truth。
- 修改后运行本页列出的结构校验与公共文档测试。
