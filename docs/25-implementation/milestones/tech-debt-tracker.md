---
Type: Document
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-26'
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
| TD-016 | Python 版本口径在 AGENTS/README/pyproject 中不一致 | 架构审查 2026-03-10 | P0 | 环境一致性 / CI / onboarding | ✅ RESOLVED |
| TD-017 | 打包元数据与实际运行模型不一致 | 架构审查 2026-03-10 | P0 | 构建/发布/安装语义 | ✅ RESOLVED |
| TD-018 | `conductor/` 文档边界与实际代码内容冲突 | 架构审查 2026-03-10 | P1 | 治理一致性 / 目录边界 | ✅ RESOLVED |
| TD-019 | 根目录辅助 agent/workflow 目录边界不清 | 架构审查 2026-03-10 | P1 | 上手成本 / 维护复杂度 | ✅ RESOLVED |
| TD-021 | 传统测试仍依赖顶层模块导入，但 organs 已逐步切到包内相对导入 | 深度扫描 2026-03-10 | P1 | 单元/集成测试收集稳定性 | PARTIAL — 最高信号 bootstrap hot spots 已移到 `pytest_configure` / 显式 helper 调用；剩余债务集中在低优先级 legacy test import 约定 |
| TD-022 | 仓库级现代化/lint 基仍然很高（UTC/StrEnum/注解/导入/空白等） | 深度扫描 2026-03-10 | P2 | 代码一致性 / 维护成本 | ✅ RESOLVED (手动修复 + ruff --fix) |
| TD-023 | 包拓扑与别名目录仍阻塞全仓静态分析（`D-*` 命名、symlink 目标缺失、别名层） | 深度扫描 2026-03-10 | P1 | mypy/ruff 全量扫描可靠性 | PARTIAL — 活跃 gate 已收敛到 `bin/metadata_audit.py --strict` 与 `bin/validate_layer_isolation.py --strict`，且当前 layer-isolation 结果已为 `0 violations`；剩余问题已转向 `.pyi` / re-export typing fidelity 与静态分析信号质量 |
| TD-024 | 测试收集环境不纯：缺失 API、后台线程副作用、磁盘配额泄漏 | 深度扫描 2026-03-10 | P1 | CI 稳定性 / 本地诊断效率 | PARTIAL — 高信号 import-time bootstrap side effects 已从 Z-Microkernel / D-Execution / Wave3 hot spots 中收敛；剩余问题主要是低优先级 stub bleed 与长尾测试副作用 |
| TD-025 | config 包导入结构缺失导致测试失败 | 本次修复 | P0 | 测试可用性 / 系统稳定性 | ✅ RESOLVED |

## 2026-04-02 M4 稳定性阶段进展

### 完成工作

- ✅ **TD-021 PARTIAL → 核心修复**: `di_container.py` 无效 type: ignore 注释修复
- ✅ **TD-023 PARTIAL → 核心修复**: `error_boundary.pyi` Python 3.12+ 语法降级至 3.11 兼容
- ✅ **TD-023 PARTIAL → 本轮进展**: `validate_layer_isolation.py --json` 已收敛到 `0 violations`
- ✅ **TD-024 PARTIAL → 本轮进展**: `tests/unit/nucleus/Z-Microkernel/conftest.py`、`tests/unit/organs/D-Execution/conftest.py`、`tests/integration/conftest_wave3.py` 已迁移到 `pytest_configure` / 显式 bootstrap
- ✅ **TD-002 IN_PROGRESS → 本轮进展**: `nucleus/Z-Spore/interfaces/facade.py` parser blocker 已移除，`nucleus/Z-Spore/interfaces/__init__.pyi` 已补齐 package re-export stub
- ✅ **D-Governance 模块补全**: 创建10个缺失的 stub 模块 (approval_router, collective_mind等)
- ✅ **D-Extension Phase 3**: PluginBase 和 ExtensionManifest 接口
- ✅ **CI/CD 流水线**: `.github/workflows/regression.yml`
- ✅ **ADR 文档**: 4个架构决策记录 (Context Broker, State Backend, Cloud Multi-tenant)
- ✅ **联邦协议**: IFederationProtocol 接口定义

### 剩余债务 (M5+ 持续优化)

- `TD-002` 历史模块类型注解补充（parser blocker 已清理，剩余为常规语义错误与历史注解债）
- `TD-021` 低优先级 legacy test import 约定 / 顶层导入依赖
- `TD-023` `.pyi` / package re-export typing fidelity 与别名静态分析对齐
- `TD-024` 低优先级测试环境纯度与 stub bleed 收束

## 2026-03-26 剩余高价值 TODO 落盘

- `TD-002` 仍处于 `IN_PROGRESS`：facade parser / re-export stub 已收口，但 `organs/` 历史模块与 `.pyi` 语义错误仍需继续清理。
- `TD-021` 仍为 `PARTIAL`：最高信号 conftest/bootstrap side effects 已收敛，剩余是较低优先级的 legacy test import 约定。
- `TD-023` 仍为 `PARTIAL`：layer isolation gate 已清零，当前 debt 已转成别名目录 / `.pyi` / re-export 静态分析一致性问题。
- `TD-024` 仍为 `PARTIAL`：import-time purity hot spots 已处理，剩余问题集中在低优先级 stub bleed 与长尾副作用。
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
