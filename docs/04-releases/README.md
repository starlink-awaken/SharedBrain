---
Type: DomainNavigator
Status: ACTIVE
Layer: L1
Domain: docs/releases
Updated: 2026-05-16
Authority: docs/AGENTS.md
---
# 🚀 发布与路线图

版本发布信息、变更日志和产品路线图。

---

## 🗺️ 位置与职责

本页是 SharedBrain 的治理与发布入口，负责把治理负责人和自动化流程路由到 release truth、成熟度注册表与路线图说明。

## Route class

- **Truth / Canonical**: this page and `_truth/` artifacts are the active governance-owner route.
- **Process / In Flight**: `docs/25-implementation/`, `docs/99-internal/`, roadmap drafts.
- **History / Compatibility**: `docs/archive/`, superseded release notes kept for traceability.

## Canonical Source Map

| Topic | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | [../01-users/README.md](../01-users/README.md) | [../01-users/03-guides/role-ecosystem-packaging.md](../01-users/03-guides/role-ecosystem-packaging.md) | `docs/99-internal/`, `docs/archive/` |
| Architecture | [../20-architecture/README.md](../20-architecture/README.md) | [../../ARCHITECTURE.md](../../ARCHITECTURE.md) | `docs/archive/`, `docs/99-internal/` |
| Operations | [../03-operations/README.md](../03-operations/README.md) | [../03-operations/runbook.md](../03-operations/runbook.md) | `docs/40-operations/` |
| FAQ | [../01-users/04-faq/faq.md](../01-users/04-faq/faq.md) | [../01-users/README.md](../01-users/README.md) | `docs/beta/`, `docs/archive/` |
| Governance / truth | this page + [_truth/](./_truth/) | [_maturity/README.md](_maturity/README.md) | `docs/25-implementation/`, `docs/99-internal/` |

## Role entry

- **Governance owner**: this page -> [_truth/](./_truth/) -> [_maturity/README.md](_maturity/README.md)  
  Evidence: `analysis/wave5_evidence/S04_governance_flow.log`, `analysis/wave5_evidence/S18_e2e_fullchain.log`
  Proof status: available
- **Operator**: [../03-operations/README.md](../03-operations/README.md) -> [../03-operations/runbook.md](../03-operations/runbook.md)  
  Evidence: `analysis/wave5_evidence/S16_governance_observability_bridge.log`
  Proof status: available

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| [changelog.md](changelog.md) | 版本变更记录 | 需要看发布历史 |
| [roadmap.md](roadmap.md) | 总路线图 | 需要看中长期方向 |
| [_truth/](./_truth/) | 机器可读治理真值 | 需要核对放行约束 |
| [_maturity/README.md](_maturity/README.md) | 成熟度注册表 | 需要看 surface readiness |
| [_fragments/README.md](_fragments/README.md) | 发布说明片段 | 需要拼装 release notes 时 |

## 📚 文档导航

### 📋 变更日志
版本变更记录：

| 文档 | 描述 |
|------|------|
| [变更日志](changelog.md) | 完整版本历史 |

### 🎯 版本说明
特定版本详情：

| 版本 | 文档 | 发布时间 |
|------|------|---------|
| v8.0.0-OMEGA | [v8.0.0 说明](v8.0.0.md) | 2026-04 (planned) |

### 🗺️ 路线图
产品发展规划：

| 文档 | 描述 | 时间范围 |
|------|------|---------|
| [路线图](roadmap.md) | 整体规划 | 2026 |
| [Phase 5+ 规划](roadmap-phase5.md) | Phase 5 及后续 | 长期 |

### 🤖 机读真值工件（governance）
用于 CI/PR 自动校验的人机一致性工件：

| 工件 | 描述 |
|------|------|
| [_truth/cli-capability-baseline.json](_truth/cli-capability-baseline.json) | CLI 顶层命令契约基线（与 runtime parser 对齐） |
| [_truth/growth-consistency-baseline.json](_truth/growth-consistency-baseline.json) | 增长治理冻结基线（owner / KPI / DoD / proof artifact + 产品化收敛真值） |
| [_truth/change-slice-baseline.json](_truth/change-slice-baseline.json) | 发布切片预算基线（变更面大小与 runtime 影响面预算） |
| [_truth/role-ecosystem-packaging.json](_truth/role-ecosystem-packaging.json) | 角色/生态包装真值工件（供 CI 与发布治理读取） |
| [_truth/continuity-observability-contract.json](_truth/continuity-observability-contract.json) | 连续性与可观测性契约真值（store/sync/restore/recover 与 CLI 证据字段） |
| [_truth/ecosystem-readiness-policy.json](_truth/ecosystem-readiness-policy.json) | 生态扩展准入与 fail-close 策略真值（plugin/MCP readiness 等级） |
| [_truth/ecosystem-scenario-proof-bundle.json](_truth/ecosystem-scenario-proof-bundle.json) | 生态场景 proof bundle 真值（plugin/MCP/federation 的 success/fail-close/rollback 证据 source-map） |
| [_truth/ecosystem-adoption-gate.json](_truth/ecosystem-adoption-gate.json) | 生态 adoption gate 真值（builder/operator/governance 评分、rollout class 与 promotion criteria） |
| [_truth/ecosystem-surface-manifest.json](_truth/ecosystem-surface-manifest.json) | 生态 surface manifest 真值（跨 surface 的 canonical source-map：entrypoint、starter、smoke、rollback/readiness/proof） |
| [_truth/ecosystem-decision-rubric.json](_truth/ecosystem-decision-rubric.json) | 生态 recommendation 真值（use-case 到 plugin/MCP/federation/runtime core 的决策规则、why-not 与 next command） |
| [_truth/ecosystem-starter-kit-baseline.json](_truth/ecosystem-starter-kit-baseline.json) | 生态 starter-kit 基线真值（plugin/MCP/federation 的 starter asset、starter mode、smoke/rollback/readiness/proof 对齐契约） |
| [_truth/ecosystem-operator-readiness.json](_truth/ecosystem-operator-readiness.json) | 生态 operator readiness 真值（字段契约 + 当前 plugin/MCP/federation per-surface readiness records） |
| [_truth/federation-productization-profile.json](_truth/federation-productization-profile.json) | 联邦产品化分层真值工件（默认路径、风险边界、SLO 期望） |
| [_truth/plugin-lifecycle-productization.json](_truth/plugin-lifecycle-productization.json) | 插件生命周期产品化真值（discover/install/verify/activate/rollback） |
| [_truth/role-federation-plugin-mapping.json](_truth/role-federation-plugin-mapping.json) | 角色到联邦/插件产品化映射真值（tier/lifecycle/hook 约束） |
| [_fragments/README.md](_fragments/README.md) | 发布说明 JSON 片段目录与当前工件索引 |
| [_maturity/README.md](_maturity/README.md) | 发布成熟度注册表目录与当前 registry 索引 |

如需面向人的解释，请查看 [../01-users/03-guides/role-ecosystem-packaging.md](../01-users/03-guides/role-ecosystem-packaging.md)。

---

## 🎯 快速问题定位

| 我想... | 查看 |
|--------|------|
| 了解最新变更 | [变更日志](changelog.md) |
| 查看版本详情 | [v8.0.0](v8.0.0.md) |
| 了解发展方向 | [路线图](roadmap.md) |

## ✍️ 操作规范

- `_truth/` 是治理自动化读取的事实源；本页负责人类可读路由与解释。
- 路线图属于 process/context，不能替代 release truth。
- 用户与运维叙事应回指 `docs/01-users/`、`docs/03-operations/`，不要在本页复制其正文。

## 🔗 依赖关系

- 上级入口：`docs/README.md`
- 用户治理叙事：`../01-users/03-guides/role-ecosystem-packaging.md`
- operator 闭环：`../03-operations/ops-governance-workflow.md`
- process context：`../25-implementation/`, `../99-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/04-releases/README.md
python3 -m pytest tests/unit/test_release_role_ecosystem_packaging.py tests/unit/test_public_docs_quality.py tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- change log：`docs/04-releases/changelog.md`
- roadmap：`docs/04-releases/roadmap.md`
- truth artifacts：`docs/04-releases/_truth/`
- maturity registry：`docs/04-releases/_maturity/`
- fragments：`docs/04-releases/_fragments/`

## 🔄 如何更新本文件

- truth artifact 增减时更新路由表与 source map。
- 发布面从 process 晋升为 truth 时先更新 `_truth/`，再更新本页说明。
- 修改后运行结构校验和治理聚焦测试。

---

*返回 [文档中心](/docs/README.md)*
