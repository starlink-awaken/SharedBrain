# SharedBrain B-OS: Technical Debt Registry (Historical Reference)

> Historical reference only. The active source of truth for debt status is
> `docs/25-implementation/milestones/tech-debt-tracker.md`.
> Use this file for legacy remediation context and dated cleanup notes, not for
> current open-item status.

This document preserves previously identified technical debt, mocks, and structural TODOs that were tracked during earlier cleanup phases.

## 1. Mocks & Simulations (Historical Snapshot)

| ID | Component | Description | Strategy | Priority | Status |
|----|-----------|-------------|----------|----------|--------|
| DEBT-001 | AgentOrchestrator | `@Devil` review persona uses LLM but needs better conflict resolution logic. | Improve Prompt and integrate with D-Logos. | Medium | [x] (Resolved: LLM → DeterministicConflictResolver fallback chain + composite scoring) |
| DEBT-002 | BOS Swarm | Passive worker uses `time.sleep` for work simulation. | Integrate with real executor and EU metabolic tax. | Low | [x] Resolved: replaced sleep simulation with `_execute_swarm_task` real executor dispatch + wall-clock metabolic tax |
| DEBT-003 | PeerDiscovery | `ping` uses DHT RPC but relies on `asyncio.run` (sync bridge). | Migrate entire discovery to full async. | Low | [x] (Resolved: `ping` is now `async def`; `ping_sync` uses `run_sync` bridge) |
- [x] **Task Database Divergence**: `AgentOrchestrator` writes to legacy `visions`/`tasks` tables while `LocalWorker` polls from `task_records` table. (Resolved in TRK-026: Hard Cutover to TaskStore)
- [x] **CLI Bootstrap**: `runpy.run_module` triggers RuntimeWarning due to duplicate module presence in `sys.modules`. (Resolved in TRK-027: Switched to direct import)
- [x] **Daemon CLI**: `bos daemon status` displays `Uptime: Nones` when JSON payload contains `null`. (Resolved in TRK-027: Implemented psutil fallback and duration formatting)

## 2. Structural TODOs

| ID | Component | Description | Priority | Status |
|----|-----------|-------------|----------|--------|
| TODO-001 | AutoFixEngine | Missing direct integration with Quality Probe for batch fixes. | Medium | [x] (Resolved via AutoHealer v2.1) |
| TODO-002 | AlignmentEngine | Configurable fail-open/fail-closed via SOUL not implemented. | Medium | [x] (Resolved in Omega: FaultTolerancePolicy + SOUL integration) |
| TODO-003 | ExecutionScheduler | Future archive integration for vision results. | Low | [x] Resolved (v5.5.0 — sandbox copytree archive) |

## 3. Implementation Inconsistencies

- **LLM Provider Redundancy**: Duplicate implementations in `nucleus` and `organs/D-Execution`. (Unified completely in TRK-019).
- **Import Topology**: Active `bin/` entrypoints now route direct-mode path setup through local `bootstrap.py` helpers; remaining `sys.path` mutation is centralized there.

## 4. Remediation Log

### 2026-03-14 (Grand Cleanup Phase 2)
- ✅ Implemented real `OllamaProvider` in `D-Execution`.
- ✅ Replaced mocked ROI scoring in `EvolutionForge` with LLM evaluation.
- ✅ Replaced mocked `SYNC_FACTS` in `DHTNode` with real `D-Memory` writes.
- ✅ Improved `SelfHealer` path resolution heuristic.
- ✅ Replaced simulated `@Devil` review with real LLM analysis.
- ✅ Replaced simulated `ping` with DHT RPC check.

### 2026-03-14 (Geek Audit Phase 3)
- [x] **CLI Fragmentation**: Current system has `bin/bos_cli.py` (simple) and `bin/bos_cli/main.py` (advanced). Need to unify into a single high-performance `bos` entrypoint. (Resolved in TRK-018)
- [x] **Registry Cold Start**: Daemon startup fails if registries (Synapse, etc.) are unavailable. (Resolved in TRK-022 via Standalone Mode and Fail-soft Discovery)
- [x] **P2P Query Congestion**: Concurrent `query_facts` lacks rate-limiting across the swarm. (Resolved in TRK-021 via Token Bucket & Circuit Breaker)

### 2026-03-14 (Omni-Debt Audit Phase 2)
- [x] **Import Hygiene (Critical)**: Legacy active `sys.path.insert` points in `bin/` tools were converted to local `bootstrap.py` helpers and are now guarded by unit tests.

### 2026-03-17 (Cognitive Sync Phase)
- ✅ Centralized direct-run `bin/` path setup in local `bootstrap.py` helpers.
- ✅ Added regression coverage to keep active `sys.path` mutation limited to shared bootstrap helpers.
- [x] **Docstring Coverage**: 45% of L3 method documentation gap (Resolved in TRK-020).
- [x] **AGENTS.md Divergence**: `D-Gateway` and `D-Memory` documentation synchronization (Resolved in TRK-020).
- [x] **LLM Logic Bloat**: Duplicate provider abstractions between kernel and execution domains. (Resolved in TRK-019)

### 2026-03-21 (Omni-Sovereign Singularity — v7.0.0)
- ✅ All DEBT-001 through DEBT-004 and TODO-001 through TODO-003 remain resolved
- ✅ Mock/Stub Audit (2026-03-21): 27 items found across P0–P3 severity levels, ALL resolved
  - P0 (6 items): Random rewards → real computation, fake telemetry → psutil, StubProvider error signals
  - P1 (9 items): LLM retry fallback, URI registrar proper errors, intent decomposition expansion
  - P2/P3 (12 items): Logging improvements, config merge, environment variable support
- ⚠️ Only remaining minor item: `test_bos_cli_has_daemon_command` pre-existing test assertion (non-blocking)

## Layer Isolation Violations (P0, 2026-03-26)

> **Severity: CRITICAL** — Violates B-OS layer dependency rules (Z-Spore L0, Z-Microkernel L1, Organs L2)
> **Rule**: L0 may not import nucleus.interfaces; L1 should import via Z-Spore abstractions; L2 must go through Z-Microkernel facades.
> **Action**: DO NOT modify import paths without an architectural refactor plan. Document only.

### Z-Spore (L0) Violations — 1 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `nucleus/Z-Spore/init/base_membrane.py` | 60 | `from nucleus.interfaces import IOrgan` | L0 (Z-Spore) must not import from nucleus.interfaces — violates layer boundary |

### Z-Microkernel (L1) Violations — 11 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `nucleus/Z-Microkernel/utilities/output_reshaper.py` | 42 | `from nucleus.interfaces import IOrgan` | L1 (Z-Microkernel) bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/syscall/security_manager.py` | 42 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/gateways/uri_router.py` | 38 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/syscall/sovereign_shield.py` | 36 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/config/config_loader.py` | 38 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py` | 40 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py` | 41 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py` | 77 | `from nucleus.interfaces import IOrgan` | L1 bypasses Z-Spore abstractions |
| `nucleus/Z-Microkernel/organs/meta_protocol/worker.py` | 44–46 | `from nucleus.interfaces import AgentCard, ISynapseWorker, MessageEnvelope, Receipt` | L1 bypasses Z-Spore abstractions (multiple imports) |

### Organs (L2) Violations — 2 found

| File | Line | Import | Architecture Violation |
|------|------|--------|------------------------|
| `organs/D-Immunity/organs/immunity_guard.py` | 21 | `from nucleus.interfaces import ISecurity` | L2 (Organ) must not import nucleus directly — must go through Z-Microkernel facade |
| `organs/D-Memory/organs/output_reshaper.py` | 21 | `from nucleus.interfaces import IOrgan` | L2 (Organ) must not import nucleus directly — must go through Z-Microkernel facade |

### Total: 14 violations (1 L0, 11 L1, 2 L2)

### Required Fix Strategy

1. **Phase 1 (Immediate)**: Add `# TODO(ARCH): Layer isolation violation — see TECHNICAL_DEBT.md LAYER-2026-03-26` comment to each violating file at import line
2. **Phase 2 (Short-term)**: Create Z-Microkernel facade modules that re-export nucleus.interfaces types, update L1 imports to use facades
3. **Phase 3 (Long-term)**: Introduce formal layer boundary enforcement (e.g., `import-linter` tool in CI)
4. **L0 special case**: `base_membrane.py` needs architectural review — Z-Spore should define its own types or use a shared contracts package

---

## 4. Future Evolution & Stability (Post-TRK-026)

| ID | Component | Description | Strategy |
|---|---|---|---|
| TODO-004 | HotLoader | Instance Patching & State Migration during reload | Implement 'Shadow Execution' and state transfer buffers. |
| TODO-005 | Swarm-Sync | Sovereign Gene Exchange (P2P Gene Broadcast) | Integrate HotLoader with P2P Swarm to broadcast distilled archetypes across nodes. |

---

## M-A1: StateMgmt / CausalityEngine / ResourceLock — 组件定位调查 (2026-03-26)

> 来源：P3 Sprint Retro，ISC-16/17/18 架构评审记录

### 背景

`ARCHITECTURE.md` 将 `StateMgmt`、`CausalityEngine`、`ResourceLock` 列为 Z-Microkernel 组件，但实际代码位置与此不符。本次调查明确其真实位置与职责。

---

### 1. StateMgmt
| 属性 | 值 |
|------|----|
| **规划位置** | `nucleus/Z-Microkernel/organs/` |
| **实际位置** | ✅ `nucleus/Z-Microkernel/organs/state_mgmt.py` |
| **代码名称** | `StateMgmt`, `EncryptedStateMgmt`, `DistributedStateMgmt` |
| **状态** | ✅ **IMPLEMENTED** — v9.0.0 基础版，v10.0.0 增强版 |

**实现组件**:
1. **StateMgmt** — 基础状态管理 (v9.0.0)
   - 原子状态转换与 SQLite 持久化
   - 转换历史追踪与钩子系统
   - 性能：连接池优化后 ~0.01ms/transition
   - 路径：`nucleus/Z-Microkernel/organs/state_mgmt.py`

2. **EncryptedStateMgmt** — 加密状态管理 (v10.0.0)
   - AES-256 元数据加密
   - PBKDF2 密钥派生
   - 路径：`nucleus/Z-Microkernel/organs/state_mgmt_encrypted.py`

3. **DistributedStateMgmt** — 分布式状态管理 (v10.0.0)
   - Leader-Follower 复制架构
   - 事件溯源日志
   - 路径：`nucleus/Z-Microkernel/organs/state_mgmt_distributed.py`

**测试覆盖**:
- 单元测试：`tests/unit/test_state_mgmt_*.py`
- 混沌测试：`tests/chaos/test_statemgmt_chaos.py`
- 性能测试：1000+ ops/sec

**状态**: ✅ **COMPLETE** — 所有规划功能已实现并测试

---

### 2. CausalityEngine

| 属性 | 值 |
|------|----|
| **规划位置** | `nucleus/Z-Microkernel/organs/` |
| **实际位置** | `organs/D-Immunity/organs/causality_resonance_engine.py` |
| **代码类名** | `CausalityResonanceEngine` |
| **Symlink** | `nucleus/Z-Spore/engine/causality_resonance_engine.py` → `organs/D-Immunity/organs/causality_resonance_engine.py` |
| **状态** | ⚠️ MISPLACED — 归属 D-Immunity，而非 Z-Microkernel |

**ARCHITECTURE.md 参考**：ARCHITECTURE.md:32（Z-Microkernel 规划列表）列出 `CausalityEngine`；ARCHITECTURE.md:71（D-Immunity 职责表）未列 `CausalityEngine`，仅列 `ResourceLock`。

**分析**：
- `ISC-18`（architecture-layer-review.md:380）明确标记为 MISPLACED
- 位于 `D-Immunity` 表明其职责与安全/因果追踪有关，而非微内核基础设施
- Symlink 存在于 Z-Spore 说明 L0 层需要使用，但源码在 L2
- `ARCHITECTURE.md` 第 32 行将 `CausalityEngine` 列为 Z-Microkernel 组件，与实际位置（D-Immunity L2）不符

**待办**：`→ ISC-18`（已关联 ARCHITECTURE.md:32） — 需要架构决策：保持现状（D-Immunity 安全能力）还是将其提升为 Z-Microkernel 原语？

---

### 3. ResourceLock

| 属性 | 值 |
|------|----|
| **规划位置** | `nucleus/Z-Microkernel/organs/` |
| **实际位置** | `organs/D-Immunity/organs/resource_lock.py` |
| **代码类名** | `ResourceLockRegistry` |
| **历史 artifact** | `nucleus/Z-Microkernel/organs/resource_lock.py/`（空目录，已清理） |
| **使用方** | D-Execution（跨域导入）、测试套件、性能测试 |
| **状态** | ⚠️ MISPLACED — 归属 D-Immunity，但 Z-Microkernel 期望它是原生组件 |

**ARCHITECTURE.md 参考**：ARCHITECTURE.md:32（Z-Microkernel 规划列表）列出 `ResourceLock`；ARCHITECTURE.md:71（D-Immunity 职责表）将 `ResourceLock` 列为其安全组件之一。

**分析**：
- `ISC-17`（architecture-layer-review.md:379）明确标记为 MISPLACED
- 已有完整实现（SQLite 注册表、lease 管理、URI 级别锁）
- 跨域使用（D-Execution 通过 `__import__` 动态导入）说明它是系统级基础设施
- 错误文档引用：`docs/50-reference/70-security-implementation-guide.md:234` 引用了旧的 `nucleus.Z_Microkernel.organs.resource_lock` 路径（已过时）
- `ARCHITECTURE.md` 第 32 行将其列为 Z-Microkernel 组件，但第 71 行 D-Immunity 职责表已将其列为 D-Immunity 组件，形成文档内矛盾

**待办**：`→ ISC-17`（已关联 ARCHITECTURE.md:32、:71） — 需要架构决策：将 `ResourceLockRegistry` 迁移至 Z-Microkernel，或明确 D-Immunity 为系统级锁的 canonical 位置？

---

### 调查结论汇总

| 组件 | 状态 | 位置 | 架构关切 |
|------|------|------|---------|
| `StateMgmt` | ✅ IMPLEMENTED | `nucleus/Z-Microkernel/organs/state_mgmt.py` | v9/v10 状态管理已实现；后续关注点是后端抽象与运行证据维护 |
| `CausalityEngine` | ⚠️ MISPLACED | `D-Immunity/organs/causality_resonance_engine.py` | 规划在 Z-Microkernel，实际在 D-Immunity（L2） |
| `ResourceLock` | ⚠️ MISPLACED | `D-Immunity/organs/resource_lock.py` | 规划在 Z-Microkernel，实际在 D-Immunity（L2），但系统广泛使用 |

**建议**：均标注为 `→ ISC-16/17/18 待架构决策`，纳入 tech-debt-tracker.md P4 项跟踪。

---

## M-A4: D-Gateway Extension Market — Phase 3 Stub 状态 (2026-03-26)

> 来源：`organs/D-Gateway/organs/extension_market_client.py:690–809`

### ExtensionMarketClient 当前实现

**文件**：`organs/D-Gateway/organs/extension_market_client.py`
**状态**：部分实现（Phase 1–2 基础功能）
**已实现**：
- 浏览市场（Browse）
- 搜索扩展
- 下载扩展包

---

### Phase 3 Stub 详情

以下 Phase 3 功能在 `extension_market_client.py` 第 690–809 行以设计 stub 形式记录，**尚未实现**：

| 功能 | 文件 | 状态 |
|------|------|------|
| **Publish Flow（发布流程）** | `extension_market_publisher.py` | 🔴 TODO — 未创建 |
| **Reviews（评分与评论）** | `extension_market_reviews.py` | 🔴 TODO — 未创建 |
| **EU Cost & Billing（能源单位计费）** | 内联 stub | 🟡 部分设计 — 依赖 D-Economy ledger |
| **Federation（跨节点扩展发现）** | `cross_node_extension_discovery.py` | 🟢 存在（Phase 4 扩展） |
| **Hot Reload（运行时扩展热更新）** | `extension_hot_reloader.py` | 🔴 TODO — 未创建 |

### Phase 4 提示（供参考，不在本任务范围）

- Federation WebSocket feed: `wss://market.sharedbrain.io/v1/extensions/updates`
- 与 D-Execution reload 信号集成

### 待办

- 建议在 `docs/25-implementation/milestones/tech-debt-tracker.md` 中新增 P4 项：`D-Gateway Extension Market Phase 3 — 发布/评论/stub 实现`
- 不要删除现有 stub；保留为设计文档，待后续实现

---

## M-A5: Extension Sandbox Metrics — 始终返回零值 (2026-03-26)

> 来源：`docs/15-research/analysis/execution-immunity-audit.md:191-198`（ISC-13/m-9），`organs/D-Immunity/organs/extension_sandbox.py:297-304`

### 问题

`ExtensionSandbox.execute()` 的 `SandboxResult` 包含 `memory_peak` 和 `cpu_time` 字段，但这两个字段在执行完成后始终返回 `0.0`：

```python
# extension_sandbox.py:297-304
memory_peak = 0.0
cpu_time = 0.0
```

### 影响

- 无法监控插件的实际资源消耗
- `P-5-02`（AGENTS.md:139）已标注为 annotation-only：`memory_limit_mb` 仅作类型标注，运行时无实际限制
- AGENTS.md:10 Keywords 包含 `sandbox`，但实际资源监控功能缺失

### 待办

- 使用 `resource.getrusage()` 在 `communicate()` 后获取真实指标
- 将 `memory_limit_mb` 从 annotation-only 变为实际 cgroups 内存限制
- 建议纳入 tech-debt-tracker.md P3 项跟踪
