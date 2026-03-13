---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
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
## 里程碑总览

```
M1 执行管道打通  →  M2 安全与可靠性  →  M3 分布式联邦  →  M4 自治进化
（解锁任务运行）    （加固现有功能）      （跨节点协作）      （自学习进化）
```

依赖关系：M2 依赖 M1 → M3 依赖 M1 → M4 依赖 M2 + M3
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
