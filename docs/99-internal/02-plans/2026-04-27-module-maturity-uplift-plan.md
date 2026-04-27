---
Type: LeafNavigator
Status: CURRENT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-04-27'
Layer: L1
Domain: docs/plans
Authority: docs/25-implementation/milestones/tech-debt-tracker.md
Summary: Current roadmap for documentation iteration, risk remediation, and module maturity uplift across SharedBrain B-OS domains.
Tags:
  - maturity
  - roadmap
  - documentation
  - risk
  - modules
---

# SharedBrain B-OS 模块成熟度提升路线图

## 🗺️ 位置与职责

本文件是当前模块成熟度提升路线图，位于 `docs/99-internal/02-plans/`，用于把“迭代文档内容、完成风险修复、提升项目各模块成熟度”收束为可执行主线。

它的职责是先修正会误导开发和治理判断的事实源风险，再按能力成熟度推进各模块的 contract、测试、文档和运行证据。

## 📁 路由表

| 关注点 | 位置 | 说明 |
|---|---|---|
| 当前技术债 SSOT | `docs/25-implementation/milestones/tech-debt-tracker.md` | 本路线图的上游风险与债务状态来源 |
| Canonical architecture packet | `ARCHITECTURE.md`, `docs/20-architecture/` | 本路线图的架构边界来源 |
| 计划目录入口 | `docs/99-internal/02-plans/AGENTS.md` | 本路线图的发现入口 |
| 运行时主链 | `bin/bos`, `nucleus/Z-Microkernel/infrastructure/bos_daemon/`, `organs/D_Execution/` | 成熟度提升优先保护的核心链路 |

## 1. 目标

当前优先保护的运行时主链是：

```text
CLI -> daemon / control plane -> BOS-URI routing -> D-Execution / swarm / workers
```

所有成熟度提升都必须保持 `surface != truth`、`ingress != ownership` 和层级依赖方向：

```text
organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore
```

## 2. 当前成熟度分层

| 层级 | 模块 / 能力 | 当前判断 | 下一步目标 |
|---|---|---|---|
| Core | CLI、daemon/control plane、BOS-URI、D-Execution | 主运行链清晰，是系统稳定性的中心 | 保持回归测试和文档入口同步，新增能力必须走 contract-first |
| Mature | D-Memory、D-Gateway、D-Economy、D-Immunity、D-Harvest / KnowledgeIntegration | 业务能力真实存在，跨域链路较完整 | 补齐跨域流程证据，继续减少导入拓扑和测试环境债务 |
| Usable but narrow | D-Governance、D-Monitoring、Dashboard / pulse | 可用但适用面集中 | 明确 truth owner，补齐 focused validation 和 operator 文档 |
| Emerging | D-Continuity、D-Extension、D-Cloud、D-Intelligence | 方向清晰，部分能力仍需 contract / runtime evidence | 每域定义最小可验证 contract、失败模式和测试包 |
| Experimental | frontend、demo、体验型 surface | 展示和探索价值高，但不代表 runtime core 成熟度 | 在文档中明确 experimental 边界，避免过度承诺 |

## 3. 已完成的风险修复与成熟度切片

| 风险 | 修复 | 影响 |
|---|---|---|
| Python 版本口径漂移 | 根 `pyproject.toml` 对齐 Python 3.13+，同步 black / ruff / mypy target | 降低 CI、安装、onboarding 误配风险 |
| StateMgmt 文档结论矛盾 | `TECHNICAL_DEBT.md` 汇总结论由 `MISSING` 修正为 `IMPLEMENTED` | 避免架构评审误判已实现状态管理为缺失 |
| 缺少当前成熟度路线图 | 新增本文件并同步计划目录导航 | 后续风险修复和模块成熟度提升有可追踪入口 |
| Python 3.13 typing modernization | `UP040` / `UP046` / `UP047` 暂归入 TD-002 存量类型现代化，不混入本轮低风险修复 | 保持 ruff 质量门可运行，同时把 PEP 695 迁移留给独立 slice |
| TD-021 import topology | `tests/unit/genesis/test_biomarker_integrator.py` 改用共享 bootstrap | `bin/check_import_topology.py` 回到 clean，降低测试收集顺序依赖 |
| D-Continuity contract evidence | HandoverLog 重复同边 handover 使用唯一 ID，保留完整 audit records | 避免同毫秒交接记录冲突导致 audit chain 丢失 |
| D-Extension contract evidence | `deactivate()` 对已安装未激活扩展变为幂等 no-op | lifecycle state machine 更稳定，避免非 active 状态误入 ERROR |
| D-Cloud contract evidence | inactive tenant 的 quota check fail-close | 悬停/停用租户不能继续消费 workers / tasks / storage / rate quota |
| D-Intelligence contract evidence | PerceptionValidation 拒绝 future-dated perception input | reasoning 前置感知验证更严格，避免不可证明事实进入推理链 |

## 4. 6A 执行框架

### A1 Align — 范围对齐

- 输入：现有架构文档、技术债 tracker、功能梳理结果、当前 CLI/daemon surface。
- 输出：以运行时主链为中心的模块成熟度目标。
- 非目标：不在本轮做大规模目录重构、不把 demo/frontend 成熟度包装成 core 能力。

### A2 Architect — 架构原则

- 以 `docs/20-architecture/` 和 `ARCHITECTURE.md` 为 canonical architecture packet。
- 以 `docs/25-implementation/milestones/tech-debt-tracker.md` 为技术债 SSOT。
- 高风险跨层改动先设计 facade / contract，不直接移动核心实现。
- Emerging domain 必须先有 typed truth object、owner domain、focused validation。

### A3 Atomize — 原子任务

| ID | 任务 | 目标模块 | 验收 |
|---|---|---|---|
| MUP-001 | 修正 Python 版本基线 | repo / packaging | `pyproject.toml` 与 Python 3.13+ 口径一致 |
| MUP-002 | 修正历史技术债矛盾 | docs / governance | StateMgmt 汇总结论与实现状态一致 |
| MUP-003 | 建立成熟度路线图 | docs / planning | 本路线图可从计划目录发现 |
| MUP-004 | 核对 active debt 状态 | TD-002 / TD-021 / TD-023 / TD-024 | 已完成首个 TD-021 focused cleanup；其余项保留分批偿还路径 |
| MUP-005 | 为 emerging domains 补最小 contract 证据 | D-Continuity / D-Extension / D-Cloud / D-Intelligence | 已完成每域一个 focused contract regression |
| MUP-006 | 更新对外功能表达 | README / overview / reference docs | 文档明确 core / mature / emerging / experimental 边界 |
| MUP-007 | PEP 695 类型现代化 | TD-002 / typing cleanup | 分批迁移 `TypeAlias`、`Generic` subclasses 与 generic functions，移除 `UP040` / `UP046` / `UP047` 忽略 |

### A4 Approve — 风险控制

| 风险 | 控制策略 |
|---|---|
| 误改 Z-Core / Z-Spore | 本轮不做核心 law/genome 编辑；若必须修改，先 RFC + Prime approval |
| 大规模架构迁移破坏运行时 | 先做 doc / config / contract 级修复，再按 focused tests 推进 |
| 文档愿景化过度 | 所有功能表达都带成熟度标签，不把 demo surface 说成 runtime core |
| 包元数据变更影响旧 Python 用户 | 项目已声明 Python 3.13+；旧版本兼容不作为当前 runtime 目标 |

### A5 Automate — 执行顺序

1. 完成低风险事实源修复：版本基线、历史债务矛盾、计划入口。
2. 验证文档和配置解析：metadata audit、context compiler、配置加载。
3. 针对 active debt 制定 focused 修复包。
4. 每个模块按“contract -> focused test -> docs -> broader tests”提升成熟度。

### A6 Assess — 质量门

每轮成熟度提升至少满足：

- 文档入口可发现，且不与 canonical architecture packet 冲突。
- 变更有 focused validation 或明确未覆盖风险。
- 不新增 layer violation、未授权 Z-Core 编辑或 hardcoded path。
- 对外能力描述区分 core / mature / usable-but-narrow / emerging / experimental。

## 5. 模块成熟度提升路线

| 模块 | 当前下一步 |
|---|---|
| D-Execution | 固化 worker / task / result contract，继续减少传统测试导入拓扑依赖 |
| D-Memory | 统一 memory service 读模型接入 sovereignty context，补齐 focused tests |
| D-Gateway | 区分 API / federation / MCP ingress 与 owner truth，补齐 extension market Phase 3 风险记录 |
| D-Governance | 将 approvals / committee / workflow 的 truth object 与 CLI surface 对齐 |
| D-Economy | 增加资源治理和 EU 账本场景的 focused regression |
| D-Immunity | 继续收束安全扫描、sandbox、rate limiting 和 audit 证据 |
| D-Genesis | 将 evolution / self-healing 作为受控实验面，明确 crystallization gate |
| D-Continuity | 已补 handover audit ID uniqueness；下一步补 SessionSync / CrossDomainHandover E2E |
| D-Extension | 已补 deactivate idempotency；下一步补 lifecycle transition matrix / capability manifest match |
| D-Cloud | 已补 inactive tenant quota fail-close；下一步补 cross-tenant isolation / billing idempotency |
| D-Intelligence | 已补 future perception rejection；下一步补 confidence threshold / RBAC integration |
| D-Monitoring | dashboard / pulse 作为 projection surface，不承载隐藏 truth |
| D-Logos | 继续承担文档治理、metadata audit 和 context compiler 验证 |
| D-Harvest / D-KnowledgeIntegration | 用端到端知识流验证采集、整合、FactGraph 入库和上下文注入 |
| D-Harness | 作为成熟度雷达和回归测试框架，承接模块级评估证据 |

## 6. 验证入口

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/AGENTS.md
python3 bin/metadata_audit.py --strict
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
```

## 7. 后续收口

- 下一轮优先处理 TD-023、TD-024 中仍为 `PARTIAL` 的包拓扑与测试环境纯度问题，并继续缩小 TD-002 存量类型债。
- 每完成一个模块 maturity slice，同步本路线图或技术债 tracker，而不是新增孤立计划。
- 若某个 emerging domain 达到 mature，应补充对应 focused validation bundle 和 README / AGENTS 入口。

## ✍️ 操作规范

- 更新本路线图时，先核对 `tech-debt-tracker.md` 和 canonical architecture packet。
- 不把 demo、frontend 或体验型 surface 直接提升为 runtime core。
- 涉及 Z-Core / Z-Spore 的变更必须先走 RFC 与 Prime approval。
- 每个 maturity slice 都应记录 owner domain、truth object、validation evidence 和剩余风险。

## 🔗 依赖关系

- 上游：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 上游：`ARCHITECTURE.md`、`docs/20-architecture/`
- 下游：各 D-domain `AGENTS.md`、README、focused validation bundles
- 协作入口：`bin/bos`、daemon/control plane、BOS-URI routing、D-Execution

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/02-plans/AGENTS.md
python3 bin/metadata_audit.py --strict
```

## 📚 文档位置

- 当前路线图：本文件
- 技术债 SSOT：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 架构总览：`ARCHITECTURE.md`
- 架构目录：`docs/20-architecture/README.md`
- 计划目录：`docs/99-internal/02-plans/AGENTS.md`

## 🔄 如何更新本文件

- 完成一个 maturity slice 后，同步更新“已完成风险修复”或“模块成熟度提升路线”。
- 若新增计划文件，必须同步 `docs/99-internal/02-plans/AGENTS.md`。
- 修改后运行本文件列出的 context compiler 与 metadata audit 验证入口。
