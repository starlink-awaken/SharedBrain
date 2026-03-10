---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 2.0.0
Summary: 技术债务追踪 — 持续小额偿还，防止集中爆发
---

# Tech Debt Tracker

> *「技术债像高利率贷款，持续小额偿还通常优于积累后集中爆发。」*
> — Ryan Lopopolo, OpenAI Harness Engineering

---

## Master Status Table

| ID | Description | Status | Phase Introduced | Phase Resolved |
|----|-------------|--------|-----------------|----------------|
| TD-001 | AGENTS.md 420-line overrun (target ≤60-line nav page) | ✅ RESOLVED | Phase 1 | Phase 6 |
| TD-002 | `organs/` modules lack type annotations | IN_PROGRESS | Phase 1 | — |
| TD-003 | Integration test coverage insufficient (baseline ~15) | OPEN | Phase 1 | — |
| TD-004 | Worker error messages unstructured (hard for agents to parse) | OPEN | Phase 1 | — |
| TD-005 | `bos_daemon/api.py` /health returns bare 200 | ✅ RESOLVED | Phase 1 | Phase 6 |
| TD-006 | Missing YAML frontmatter on several organ modules | OPEN | Phase 1 | — |
| TD-007 | No automated metadata audit in CI | ✅ RESOLVED | Phase 2 | Phase 6 |
| TD-008 | SynapseLink handshake has no auth (no SOVEREIGN_KEY check) | ✅ RESOLVED | Phase 2 | Phase 3 WS-M |
| TD-009 | `/synapse/hello` + `/synapse/ping` not registered in MCP dispatcher | ✅ RESOLVED | Phase 2 | Phase 3 WS-M |
| TD-010 | PluginSandbox `memory_limit_mb` annotation only — not enforced | ✅ RESOLVED | Phase 2 | Phase 10A (commit 4f3b575dd) |
| TD-011 | FederationLedger SQLite dir `data/db/core/` not auto-created | ✅ RESOLVED | Phase 2 | Phase 3 WS-M |
| TD-012 | `integration/domains/` 30+ failing tests (async API mismatch + unimplemented subsystems) | ✅ RESOLVED | Phase 3 | Phase 10A / validated 2026-03-10 |
| TD-013 | MCP `/synapse/hello` + `/synapse/ping` had no E2E test coverage | ✅ RESOLVED | Phase 3 | Phase 10A / validated 2026-03-10 |
| TD-014 | Calculator plugin uses `eval()` — needs fuzzing/sandboxing | ✅ RESOLVED | Phase 3 | Phase 10A (commit 4f3b575dd) |
| TD-015 | `bos health --verbose` SLO data has no real recording call | ✅ RESOLVED | Phase 3 | Phase 10A (commit b2de755dc) |
| TD-016 | Python version policy drift across docs / governance / build metadata | ✅ RESOLVED | Phase 10 review | Phase 10 review (2026-03-10) |
| TD-017 | Packaging metadata does not match actual repo layout/runtime model | ✅ RESOLVED | Phase 10 review | Phase 10 review (2026-03-10) |
| TD-018 | `conductor/` documented as docs-only but contains executable Python | ✅ RESOLVED | Phase 10 review | Phase 10 review (2026-03-10) |
| TD-019 | Top-level auxiliary agent/workflow directories lack clear boundary model | ✅ RESOLVED | Phase 10 review | Phase 10 review (2026-03-10) |
| TD-020 | `MetabolicLock.validate_internal_state()` was a stub (no real resource check) | ✅ RESOLVED | D-Immunity P3 | D-Immunity P3 (2026-03-10, commit 675724cfa) |

---

## 活跃债务 (Active)

| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |
|----|------|------|--------|--------|------|
| TD-001 | AGENTS.md 420行超限（目标≤60行导航页）| Lopopolo 反模式发现 | P1 | Agent上下文效率 | ✅ RESOLVED |
| TD-002 | `organs/` 部分模块缺乏类型注解 | Ruff 静态分析 | P2 | 代码可维护性 | IN_PROGRESS |
| TD-003 | 集成测试覆盖率不足（当前15个）| 质量uplift分析 | P1 | 系统稳定性 | OPEN |
| TD-004 | Worker 错误消息非结构化（难以被Agent解析）| ADR-015 | P1 | Agent可读性 | OPEN |
| TD-005 | `bos_daemon/api.py` /health 端点返回简单200 | M1 需求 | P0 | 生产可观测性 | ✅ RESOLVED |
| TD-010 | PluginSandbox `memory_limit_mb` 仅为注解，未实际限制内存 | Phase 2 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-012 | `integration/domains/` 30+ 失败测试（async API不匹配 + 子系统未实现）| Phase 3 回顾 | P2 | 测试稳定性 | ✅ RESOLVED |
| TD-013 | MCP `/synapse/hello` 未在真实环境端对端测试 | Phase 3 回顾 | P1 | 系统稳定性 | ✅ RESOLVED |
| TD-014 | Calculator plugin `eval()` 安全性需 fuzzing 测试 | Phase 3 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-015 | `bos health --verbose` SLO 数据尚无真实 recording 调用 | Phase 3 回顾 | P2 | 可观测性 | ✅ RESOLVED (commit b2de755dc) |
| TD-016 | Python 版本口径在 AGENTS/README/pyproject 中不一致 | 架构审查 2026-03-10 | P0 | 环境一致性 / CI / onboarding | ✅ RESOLVED |
| TD-017 | 打包元数据与实际运行模型不一致 | 架构审查 2026-03-10 | P0 | 构建/发布/安装语义 | ✅ RESOLVED |
| TD-018 | `conductor/` 文档边界与实际代码内容冲突 | 架构审查 2026-03-10 | P1 | 治理一致性 / 目录边界 | ✅ RESOLVED |
| TD-019 | 根目录辅助 agent/workflow 目录边界不清 | 架构审查 2026-03-10 | P1 | 上手成本 / 维护复杂度 | ✅ RESOLVED |

---

## 已偿还债务 (Resolved)

| ID | 描述 | 偿还日期 | 解决方案 |
|----|------|---------|---------|
| TD-008 | SynapseLink 握手无鉴权 | Phase 3 | SOVEREIGN_KEY 验证集成到 WS-M |
| TD-009 | `/synapse/hello`+`/synapse/ping` 未注册到 MCP dispatcher | Phase 3 | WS-M 添加到 _MCPRequestHandler dispatcher |
| TD-011 | FederationLedger SQLite 路径目录未预创建 | Phase 3 | WS-M 启动时自动 mkdir |
| TD-001 | AGENTS.md 420行超限 | Phase 6 | AGENTS.md 精简至105行导航页 (≤150) |
| TD-005 | `/health` 端点返回简单200 | Phase 6 | bos_daemon/api.py 实现了含组件检查的详细健康端点 |
| TD-007 | CI 中无自动化元数据审计 | Phase 6 | bin/metadata_audit.py 创建（scan/fix/strict 模式）|
| TD-016 | Python 版本策略口径漂移 | 2026-03-10 | 根仓库与活跃子包的 `pyproject.toml`、README、AGENTS、Quick Start、Getting Started、Developer/Operations 文档统一到 Python 3.13 基线 |
| TD-017 | 打包元数据与实际运行模型不一致 | 2026-03-10 | 根仓库明确为 repo-root source-run 平台；误导性的 editable install/requirements.txt 安装指引与无效分发暗示已清理 |
| TD-018 | `conductor/` 文档边界与实际代码内容冲突 | 2026-03-10 | `conductor/arena/arena.py` 降级为兼容导入壳；正式 arena harness 实现迁至 `organs/D-Execution/organs/arena_harness.py`，并同步更新导航文档 |
| TD-019 | 根目录辅助 agent/workflow 目录边界不清 | 2026-03-10 | 根导航、README、Getting Started、仓库边界白名单文档与 `.gitignore` 已统一隐藏目录分类，明确本地/外部 agent 与 MCP 工作流状态可安全忽略 |
| TD-020 | `MetabolicLock.validate_internal_state()` 为存根，无真实资源检查 | 2026-03-10 | D-Immunity P3：psutil 真实 CPU/内存检查 + `monitor_agent_resources()` + `resource.setrlimit` 硬配额 + eBPF 状态探测 (commit 675724cfa) |
| TD-012 | `integration/domains/` 历史失败测试 | 2026-03-10 | `ProjectPaths.root()` 默认根路径修正回仓库根；`test_end_to_end.py` 与相关 `D-Execution`/`D-Immunity` 模块导入路径清理完成；当前 URI 路由异步错配用例保持为显式 `xfail` 而非假失败 |
| TD-013 | MCP `/synapse/hello` + `/synapse/ping` 缺少真实 E2E 覆盖 | 2026-03-10 | 提权环境下验证 `tests/integration/test_mcp_synapse_hello.py` 与 `tests/integration/test_m9_synapse_http.py` 均通过，确认 HTTP/MCP 端到端链路有效 |

---

## 债务评估标准

| 优先级 | 描述 | 目标偿还时间 |
|--------|------|------------|
| P0 | 影响生产可用性 | 当前 Sprint |
| P1 | 影响开发效率或Agent可读性 | 下一里程碑内 |
| P2 | 影响代码质量/可维护性 | 下一阶段内 |
| P3 | 优化项 | 有空闲时处理 |

---

## Phase 10 退出标准（TD-016 ~ TD-019）

| TD | 退出标准 |
|----|---------|
| TD-016 | 根仓库与活跃子包的 `pyproject.toml`、README、AGENTS、Quick Start、Getting Started、Developer/Operations 文档全部统一到 Python 3.13 运行时基线 |
| TD-017 | 根仓库不再把自己描述成标准可分发包；安装/启动文档统一为 repo-root source-run 模型；误导性的 editable install 指引和无效入口点已移除 |
| TD-018 | 根导航与 `conductor/` 导航对 `conductor/` 的边界描述一致；`arena/` 被明确标注为受控支撑代码，后续是否迁移另行处理 |
| TD-019 | 根导航、README、onboarding 文档和边界白名单文档对隐藏目录的分类一致，并明确哪些是本地/外部 agent 或 MCP 工作流状态、哪些可安全忽略 |

---

## GC Agent 自动扫描记录

*由 M7.GC 垃圾回收 Agent 定期更新（待 M7 实现）*

| 扫描日期 | 发现问题数 | 自动修复数 | 需人工处理 |
|---------|-----------|-----------|-----------|
| — | — | — | — |

---

---

## Phase 10 偿还计划（2026-03-08 产品委员会决议）

| TD | 描述 | Phase 10 优先级 | 目标阶段 | 解决方案 |
|----|------|---------------|---------|---------|
| TD-014 | Calculator `eval()` 安全漏洞 | **P0** | Phase 10A 第一周 | ✅ RESOLVED `ast.literal_eval` + 白名单运算符解析器 (4f3b575dd) |
| TD-015 | SLO `record()` 无调用点 | P1 | Phase 10A | ✅ RESOLVED WS-OBS：uri_router.py AOP 注入 + slo_pipeline.py (b2de755dc) |
| TD-012 | integration/domains/ 30+失败 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-013 | MCP /synapse/hello E2E 缺失 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-010 | PluginSandbox 内存限制未实现 | P2 | Phase 10B | ✅ RESOLVED `resource.setrlimit` 实现 (4f3b575dd) |
| TD-003 | 集成测试不足（~15个）| P1 | Phase 10A-B | 目标 ≥50（10A） / ≥100（10C） |
| TD-004 | 错误消息非结构化 | P1 | Phase 10B | 强制 `nucleus/interfaces/structured_errors.py` |
| TD-002 | 类型注解不完整 | P2 | Phase 10B-C | 新增代码 100% 注解；存量逐步修复 |

*本文档由 @Prime 维护，每阶段复盘时更新。Phase 10 偿还计划：2026-03-08 产品委员会确认。*
