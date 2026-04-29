---
Type: Document
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-04-27'
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Created: 2026-03-07
Summary: 技术债务追踪 — 持续小额偿还，防止集中爆发
---

# Tech Debt Tracker

> *「技术债像高利率贷款，持续小额偿还通常优于积累后集中爆发。」*
> — Ryan Lopopolo, OpenAI Harness Engineering

> **SSOT note:** This document is the active source of truth for SharedBrain
> technical-debt status. If older audit or registry documents disagree, this
> tracker wins and the other document should be treated as historical context.
## 活跃债务 (Active)

| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |
|----|------|--------|------|--------|------|
| TD-001 | AGENTS.md 420行超限（目标≤60行导航页）| Lopopolo 反模式发现 | P1 | Agent上下文效率 | ✅ RESOLVED |
| TD-002 | `organs/` 部分模块缺乏类型注解 | Ruff 静态分析 | P2 | 代码可维护性 | IN_PROGRESS |
| TD-003 | 集成测试覆盖率不足（当前15个）| 质量uplift分析 | P1 | 系统稳定性 | ✅ RESOLVED (561 passed, +32 cross-domain) |
| TD-004 | Worker 错误消息非结构化（难以被Agent解析）| ADR-015 | P1 | Agent可读性 | ✅ RESOLVED (commit 6f68000b5) |
| TD-005 | `bos_daemon/api.py` /health 端点返回简单200 | M1 需求 | P0 | 生产可观测性 | ✅ RESOLVED |
| TD-007 | 缺少自动化 metadata 审计入口与严格校验 | 架构审查 | P0 | 治理一致性 | ✅ RESOLVED (`bin/metadata_audit.py --strict`) |
| TD-010 | PluginSandbox `memory_limit_mb` 仅为注解，未实际限制内存 | Phase 2 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-012 | `integration/domains/` 30+ 失败测试（async API不匹配 + 子系统未实现）| Phase 3 回顾 | P2 | 测试稳定性 | ✅ RESOLVED |
| TD-013 | MCP `/synapse/hello` 未在真实环境端对端测试 | Phase 3 回顾 | P1 | 系统稳定性 | ✅ RESOLVED |
| TD-014 | Calculator plugin `eval()` 安全性需 fuzzing 测试 | Phase 3 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-015 | `bos health --verbose` SLO 数据尚无真实 recording 调用 | Phase 3 回顾 | P2 | 可观测性 | ✅ RESOLVED (commit b2de755dc) |
| TD-016 | Python 版本口径在 docs/archive/root_cleanup_20260428/AGENTS/README/pyproject 中不一致 | 架构审查 2026-03-10 | P0 | 环境一致性 / CI / onboarding | ✅ RESOLVED |
| TD-017 | 打包元数据与实际运行模型不一致 | 架构审查 2026-03-10 | P0 | 构建/发布/安装语义 | ✅ RESOLVED |
| TD-018 | `conductor/` 文档边界与实际代码内容冲突 | 架构审查 2026-03-10 | P1 | 治理一致性 / 目录边界 | ✅ RESOLVED |
| TD-019 | 根目录辅助 agent/workflow 目录边界不清 | 架构审查 2026-03-10 | P1 | 上手成本 / 维护复杂度 | ✅ RESOLVED |
| TD-021 | 传统测试仍依赖顶层模块导入，但 organs 已逐步切到包内相对导入 | 深度扫描 2026-03-10 | P1 | 单元/集成测试收集稳定性 | PARTIAL — p3-import-topology 移除 13 处 organ product 文件中的 sys.path.insert |
| TD-022 | 仓库级现代化/lint 基仍然很高（UTC/StrEnum/注解/导入/空白等） | 深度扫描 2026-03-10 | P2 | 代码一致性 / 维护成本 | ✅ RESOLVED (手动修复 + ruff --fix) |
| TD-023 | 包拓扑与别名目录仍阻塞全仓静态分析（`D-*` 命名、symlink 目标缺失、别名层） | 深度扫描 2026-03-10 | P1 | mypy/ruff 全量扫描可靠性 | PARTIAL — bin/check_import_topology.py 上线；已清零 8 个活跃 L2 layer-isolation violations，剩余问题集中在包别名/静态分析面 |
| TD-024 | 测试收集环境不纯：缺失 API、后台线程副作用、磁盘配额泄漏 | 深度扫描 2026-03-10 | P1 | CI 稳定性 / 本地诊断效率 | PARTIAL — 修复 4 项：test_m5 (import path), test_operations (ExternalGovernanceRuntimeError), test_daemon_api_compat (BOS URI pattern), holo_memory_api (execute_write) |
| TD-025 | config 包导入结构缺失导致测试失败 | 本次修复 | P0 | 测试可用性 / 系统稳定性 | ✅ RESOLVED |

## 2026-04-02 M4 稳定性阶段进展

### 完成工作

- ✅ **TD-021 PARTIAL → 核心修复**: `di_container.py` 无效 type: ignore 注释修复
- ✅ **TD-023 PARTIAL → layer boundary slice**: `auctioneer` / `spore_distiller` / `phagocyte` / `gene_gossip` / `reputation_ledger` / `gene_receiver` 已切到 Z-Microkernel facade/gateway，`bin/validate_layer_isolation.py` 当前为 0 active violations
- ✅ **TD-023 PARTIAL → 核心修复**: `error_boundary.pyi` Python 3.12+ 语法降级至 3.11 兼容
- ✅ **D-Governance 模块补全**: 创建10个缺失的 stub 模块 (approval_router, collective_mind等)
- ✅ **D-Extension Phase 3**: PluginBase 和 ExtensionManifest 接口
- ✅ **CI/CD 流水线**: `.github/workflows/regression.yml`
- ✅ **ADR 文档**: 4个架构决策记录 (Context Broker, State Backend, Cloud Multi-tenant)
- ✅ **联邦协议**: IFederationProtocol 接口定义

### 剩余债务 (M5+ 持续优化)

- `TD-002` 历史模块类型注解补充 (1079处警告，需长期逐步修复)
- `TD-021` 测试文件 sys.path.insert 依赖 (产品代码已清理)
- `TD-023` .pyi 类型存完善 (138个警告，不影响产品运行)
- `TD-024` 测试环境纯度 (已修复关键问题)

## 2026-04-27 模块成熟度提升校准

### 本轮风险修复

- ✅ **TD-016 revalidation**: 根 `pyproject.toml` 已重新对齐项目 Python 3.13+ 运行基线，避免 README / AGENTS / 包元数据继续出现 3.11/3.12 口径漂移。
- ✅ **Historical debt correction**: `TECHNICAL_DEBT.md` 中 StateMgmt 明细已标明实现完成，但汇总结论仍写为 `MISSING`；本轮已修正为 `IMPLEMENTED`，降低后续架构评审误读风险。
- ✅ **Maturity roadmap**: 新增当前模块成熟度提升路线图：`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`。
- ✅ **TD-021 focused cleanup**: `tests/unit/genesis/test_biomarker_integrator.py` 已从 module-scope `sys.path.append` 迁移到共享 bootstrap，`bin/check_import_topology.py` 当前清洁。
- ✅ **MUP-005 contract slice**: D-Continuity / D-Extension / D-Cloud / D-Intelligence 已各补一个 focused contract regression，覆盖 handover audit ID uniqueness、extension deactivate idempotency、inactive tenant quota fail-close、future perception rejection。
- ✅ **TD-002 focused slice**: 已完成 D-Execution / D-Memory 核心路径约 65 个 return type hints 补齐，并用 D-Execution task/universal worker 与 D-Memory coordinator governance focused tests 做回归；TD-002 仍按存量长期债务保持 `IN_PROGRESS`。

### 后续成熟度主线

| 主线 | 目标 | 跟踪方式 |
|---|---|---|
| Runtime Core | 保持 CLI / daemon / BOS-URI / execution 主链稳定，所有新增能力先证明 surface != truth | 单元测试、daemon/API focused tests、BOS-URI contract checks |
| Architecture Hygiene | 消除文档与实现位置矛盾，持续收束 layer / facade / import topology | `bin/validate_layer_isolation.py`、metadata audit、文档导航校验 |
| Test Purity | 继续偿还 TD-021 / TD-024，降低测试收集环境副作用 | `bin/check_import_topology.py` + focused pytest + full unit suite |
| Emerging Domains | D-Continuity、D-Extension、D-Cloud、D-Intelligence 以 contract + focused validation 推进成熟度 | 每域最小 contract test + docs/archive/root_cleanup_20260428/AGENTS/README 同步；首批 MUP-005 regression 已落地 |

## 2026-03-26 剩余高价值 TODO 落盘

- `TD-002` 仍处于 `IN_PROGRESS`：现有类型清理已经推进，但 `organs/` 历史模块仍需继续补注解和收束导入。
- `TD-021` 仍为 `PARTIAL`：传统测试对顶层模块导入的依赖尚未完全清除，测试收集稳定性还不算彻底收官。
- `TD-023` 仍为 `PARTIAL`：包拓扑 / 别名目录 / `D-*` 命名仍阻碍全仓静态分析可靠性。
- `TD-024` 仍为 `OPEN`：测试收集环境纯度问题还在，后台线程副作用、磁盘配额泄漏和缺失 API 仍需继续清理。
- Memory sovereignty 已完成第一阶段；第二阶段剩余目标是其余 memory service 读模型统一接入 `MemorySovereigntyContext`，优先候选为 `context_sandbox.py` 与 `memory_sifter.py`。

## TD-002 阶段进展（2026-03-10）

- 已统一根仓库 `pyproject.toml` 的 Python / Ruff / mypy 基线到 `py313`，并将 `TD-002` 状态从 `OPEN` 推进到 `IN_PROGRESS`
- 已完成一批 `D-Execution` 类型/导入清理：`arena_harness.py`、`communication/message_broker.py`、`mapping/binding_strategies.py`、`mapping/role_worker_mapper.py`、`mapping/worker_registry.py`、`mapping/worker_abstraction.py`、`mapping/enhanced_binding_strategy.py`、`worker_registry.py`
- 已完成一批 `D-Immunity` 类型/导入清理：`permission_checker.py`、`runtime_call_tracker.py`、`behavioral_fingerprint.py`、`bayesian_updater.py`、`permission_guard.py`、`immunity_guard.py`、`security_manager.py`、`reflection_engine.py`、`resource_telemetry.py`、`rbac.py`、`health_check.py`、`metabolic_lock.py`、`main_controller.py`
- 已补充或稳定验证的关键测试包括：`tests/unit/nucleus/test_project_paths.py`、`tests/unit/organs/D-Governance/test_arena_harness_migration.py`、`tests/unit/organs/D-Immunity/test_behavioral_fingerprint.py`、`tests/integration/domains/test_end_to_end.py`
- 剩余工作仍以"存量逐步修复"为主，后续优先继续清理 `organs/D-Immunity/` 与 `organs/D-Execution/` 中未覆盖的历史模块

## 债务评估标准

| 优先级 | 描述 | 目标偿还时间 |
|--------|------|------------|
| P0 | 影响生产可用性 | 当前 Sprint |
| P1 | 影响开发效率或Agent可读性 | 下一里程碑内 |
| P2 | 影响代码质量/可维护性 | 下一阶段内 |
| P3 | 优化项 | 有空闲时处理 |

## GC Agent 自动扫描记录

*由 M7.GC 垃圾回收 Agent 定期更新（待 M7 实现）*

| 扫描日期 | 发现问题数 | 自动修复数 | 需人工处理 |
|---------|-----------|-----------|-----------|
| — | — | — | — |

## Phase 10 偿还计划（2026-03-08 产品委员会决议）

| TD | 描述 | Phase 10 优先级 | 目标阶段 | 解决方案 |
|----|------|---------------|---------|---------|
| TD-014 | Calculator `eval()` 安全漏洞 | **P0** | Phase 10A 第一周 | ✅ RESOLVED `ast.literal_eval` + 白名单运算符解析器 (4f3b575dd) |
| TD-015 | SLO `record()` 无调用点 | P1 | Phase 10A | ✅ RESOLVED WS-OBS：uri_router.py AOP 注入 + slo_pipeline.py (b2de755dc) |
| TD-012 | integration/domains/ 30+失败 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-013 | MCP /synapse/hello E2E 缺失 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-010 | PluginSandbox 内存限制未实现 | P2 | Phase 10B | ✅ RESOLVED `resource.setrlimit` 实现 (4f3b575dd) |
| TD-003 | 集成测试不足（~15个）| P1 | Phase 10A-B | ✅ RESOLVED 561 passed (+32) governance/immunity/economy flows |
| TD-004 | 错误消息非结构化 | P1 | Phase 10B | 强制 `nucleus/interfaces/structured_errors.py` |
| TD-002 | 类型注解不完整 | P2 | Phase 10B-C | 新增代码 100% 注解；存量逐步修复 |

*本文档由 @Prime 维护，每阶段复盘时更新。Phase 10 偿还计划：2026-03-08 产品委员会确认。*
| TD-025 | config 包导入结构缺失导致测试失败 | 本次修复 | P0 | 测试可用性 / 系统稳定性 | ✅ RESOLVED |
