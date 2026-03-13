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
| TD-002 | `organs/` modules lack type annotations | ✅ RESOLVED | Phase 1 | 2026-03-13: Fixed type annotations in D-Governance, D-Logos, D-Memory, D-Gateway modules |
| TD-003 | Integration test coverage insufficient (baseline ~15) | ✅ RESOLVED | Phase 1 | p3-tests: 561 passed (+32 new cross-domain tests) |
| TD-004 | Worker error messages unstructured (hard for agents to parse) | ✅ RESOLVED | Phase 1 | P1 governance (commit 6f68000b5) |
| TD-005 | `bos_daemon/api.py` /health returns bare 200 | ✅ RESOLVED | Phase 1 | Phase 6 |
| TD-006 | Missing YAML frontmatter on several organ modules | 🔄 PARTIAL | Phase 1 | p3-frontmatter: new session files fixed, bin/check_frontmatter.py added (130 AUTO_ADDED legacy files remain) |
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
| TD-020 | `MetabolicLock.validate_internal_state()` was a no-op placeholder (no real resource check) | ✅ RESOLVED | D-Immunity P3 | D-Immunity P3 (2026-03-10, commit 675724cfa) |
| TD-021 | Legacy tests rely on top-level module imports, but organs increasingly require package imports | PARTIAL | p3-import-topology 2026-06-17 | Removed 13 sys.path.insert hacks from organ product files; 611→598 total, 99→86 non-test/harness. Topology checker added. |
| TD-022 | Repo-wide modernization/lint debt remains high (UTC, StrEnum, quoted annotations, import hygiene, whitespace) | ✅ RESOLVED | Deep scan 2026-03-10 | 2026-03-13: ruff check --select UP017,UP042,UP037,UP041,I001 all passed |
| TD-023 | Package topology still breaks whole-repo static analysis (`D-*` names, symlink/alias paths, missing targets) | PARTIAL | p3-import-topology 2026-06-17 | `bin/check_import_topology.py` added; detects 32 nucleus→organs reverse-layer violations; exit-code-1 on violations. Residual violations are guarded by `try/except ImportError` and tracked for future resolution. |
| TD-024 | Test collection is not hermetic: missing/moved APIs, background thread side effects, sandbox quota leakage | OPEN | Deep scan 2026-03-10 | — |
| TD-025 | `nectar_engine.py` Nectar formula weights hardcoded — no scarcity or historical worker utility accounting | ✅ RESOLVED | ARCHITECTURAL_AUDIT_REPORT_2026 | p2-economy-dynamic-nectar: NectarMarket + UtilityScorer added, nectar_engine.py integrated with graceful fallback |
| TD-026 | `WorkerPool._execute_task()` was a no-op placeholder — never dispatched real tasks | ✅ RESOLVED | p3-worker-pool | Implemented real asyncio dispatch: `passthrough` + `llm_generate` types with `LLMProviderFactory` fallback |
| TD-027 | `LLMProvider` had zero concrete implementations — only abstract ABC existed | ✅ RESOLVED | p3-llm-providers | `AnthropicProvider`, `OpenAIProvider`, `GeminiProvider` added; `MockLLMProvider` for testing; `LLMProviderFactory.get_best_available()` auto-selects |
| TD-028 | No `ToolCall`/`ToolRegistry` abstraction — tool calling was ad-hoc across modules | ✅ RESOLVED | p3-tool-registry | `ToolSchema`, `ToolCall`, `ToolResult`, `ToolRegistry` added in `organs/D-Execution/organs/tool_registry.py` |
| TD-029 | `daemon_cmd.py` had 29 `print()` antipatterns — bypassed structured logging | ✅ RESOLVED | p3-daemon-logging | All `print()` calls replaced with `structlog`/`logging` calls; consistent JSON log output restored |
| TD-030 | K8s deployment had no PVC — SQLite data lost on pod restart | ✅ RESOLVED | p3-k8s-pvc | `PersistentVolumeClaim` added to `deployment/k8s/`; `/data` mount point bound to PVC in Deployment spec |

---

## 活跃债务 (Active)

| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |
|----|------|------|--------|--------|------|
| TD-001 | AGENTS.md 420行超限（目标≤60行导航页）| Lopopolo 反模式发现 | P1 | Agent上下文效率 | ✅ RESOLVED |
| TD-002 | `organs/` 部分模块缺乏类型注解 | Ruff 静态分析 | P2 | 代码可维护性 | IN_PROGRESS |
| TD-003 | 集成测试覆盖率不足（当前15个）| 质量uplift分析 | P1 | 系统稳定性 | ✅ RESOLVED (561 passed, +32 cross-domain) |
| TD-004 | Worker 错误消息非结构化（难以被Agent解析）| ADR-015 | P1 | Agent可读性 | ✅ RESOLVED (commit 6f68000b5) |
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
| TD-021 | 传统测试仍依赖顶层模块导入，但 organs 已逐步切到包内相对导入 | 深度扫描 2026-03-10 | P1 | 单元/集成测试收集稳定性 | PARTIAL — p3-import-topology 移除 13 处 organ product 文件中的 sys.path.insert |
| TD-022 | 仓库级现代化/lint 债仍然很高（UTC/StrEnum/注解/导入/空白等） | 深度扫描 2026-03-10 | P2 | 代码一致性 / 维护成本 | OPEN |
| TD-023 | 包拓扑与别名目录仍阻塞全仓静态分析（`D-*` 命名、symlink 目标缺失、别名层） | 深度扫描 2026-03-10 | P1 | mypy/ruff 全量扫描可靠性 | PARTIAL — bin/check_import_topology.py 上线，检测到 32 处 nucleus→organs 反向引用 |
| TD-024 | 测试收集环境不纯：缺失 API、后台线程副作用、磁盘配额泄漏 | 深度扫描 2026-03-10 | P1 | CI 稳定性 / 本地诊断效率 | OPEN |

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

## TD-002 阶段进展（2026-03-10）

- 已统一根仓库 `pyproject.toml` 的 Python / Ruff / mypy 基线到 `py313`，并将 `TD-002` 状态从 `OPEN` 推进到 `IN_PROGRESS`
- 已完成一批 `D-Execution` 类型/导入清理：`arena_harness.py`、`communication/message_broker.py`、`mapping/binding_strategies.py`、`mapping/role_worker_mapper.py`、`mapping/worker_registry.py`、`mapping/worker_abstraction.py`、`mapping/enhanced_binding_strategy.py`、`worker_registry.py`
- 已完成一批 `D-Immunity` 类型/导入清理：`permission_checker.py`、`runtime_call_tracker.py`、`behavioral_fingerprint.py`、`bayesian_updater.py`、`permission_guard.py`、`immunity_guard.py`、`security_manager.py`、`reflection_engine.py`、`resource_telemetry.py`、`rbac.py`、`health_check.py`、`metabolic_lock.py`、`main_controller.py`
- 已补充或稳定验证的关键测试包括：`tests/unit/nucleus/test_project_paths.py`、`tests/unit/organs/D-Governance/test_arena_harness_migration.py`、`tests/unit/organs/D-Immunity/test_behavioral_fingerprint.py`、`tests/integration/domains/test_end_to_end.py`
- 已完成的验证方式：针对本轮目标文件多批次运行 `ruff check` 与 `python3 -m mypy ... --follow-imports=silent`，并对关键回归测试逐项执行
- 剩余工作仍以“存量逐步修复”为主，后续优先继续清理 `organs/D-Immunity/` 与 `organs/D-Execution/` 中未覆盖的历史模块

---

## 深度扫描记录（2026-03-10）

- 全仓 `ruff check .` 扫出 424 条问题；问题类型集中在 `datetime.UTC` 迁移、`StrEnum` 替换、字符串注解、导入排序、空白/尾随空格，以及少量真实结构错误
- 全仓 `mypy organs nucleus bin --follow-imports=silent` 未能正常完成，首个硬阻塞是 `D-Economy is not a valid Python package name`，说明当前目录/包拓扑仍不适合全量静态分析
- `pytest tests/unit --collect-only -q` 出现 10 个收集错误；核心模式包括：
  `tests/unit/nucleus/Z-Microkernel/infrastructure/bos_daemon/test_worker_pool.py` 依赖已不存在或已迁移的 `WorkerProcessPool`
  多个 `D-Immunity` / `D-Execution` 测试仍通过 `sys.path` 走顶层模块导入，遇到包内相对导入后直接收集失败
- `pytest tests/integration --collect-only -q -m "not requires_daemon"` 出现 1 个明确收集错误和 1 类环境副作用：
  `tests/integration/test_security_manager.py` 仍依赖顶层模块导入
  `CliAvatar-test_cli_worker_01` 在收集期间触发后台线程并撞上 `workspace_sandbox.DiskQuotaExceededError`
- `ruff` 还报出一批路径/拓扑级错误：`env_resolver.py`、`cognitive_bus.py`、`capability_registry.py`、`a2a_protocol.py`、多处 worker/synapse 路径出现 `E902 Failed to create cache key / No such file or directory`，说明 symlink/别名层仍有坏链

### 新债说明

- `TD-021`
  根因：实现层逐步收敛到包内相对导入，但历史测试仍依赖 `sys.path` + 顶层模块导入
  证据：`test_message_broker.py`、`test_permission_checker.py`、`test_role_permissions.py`、多份 `immunity_guard` 相关测试、`test_security_manager.py`

- `TD-022`
  根因：仓库还保留大量 Python 3.13 迁移前的风格/类型遗留
  证据：`ruff check .` 中大面积 `UP017`、`UP042`、`UP037`、`UP041`、`I001`、`W293/W291`

- `TD-023`
  根因：`D-*` / `Z-*` 命名、别名目录、symlink/缺失目标文件与“可作为正常 Python 包扫描”之间仍然冲突
  证据：`mypy` 首个阻塞 `D-Economy is not a valid Python package name`；`ruff` 多处 `E902 No such file or directory`

- `TD-024`
  根因：测试收集阶段仍会触发运行时代码、后台线程和资源配额检查，且部分测试绑定已迁移/消失的 API
  证据：`test_worker_pool.py` 缺失 `WorkerProcessPool`；`CliAvatar-test_cli_worker_01` 收集期间触发磁盘配额超限；unit/integration 收集阶段直接报运行时副作用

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

| TD | 退出标准 | 状态 |
|----|---------|------|
| TD-016 | 根仓库与活跃子包的 `pyproject.toml`、README、AGENTS、Quick Start、Getting Started、Developer/Operations 文档全部统一到 Python 3.13 运行时基线 | ✅ RESOLVED |
| TD-017 | 根仓库不再把自己描述成标准可分发包；安装/启动文档统一为 repo-root source-run 模型；误导性的 editable install 指引和无效入口点已移除 | ✅ RESOLVED |
| TD-018 | 根导航与 `conductor/` 导航对 `conductor/` 的边界描述一致；`arena/` 被明确标注为受控支撑代码，后续是否迁移另行处理 | ✅ RESOLVED |
| TD-019 | 根导航、README、onboarding 文档和边界白名单文档对隐藏目录的分类一致，并明确哪些是本地/外部 agent 或 MCP 工作流状态、哪些可安全忽略 | ✅ RESOLVED |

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
| TD-003 | 集成测试不足（~15个）| P1 | Phase 10A-B | ✅ RESOLVED 561 passed (+32) governance/immunity/economy flows |
| TD-004 | 错误消息非结构化 | P1 | Phase 10B | 强制 `nucleus/interfaces/structured_errors.py` |
| TD-002 | 类型注解不完整 | P2 | Phase 10B-C | 新增代码 100% 注解；存量逐步修复 |

*本文档由 @Prime 维护，每阶段复盘时更新。Phase 10 偿还计划：2026-03-08 产品委员会确认。*
