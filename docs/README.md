---
Type: DomainNavigator
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Layer: L0
Domain: docs
Updated: 2026-05-16
Authority: docs/AGENTS.md
---
# SharedBrain Documentation Hub

This is the canonical human-facing documentation entrypoint for the repository.

## 🗺️ 位置与职责

本页是 SharedBrain 面向人的总路由页，负责把不同角色导向当前有效的产品、架构、运维和治理入口。

## Choose your path

SharedBrain is the family host for the default research/result-home journey.  
Use `QUICKSTART.md` for the first meaningful task, then continue through the user and operations routes without leaving the runtime-home/result-home story.

| Role | Canonical path | Evidence |
|---|---|---|
| New user | [快速开始（规范入口）](../QUICKSTART.md) -> [01-users/README.md](01-users/README.md) | `analysis/wave5_evidence/S01_cli_init.log` |
| Developer | [02-developers/README.md](02-developers/README.md) -> [20-architecture/README.md](20-architecture/README.md) | `analysis/wave5_evidence/S03_bos_uri_cross_domain.log` |
| Operator | [03-operations/README.md](03-operations/README.md) -> [runbook.md](03-operations/runbook.md) | `analysis/wave5_evidence/S16_governance_observability_bridge.log` |
| Governance owner | [04-releases/README.md](04-releases/README.md) -> `_truth/` artifacts | `analysis/wave5_evidence/S04_governance_flow.log`, `analysis/wave5_evidence/S18_e2e_fullchain.log` |

## Canonical Source Map

| Topic | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | [01-users/README.md](01-users/README.md) | [QUICKSTART.md](../QUICKSTART.md) | `docs/99-internal/`, `docs/archive/` |
| Architecture | [20-architecture/README.md](20-architecture/README.md) | [ARCHITECTURE.md](../ARCHITECTURE.md) | `docs/99-internal/`, `docs/archive/` |
| Operations | [03-operations/README.md](03-operations/README.md) | [03-operations/runbook.md](03-operations/runbook.md) | `docs/40-operations/`, `docs/archive/` |
| FAQ | [01-users/04-faq/faq.md](01-users/04-faq/faq.md) | [01-users/README.md](01-users/README.md) | `docs/beta/`, `docs/archive/` |
| Governance / truth | [04-releases/README.md](04-releases/README.md) | `docs/04-releases/_truth/` | `docs/25-implementation/`, `docs/99-internal/` |

## Human docs vs machine docs

| Audience | Canonical entrypoint | Purpose |
|---|---|---|
| Humans (users/developers/operators) | `docs/README.md` (this file) | Product usage, architecture understanding, operations, release notes |
| Machines (agents/automation) | `AGENTS.md` (repo root), `docs/AGENTS.md` | Routing, governance, layer constraints, safe execution boundaries |

## Result docs vs process docs

| Class | Primary directories | Usage rule |
|---|---|---|
| **Result docs** (stable, external-facing or accepted outcomes) | `00-overview/`, `01-users/`, `02-developers/`, `03-operations/`, `04-releases/`, `20-architecture/`, `90-internal/` | Use as default reference in user/dev/operator communication |
| **Process docs** (working state, plans, drafts, in-flight records) | `25-implementation/`, `99-internal/`, `plans/`, `reports/`, `research/` | Use for ongoing execution context; may change frequently; not SSOT unless promoted |
| **Historical docs** | `archive/`, `beta/` | Traceability only; keep as non-canonical compatibility/history by default |

Class choice is based on lifecycle state (active/process/archive), not audience.

Historical convergence + canonical-route de-dup policy: [90-internal/governance/docs-historical-convergence-rules.md](90-internal/governance/docs-historical-convergence-rules.md)

## Boundary labels

- **Truth / Canonical**: current-use route for readers and operators.
- **Process / In Flight**: planning, implementation, and draft context; useful, but not SSOT.
- **History / Compatibility**: traceability and old entrypoints only; do not treat as parallel truth.

## Scenario proof status

| Role | Canonical route | Evidence | Proof status |
|---|---|---|---|
| New user | `QUICKSTART.md` -> `docs/01-users/README.md` | `analysis/wave5_evidence/S01_cli_init.log` | `available` |
| Developer | `docs/02-developers/README.md` -> `docs/20-architecture/README.md` | `analysis/wave5_evidence/S03_bos_uri_cross_domain.log` | `available` |
| Operator | `docs/03-operations/README.md` -> `docs/03-operations/runbook.md` | `analysis/wave5_evidence/S16_governance_observability_bridge.log` | `available` |
| Governance owner | `docs/04-releases/README.md` -> `docs/04-releases/_truth/` | `analysis/wave5_evidence/S04_governance_flow.log`, `analysis/wave5_evidence/S18_e2e_fullchain.log` | `available` |

## SSOT map

| Topic | SSOT |
|---|---|
| Onboarding flow | `QUICKSTART.md` |
| Architecture constraints | `ARCHITECTURE.md` + `docs/20-architecture/` |
| Technical debt status | `docs/25-implementation/milestones/tech-debt-tracker.md` |
| Agent routing/governance | `AGENTS.md` + `docs/AGENTS.md` |
| Release history | `CHANGELOG.md` + `docs/04-releases/changelog.md` |

Current family product path: SharedBrain-hosted research/result-home journey with result-home continuation.

## 📁 路由表

| Route | Audience | Purpose |
|---|---|---|
| [01-users/README.md](01-users/README.md) | New user / product reader | Product entry, onboarding, FAQ |
| [02-developers/README.md](02-developers/README.md) | Developer | Architecture, API, extension surfaces |
| [03-operations/README.md](03-operations/README.md) | Operator / SRE | Runbook, monitoring, troubleshooting |
| [04-releases/README.md](04-releases/README.md) | Governance owner | Truth artifacts, maturity, release governance |
| [20-architecture/README.md](20-architecture/README.md) | Architect / builder | Canonical architecture packet |
| [50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md](50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md) | Decision-maker / broad reader | High-density synthesis and routing surface |

## Directory index (human-facing)

- Users: [01-users/README.md](01-users/README.md)
  - Comprehensive docs: [02-core-concepts/comprehensive-product-solution.md](01-users/02-core-concepts/comprehensive-product-solution.md), [03-guides/comprehensive-user-guide.md](01-users/03-guides/comprehensive-user-guide.md)
  - Product routing docs: [Product Capability Map](01-users/02-core-concepts/product-capability-map.md), [User Journeys and Stories](01-users/03-tutorials/user-journeys-and-stories.md)
- Developers: [02-developers/README.md](02-developers/README.md)
- Operations: [03-operations/README.md](03-operations/README.md), [tenant + economy runbook](03-operations/tenant-economy-package.md)
- Releases: [04-releases/README.md](04-releases/README.md)
- Reference whitepapers: [SharedBrain B-OS 综合白皮书](50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md)
- Agent usage (for maintainers): [05-agents/README.md](05-agents/README.md)
- Architecture: [20-architecture/README.md](20-architecture/README.md)
- Compatibility user-guide path: [30-user-guides/README.md](30-user-guides/README.md)

## ✍️ 操作规范

- 本页只做导航，不承载实现级命令细节。
- 每个主题只保留一个 canonical active route。
- process / history 只做标注和引流，不复制命令链。
- 入口页改动后，同步检查角色路由和 source map 一致性。

## 🔗 依赖关系

- 机器侧规则：`AGENTS.md`、`docs/AGENTS.md`
- 历史收敛规则：`90-internal/governance/docs-historical-convergence-rules.md`
- 主题入口：`01-users/`、`02-developers/`、`03-operations/`、`04-releases/`、`20-architecture/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/README.md
python3 -m pytest tests/unit/test_product_docs_navigation.py tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- 用户入口：`docs/01-users/README.md`
- 开发者入口：`docs/02-developers/README.md`
- 运维入口：`docs/03-operations/README.md`
- 治理入口：`docs/04-releases/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 综合白皮书：`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`

## Documentation quality baseline

- Use relative links (no machine-local absolute paths).
- Mark process/history docs clearly to avoid SSOT ambiguity.
- Keep frontmatter and navigation metadata consistent with `docs/AGENTS.md`.

## 🔄 如何更新本文件

- 当角色入口或 canonical route 变化时更新本页。
- 新增主题入口前先确定唯一 canonical route。
- 修改后运行结构校验与 role-entry 聚焦测试。
