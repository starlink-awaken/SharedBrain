---
Type: RootNavigator
Layer: L0
Domain: shared-brain-bos
Status: ACTIVE
Updated: 2026-04-29
Authority: 1
Compiled-From: []
Keywords: [routing, navigation, setup, test, lint, git, ports, symlinks, entry-point]
---
# SharedBrain B-OS — Global Agent Entry Point

Root navigation only. Detailed rules live in each directory's `AGENTS.md` and `docs/`.

## ⚡ Where to go

| Task | Path |
|------|------|
| **🤖 AI Agent Entry** | **`docs/archive/root_cleanup_20260428/AGENTS/`** ← **Start here if you're an AI Agent** |
| Core routing / law rules | `nucleus/` |
| Business logic / workers | `organs/` |
| Governance / workflow | `organs/D-Governance/` |
| Daemon lifecycle / API | `nucleus/Z-Microkernel/infrastructure/bos_daemon/` |
| CLI / dev tools | `bin/` |
| Workflow recipes | `workflows/` |
| Tests | `tests/` |
| Roles | `config/roles/` |
| Plugins | `config/plugins/` |
| MCP Server | `organs/D-Gateway/mcp_server/` |
| Unified product architecture / core journeys | `docs/00-overview/product-architecture-overview.md` |
| Runtime core vs growth surfaces | `docs/00-overview/runtime-core-vs-growth-surfaces.md` |
| Architecture deep-dive | `docs/20-architecture/` |
| System constitution | `docs/archive/root_cleanup_20260428/SOUL.md` |
| **🆕 Phase 4 Components** | |
| LLM Assistant | `organs/D-Logos/organs/llm_intelligent_assistant.py` |
| Quantum-Safe Crypto | `organs/D-Immunity/organs/quantum_safe_crypto.py` |
| XAI Framework | `organs/D-Governance/organs/xai_framework.py` |
| Self-Healing Engine | `organs/D-Genesis/organs/self_healing_engine.py` |
| Edge Computing | `organs/D-Gateway/organs/edge_computing.py` |
| Federated Learning | `organs/D-Governance/organs/federated_learning.py` |
| Privacy Vault | `organs/D-Immunity/organs/privacy_vault.py` |
| Ethical AI Governance | `organs/D-Governance/organs/ethical_governance.py` |
| Phase 4 Documentation | `docs/phase4_99percent_iteration/` |
| **🆕 Digital Twin 9.5+ Improvements** | |
| UnifiedMetricsFacade | `organs/D-Monitoring/organs/unified_metrics_facade.py` |
| D-Logos Event Bus | `nucleus/Z-Microkernel/organs/event_bus.py` (DOC_BEFORE_UPDATE, DOC_AFTER_UPDATE) |
| TRK-033 AST Evolution | `organs/D-Genesis/organs/evolution_loop.py` |
| SyncEventBus Future | `organs/D_Harvest/integration/sync_event_bus.py` |
| Extension Market Phase 3 | `organs/D-Gateway/organs/extension_market_client.py` |

## 🗺️ 位置与职责

根 `AGENTS.md` 只负责顶层导航、边界、端口、硬规则和统一验证入口。

## 📁 路由表

- `nucleus/`: 路由、微内核、协议、法律层入口
- `organs/D-Economy/`: 能量代谢与资源管理
- `organs/D-Excretion/`: 代谢清理与垃圾回收
- `organs/D-Execution/`: 任务执行与 Agent 编排
- `organs/D-Gateway/`: P2P 通信与联邦网关
- `organs/D-Genesis/`: 系统自举与演化萌发
- `organs/D-Governance/`: 角色治理与策略审批
- `organs/D-Harvest/`: 知识采集与数据源管理
- `organs/D-Immunity/`: 安全审计与威胁防护
- `organs/D-KnowledgeIntegration/`: 语义搜索与 FactGraph
- `organs/D-Logos/`: 文档治理与元验证
- `organs/D-Memory/`: 知识沉淀与语义索引
- `organs/D-Monitoring/`: 拓扑监控与指标告警
- `bin/`: CLI 与运维入口
- `workflows/`: 用户级可组合管道与场景 recipe；不得承载核心 organ 状态所有权
- `config/`: 角色、插件与静态配置
- `tests/`: 单测、集成、回归
- `docs/`: 设计、运维、ADR、技术债

## 🧭 Top-level boundary classes

- Core runtime: `nucleus/`, `organs/`, `bin/`, `workflows/`, `config/`, `data/`, `tests/`, `docs/deployment/`, `docs/archive/legacy_20260428/demos/`
- Governance/docs: `docs/`, `docs/archive/root_cleanup_20260428/SOUL.md`, `AGENTS.md`, `README.md`, `conductor/`
- Local agent state: `.agent/`, `.claude/`, `.gemini/`, `.kiro/`, `.omc/`, `.serena/`, `.sisyphus/`, `.plan/`
- Ephemeral machine-local: `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `.hypothesis/`, `analysis/analysis/logs/`, `tmp*/`, `__pycache__/`

Rules:
- Do not add product/runtime code under local agent state.
- Treat hidden tool dirs as workstation/tool integration assets unless docs say otherwise.
- References to those dirs are workflow context, not canonical runtime modules.

## 🗺️ Layer dependency

```text
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
  (business)     (routing)              (law)            (genome)
```

No reverse imports.

## ✍️ 操作规范

- 修改前先读目标目录下的 `AGENTS.md`
- 新 `.py` 文件必须带 YAML frontmatter
- 跨域能力优先走 `bos://`，不要直接跨域 import
- 保持改动最小；不要删除架构 symlink

## 🚫 Zero-tolerance rules

1. No symlink deletion: `organs/D_*` and `nucleus/Z_*` are architecture.
2. No reverse imports across the layer arrow.
3. No raw Organ usage: inherit `BaseMembrane`.
4. No hardcoded paths: use `bos://` or relative paths.
5. No direct Z-Core edits without RFC + `@Prime`.
6. No skipping tests before commit.
7. No missing YAML frontmatter on new `.py` files.

## 🔒 Reserved ports & symlinks

- `BOS_API_PORT=7420`
- `BOS_HEALTH_PORT=8080`
- `BOS_MCP_SSE_PORT=7421`
- Symlinks: `organs/D_*→D-*`, `nucleus/Z_Core→Z-Core`, `nucleus/Z_Microkernel→Z-Microkernel`, `nucleus/Z_Spore→Z-Spore`

## ⚡ Mandatory commands

```bash
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
./bin/bos pulse --limit 10  # RFC-001: 实时监控系统脉冲流
git -c core.hooksPath=/dev/null commit -m "type: message
```

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

## 📋 Import & test conventions

- `P-2-01`: root unit tests use `test_m<N>_<feature>.py`.
- `P-2-02`: import organs via underscore alias, e.g. `from organs.D_Gateway.organs.node_identity import ...`; never `sys.path.insert` + hyphen-dir imports.
- `P-3-01`: read API `__init__` signatures before writing integration tests.
- `P-3-02`: new integration tests use `test_m<milestone>_` prefix.
- `P-4-01`: cross-domain calls use `await self.call_uri("bos://domain/resource/action", {...})`.
- `P-4-02`: `BaseMembrane` pattern is mandatory for organs.
- `P-4-03`: Python `>=3.13`; use `bun` for JS/TS assets.
- `P-5-01`: federation router tests use `test_m4_` prefix.
- `P-5-02`: plugin sandbox `memory_limit_mb` is annotation-only.
- `P-5-03`: `data/db/core/` auto-creates on first `FederationLedger` init.
- `P-9-01`: governance/workflow code lives in `organs.D_Governance.organs.*`.
- `P-9-02`: built-in roles live in `config/roles/`; plugins in `config/plugins/examples/`.
- `P-9-03`: no new root runtime domains.
- `P-10-01`: long-running agent tasks should use `D-Memory-Sifter`.
- `P-10-02`: store significant milestones with `bos://D-Memory/store`.
- `P-11-01`: E2E full-chain tests in `tests/integration/test_e2e_fullchain_scenarios.py`.
- `P-11-02`: CLI journey tests in `tests/integration/test_cli_journey.py`.
- `P-11-03`: unified demo runner at `docs/archive/legacy_20260428/demos/run_all_demos.py`.
- `P-12-01`: workflow recipes live in `workflows/`; `scripts/` should remain CLI/dev-tool or compatibility entrypoints.

## 🔗 依赖关系

- 依赖于：`docs/archive/root_cleanup_20260428/SOUL.md`、`docs/`、各目录 `AGENTS.md`
- 被依赖于：CLI、daemon、tests、conductor、外部 agent workflow
- 对外接口：顶层目录边界、层级箭头、端口与验证命令

## ✅ 验证与测试

- 提交前必跑：
  - `python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `ruff check . 2>&1 | grep -v E902`
  - `python3 bin/metadata_audit.py --strict`
- 文档校验：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate AGENTS.md`

## 📚 文档位置

- Quick start: `QUICKSTART.md`
- Unified product architecture / core journeys: `docs/00-overview/product-architecture-overview.md`
- Runtime boundary companion: `docs/00-overview/runtime-core-vs-growth-surfaces.md`
- Architecture deep dive: `docs/20-architecture/`, `docs/50-reference/53-architecture-simplified.md`
- User guides: `docs/01-users/`
- Operations: `docs/03-operations/README.md`
- API reference: `docs/60-api/`
- ADR decisions: `docs/90-internal/governance/adr/`
- Tech debt: `docs/25-implementation/milestones/tech-debt-tracker.md`

## 🔄 How to update this file
## 🔄 如何更新本文件

- 保持为根导航页；细节放到子目录 `AGENTS.md`
- 顶层目录、端口或边界变化时同步更新 `Updated:`
- 每次修改后运行 `context_compiler --validate`

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **SharedBrain** (139171 symbols, 228983 relationships, 300 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> If any GitNexus tool warns the index is stale, run `npx gitnexus analyze` in terminal first.

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `gitnexus_impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `gitnexus_detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `gitnexus_query({query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `gitnexus_context({name: "symbolName"})`.

## Never Do

- NEVER edit a function, class, or method without first running `gitnexus_impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `gitnexus_rename` which understands the call graph.
- NEVER commit changes without running `gitnexus_detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/SharedBrain/context` | Codebase overview, check index freshness |
| `gitnexus://repo/SharedBrain/clusters` | All functional areas |
| `gitnexus://repo/SharedBrain/processes` | All execution flows |
| `gitnexus://repo/SharedBrain/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
