---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS 实施路线图

> 版本：v1.0 | 制定日期：2026-03-06
> 执行主体：AI Agents
> 节奏：里程碑制
> 突破口：执行管道优先

---

## 背景：当前缺口

经过系统性代码审查，约 **20-25% 的关键功能处于待实现/NotImplementedError 状态**，主要集中在：

- **执行总线下层**：Domain Bus、Z-Spore Archetype 接口层（4 个）、URI Router
- **安全可靠性**：AuditLedger 哈希链、Permission 缓存、Role State 持久化
- **分布式层**：D-Gateway 联邦路由为空目录、BOS-URI 跨节点解析缺失
- **自治进化层**：MEMRL 仅有框架无算法、L2-Law 治理仅有文档无执行管道

中间的路由/代谢层（SynapseRouter、CognitiveBus、HoloMemory）相对健康（70-100%）。

---

## 里程碑总览

```
M1 执行管道打通  →  M2 安全与可靠性  →  M3 分布式联邦  →  M4 自治进化
（解锁任务运行）    （加固现有功能）      （跨节点协作）      （自学习进化）
```

依赖关系：M2 依赖 M1 → M3 依赖 M1 → M4 依赖 M2 + M3

---

## Milestone 1：执行管道打通 ✅

**目标**：让 BOS 系统能够端到端执行一个任务（RoleExecutionEngine → SynapseRouter → Worker → Receipt）

### 工作项

#### M1-T1：实现 Domain Bus 6 个核心方法 ✅
- **文件**：`nucleus/Z-Microkernel/organs/domain/domain_bus.py`
- **方法**：`publish(async)`, `subscribe`, `request(async, timeout=30s)`, `unsubscribe`, `get_event_history`, `shutdown`
- **依赖**：同文件已定义的 Event / EventType / Subscription / Response 类型
- **策略**：publish 遍历订阅者并按 event_filter 过滤；request 用 asyncio.wait_for 超时控制

#### M1-T2：实现 Z-Spore 4 个 Archetype 接口 ✅
- **文件**：`nucleus/Z-Spore/archetypes/organs/`
  - `tool_dispatcher.py` → `invoke_tool()` / `audit_invocation()`（委托 D-Execution 已有实现）✅
  - `agent_orchestrator.py` → `decompose_task()` / `assign_worker()` / `track_session()` ✅
  - `uri_router.py` → 从 D-Execution 导入 `IURIRouter`，`URIRouterProxy` 委托 BosURIRouter ✅
  - `execution_coordinator.py` → `coordinate_phase()` / `rollback_execution()` ✅
- **原则**：Archetype 层是薄代理，不重复实现 D-Execution 中已有的逻辑

#### M1-T3：实现 CAPABILITY_MATCH 路由策略 ✅
- **文件**：`nucleus/Z-Microkernel/organs/synapse_router.py`，`_sort_by_strategy()` 方法
- **逻辑**：从 `envelope.payload["required_capabilities"]` 取要求，计算每个 candidate 的 `matched/required` 匹配率，按匹配率降序排列，过滤匹配率为 0 的候选

#### M1-T4：补全 AtomicStateManager 持久化 ✅
- **文件**：`organs/D-Execution/organs/atomic_state_manager.py:100`
- **策略**：优先用 `role_state_storage` SQLite 后端，无 backend 时 fallback 到已有内存实现

#### M1-T5：实现 D-Execution BosURIRouter 具体类 ✅
- **文件**：`organs/D-Execution/organs/uri_router.py`
- **实现**：`BosURIRouter(IURIRouter)`，正则解析 `bos://domain/resource/action`，fnmatch 静态路由表，SynapseRegistry 动态查找 fallback
- **扩展**：`CrossNodeURIRouter` 支持 `bos://node-{id}/...` 跨节点 URI（M3-T3 提前实现）

### M1 验收标准
- [x] `test_domain_bus.py` 覆盖 6 个方法，全部通过
- [x] `test_capability_match.py` 验证路由策略按匹配率正确排序
- [x] `test_uri_router.py` 端到端：`bos://agent/kiro-cli/start` 能解析到 worker
- [x] `test_synapse_integration.py` 仍保持 18 passed
- [x] Ruff lint: 0 errors

---

## Milestone 2：安全与可靠性加固 ✅

**目标**：加固现有功能，使系统在异常场景下可信

### 工作项

#### M2-T1：AuditLedger 哈希链完整性校验 ✅
- **文件**：`organs/D-Immunity/organs/audit_ledger.py`
- **实现**：`verify_integrity()` 加载全量日志条目，重算 SHA-256 哈希链，返回 `(bool, list[str] errors)`
- **前置**：写入时同步计算并存储 `chain_hash` 字段

#### M2-T2：Permission Guard 缓存 TTL ✅
- **文件**：`organs/D-Immunity/organs/permission_guard.py`
- **实现**：`_get_cached_permission()` 中添加 `TTL=300s` 过期检查（`time.monotonic()`）

#### M2-T3：Role Runtime State 持久化 ✅
- **文件**：`organs/D-Memory/organs/role_runtime_state.py`
- **实现**：`SQLiteRoleRuntimeStateStorage`（get/save/delete/get_version） + `RoleCheckpointStorage`（save_checkpoint/restore_from_checkpoint/list_checkpoints），基于 SQLite

#### M2-T4：BaseMembrane Security Gateway 动态发现 ✅
- **文件**：`nucleus/Z-Spore/init/base_membrane.py`
- **实现**：优先读 `BOS_SECURITY_GATEWAY` 环境变量，然后从 SynapseRegistry 按 `security.gateway` 能力动态发现

#### M2-T5：MetabolicWatchdog 自愈闭环 ✅
- **文件**：`nucleus/Z-Microkernel/organs/metabolic_watchdog.py`
- **实现**：`_freeze_agent()`（SynapseRegistry → QUARANTINE）+ `_write_postmortem()`（SQLite 死亡日志）

### M2 验收标准
- [x] 篡改 1 条审计日志后 `verify_integrity()` 返回 `(False, [error...])`
- [x] 过期权限不被缓存命中（TTL=300s，`time.monotonic()` 检查）
- [x] `save_checkpoint` → 重启 → `restore_from_checkpoint` 数据一致（SQLiteRoleRuntimeStateStorage）
- [x] EU 耗尽时 agent 被冻结 + postmortem 写入（`_freeze_agent` + `_write_postmortem`）
- [x] 全量测试不低于 M1 基线

---

## Milestone 3：分布式联邦 ✅

**目标**：实现真正的跨节点协作，让 EPOCH GAMMA「分布式群体意识」落地

### 工作项

#### M3-T1：D-Gateway FederationRouter ✅
- **文件**：`organs/D-Gateway/organs/federation_router.py`
- **实现**：`route_to_node(node_id, envelope) -> Receipt`（HTTP POST 转发）+ circuit-breaker 保护

#### M3-T2：RemoteSynapseProxy ✅
- **文件**：`organs/D-Gateway/organs/cross_node_synapse.py`
- **实现**：`RemoteSynapseProxy(ISynapseWorker)`，将远端节点 Worker 包装为本地可调用对象

#### M3-T3：URIRouter 跨节点解析扩展 ✅
- **文件**：`organs/D-Execution/organs/uri_router.py`（M1-T5 基础上扩展）
- **实现**：`CrossNodeURIRouter` 解析 `bos://node-{node_id}/domain/resource/action` → FederationRouter

#### M3-T4：UnifiedMemoryAPI ✅
- **文件**：`organs/D-Memory/organs/unified_memory_api.py`
- **实现**：`query(q, memory_types)` 并行查询 HoloMemory + FactGraph + NKS，融合返回 `QueryResult`

#### M3-T5：向量搜索 ANN 索引（部分完成）
- **文件**：`organs/D-Memory/organs/nks/semantic_search.py`
- **现状**：基础实现（零向量 fallback），需接入真实向量模型（sentence-transformers）
- **待做**：LanceDB IVF-PQ 替换 O(n) 暴力扫描，目标：10k 记录查询 < 50ms

### M3 验收标准
- [x] `bos://node-{id}/domain/resource/action` → CrossNodeURIRouter → FederationRouter 链路完整
- [x] `query()` 单次调用同时命中三个子系统
- [ ] 向量搜索性能：10k 记录 < 50ms（M3-T5 待完成）
- [x] 远端节点宕机时本地优雅降级（circuit-breaker）

---

## Milestone 4：自治进化 ✅

**目标**：让系统具备真正的自学习和自进化能力

### 工作项

#### M4-T1：L2-Law RFC 执行管道 ✅
- **文件**：`nucleus/Z-Core/L2-Law/rfc_pipeline.py`
- **实现**：`propose` / `vote` / `enforce` / `revoke` / `audit_trail`
- **集成**：在 `AgentDaemonBase.accept()` 中注入 RFC 约束校验钩子

#### M4-T2：MEMRL 强化学习核心 ✅
- **文件**：`organs/D-Genesis/organs/memrl/memrl_engine.py`
- **实现**：Q-Learning（Q 表 + replay buffer）+ `observe` / `learn(batch)` / `select_action(ε-greedy)` / `reward_from_receipt`

#### M4-T3：GeneStitcher 基因缝合 ✅
- **文件**：`nucleus/Z-Spore/gene_stitcher.py`
- **实现**：将 Q 表高价值策略转化为 Archetype 配置更新提案（需通过 RFC 批准才能生效）

#### M4-T4：Arena 评估框架 ✅
- **文件**：`conductor/arena/arena.py`
- **实现**：`run_benchmark()` + `score()`（智能密度 = 准确率 × 效率 × EU 经济性 × 自主性）+ `replay_bug()`

### M4 验收标准
- [x] RFC 提案 → 投票 → 执行 → 审计完整流程（rfc_pipeline.py 已实现完整管道）
- [x] MEMRL Q-Learning 核心逻辑（observe/learn/select_action/reward_from_receipt）
- [x] GeneStitcher 生成合法 Archetype 变更提案
- [x] Arena `run_benchmark()` + `score()` 智能密度评分

---

## 技术约束

| 约束 | 说明 |
|------|------|
| **接口冻结** | `nucleus/interfaces/` 符号不得修改或删除 |
| **测试不回退** | 每个 Milestone 后全量测试不得低于前一基线（当前：1258 passed） |
| **Ruff 零错** | 每次提交前运行 `python3 -m ruff check . --fix --unsafe-fixes` |
| **提交格式** | `type(scope): summary\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>` |
| **D-Memory 兼容** | sentence-transformers 是可选依赖，实现须保留 CPU fallback |
| **Archetype 原则** | Z-Spore Archetype 层是薄代理，不重复实现 D-Execution 已有逻辑 |

---

## 工作项总览

| ID | 里程碑 | 标题 | 依赖 |
|----|--------|------|------|
| M1-T1 | M1 | Domain Bus 6 个核心方法 | — |
| M1-T2a | M1 | IToolDispatcher Archetype | — |
| M1-T2b | M1 | IAgentOrchestrator Archetype | — |
| M1-T2c | M1 | IURIRouter Archetype | M1-T5 |
| M1-T2d | M1 | IExecutionCoordinator Archetype | M1-T4 |
| M1-T3 | M1 | CAPABILITY_MATCH 路由策略 | — |
| M1-T4 | M1 | AtomicStateManager 持久化 | — |
| M1-T5 | M1 | BosURIRouter 具体实现 | — |
| M2-T1 | M2 | AuditLedger 哈希链校验 | M1-T1 |
| M2-T2 | M2 | Permission Guard TTL | — |
| M2-T3 | M2 | Role Runtime State 持久化 | M1-T4 |
| M2-T4 | M2 | BaseMembrane Gateway 发现 | — |
| M2-T5 | M2 | MetabolicWatchdog 自愈 | M1-T1 |
| M3-T1 | M3 | FederationRouter | — |
| M3-T2 | M3 | RemoteSynapseProxy | M3-T1 |
| M3-T3 | M3 | URIRouter 跨节点扩展 | M1-T5, M3-T1 |
| M3-T4 | M3 | UnifiedMemoryAPI | — |
| M3-T5 | M3 | LanceDB ANN 索引 | M3-T4 |
| M4-T1 | M4 | RFC 执行管道 | M2-T1 |
| M4-T2 | M4 | MEMRL 强化学习 | — |
| M4-T3 | M4 | GeneStitcher | M4-T2 |
| M4-T4 | M4 | Arena 评估框架 | M3-T4 |
