---
Type: Architecture
Status: ACTIVE
Layer: L2
Authority: docs/AGENTS.md
Created: 2026-03-08
Version: 1.0.0
Phase: 10
Summary: Phase 10 架构方案 — 新增协调层组件：Possession 2.0、感知决策桥、项目管理闭环、ADR持久化、SLO管道
Tags:
  - phase-10
  - architecture
  - integration-patterns
  - new-modules
---

# Phase 10 架构方案：流程闭环协调层

> Phase 10 不增加新域，而是在现有域之上增加**协调层（Orchestration Tier）**组件，将已有的基础设施连接成完整的业务流程。

---

## 架构原则（Phase 10 限定）

1. **Zero New Domains** — 所有新文件进入现有域（D-Governance、D-Memory、D-Monitoring、Z-Microkernel）
2. **BOS-URI First** — 跨域调用强制使用 `bos://domain/resource/action`，不再扩散直接 import
3. **Coordination over Construction** — 协调层连接现有基础设施，不重写已有组件
4. **Testability Gate** — 每个新组件需 ≥1 个集成测试（`tests/integration/`）

---

## 新增组件一览

```
nucleus/
└── Z-Microkernel/
    └── orchestrator/
        └── possession_orchestrator.py  ← WS-POSS (Phase 10B)

organs/
├── D-Governance/
│   └── organs/
│       ├── adr_storage.py              ← WS-GOV  (Phase 10A)
│       ├── perception_decision_bridge.py ← WS-BRIDGE (Phase 10B)
│       └── project_loop_orchestrator.py  ← WS-LOOP  (Phase 10B)
├── D-Memory/
│   └── organs/
│       └── harvest_scheduler.py        ← WS-HARVEST (Phase 10B)
└── D-Monitoring/
    └── organs/
        └── slo_pipeline.py             ← WS-OBS  (Phase 10A)

bin/
└── devtools/
    ├── ci_gate.sh                      ← WS-CI   (Phase 10A)
    └── bos_uri_auditor.py              ← WS-BOS  (Phase 10A)
```

---

## 组件详细设计

### 1. `adr_storage.py` — ADR SQLite 持久化（Phase 10A）

**位置**：`organs/D-Governance/organs/adr_storage.py`  
**Authority**：4（D-Governance 域）  
**解决问题**：现有 `ADRRecord` 完全内存存储，重启后丢失历史决策记录

```python
class SQLiteADRStorage:
    """ADR 的 SQLite 持久化后端，实现 IADRStorage 接口"""
    
    CREATE_SQL = """
    CREATE TABLE IF NOT EXISTS adrs (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        status TEXT NOT NULL,  -- DRAFT|REVIEW|DECIDED|SUPERSEDED
        context TEXT,
        decision TEXT,
        consequences TEXT,
        author TEXT,
        created_at TEXT,
        updated_at TEXT
    )"""
    
    def create(self, adr: ADRRecord) -> str: ...
    def get(self, adr_id: str) -> ADRRecord | None: ...
    def list(self, status: str | None = None) -> list[ADRRecord]: ...
    def transition(self, adr_id: str, new_status: str) -> bool: ...
```

**数据库路径**：`data/db/governance/adrs.db`  
**CLI**：`bos committee adr list|show|create|transition`

---

### 2. `slo_pipeline.py` — SLO 数据通道（Phase 10A）

**位置**：`organs/D-Monitoring/organs/slo_pipeline.py`  
**解决问题**：`SLODashboard.record()` 已存在但无调用点（TD-015）

**注入点**（AOP 方式，不修改 SLODashboard 内部）：
```python
# nucleus/Z-Microkernel/organs/uri_router.py
# 在 route() 方法的 finally 块中增加：
await SLOPipeline.instance().record(
    endpoint=uri,
    latency_ms=elapsed,
    success=not error,
)
```

**快照调度**：`SLOSnapshotJob` 每 5 分钟将内存指标持久化到 `data/db/monitoring/slo.db`

```python
@dataclass
class SLOSnapshot:
    timestamp: str
    endpoint: str
    p50_ms: float
    p95_ms: float
    p99_ms: float
    success_rate: float
    sample_count: int
```

---

### 3. `possession_orchestrator.py` — Possession 2.0（Phase 10B）

**位置**：`nucleus/Z-Microkernel/orchestrator/possession_orchestrator.py`  
**Authority**：3（Z-Microkernel 运行时层）  
**解决问题**：附身激活时缺乏自动生命周期管理（记忆注入、EU 监控、邮箱注册）

**激活序列**：
```
bos possess --role <role_id>
  │
  ├─① RoleRegistry.get_role(role_id)          # 验证角色存在
  ├─② D-Memory.HoloMemory.recall(role_id)     # 加载角色记忆切片
  │    └── 近30天相关记忆 top-20 chunk
  ├─③ D-Economy.EnergyLedger.start_session()  # 启动EU监控
  ├─④ D-Execution.MessageBroker.register()    # 注册角色邮箱
  ├─⑤ DomainBus.emit(ROLE_ACTIVATED, {...})   # 广播激活事件
  └─⑥ return PossessionSession(
          role_id, memory_slice, eu_balance,
          mailbox_id, capabilities, constraints
       )
```

**去激活序列**（`bos unpossess`）：
```
  ├─① DomainBus.emit(ROLE_DEACTIVATED, {...})
  ├─② D-Memory.HoloMemory.flush_session()     # 收割本次对话记忆
  ├─③ D-Economy.EnergyLedger.end_session()    # 结算EU余额
  └─④ D-Execution.MessageBroker.deregister()  # 清理邮箱
```

---

### 4. `perception_decision_bridge.py` — 感知-决策协调器（Phase 10B）

**位置**：`organs/D-Governance/organs/perception_decision_bridge.py`  
**解决问题**：ThinkingPathLibrary + Committee + Synapse 三层孤立，无协调层

**接口**：
```python
class PerceptionDecisionBridge:
    async def process(
        self,
        intent: str,
        context: dict | None = None,
        thinking_mode: ThinkingMode | None = None,
        require_committee: bool = False,
    ) -> DecisionResult:
        # 1. 感知层：路由到合适的 Synapse（通过 SynapseRouter）
        # 2. 思考层：ThinkingPathLibrary.recommend(intent) → 选择路径
        # 3. 决策层：Committee.deliberate(thinking_result) → 共识
        # 4. 输出：DecisionResult(decision, reasoning, confidence, adr_draft)
        ...

@dataclass
class DecisionResult:
    decision: str
    reasoning: list[str]
    confidence: float
    thinking_mode_used: ThinkingMode
    synapse_used: str | None
    adr_draft: ADRRecord | None  # 若影响架构，自动生成ADR草案
```

---

### 5. `project_loop_orchestrator.py` — 项目管理闭环（Phase 10B）

**位置**：`organs/D-Governance/organs/project_loop_orchestrator.py`  
**解决问题**：CycleRunner + WorkflowEngine + EnergyLedger 存在但无串联层

**完整闭环**：
```
bos conductor cycle --phase 10 --title "Consolidation"
  │
  ├─① WorkflowEngine.start_phase(title)
  ├─② PhaseManager.track_milestones()
  ├─③ [工作进行中 ...]
  ├─④ GateReview / DevilAuditGate.evaluate()
  │    ├── 通过 → ⑤
  │    └── 失败 → 记录 ADR + 回到 ③
  ├─⑤ CycleRunner.retrospective()             # 生成复盘报告
  ├─⑥ EnergyLedger.distribute_rewards()       # 奖励贡献角色
  └─⑦ DomainBus.emit(PHASE_COMPLETE, {...})
```

---

### 6. `harvest_scheduler.py` — 知识收割调度器（Phase 10B）

**位置**：`organs/D-Memory/organs/harvest_scheduler.py`

```python
class HarvestScheduler:
    """定时触发知识收割管道"""
    
    SCHEDULE = "0 2 * * *"  # 每天凌晨2点
    
    async def run_harvest_cycle(self) -> HarvestReport:
        # 1. NKSCodeExtractor.extract_from_git_diff()  # 近24h提交
        # 2. KnowledgeDistiller.distill()              # 提取关键洞察
        # 3. FactGraph.merge_batch()                    # 写入知识图谱
        # 4. HoloMemory.consolidate()                   # 合并短期→长期记忆
        # 5. emit(HARVEST_COMPLETE, report)
        ...
```

---

## 架构决策记录（ADR）

### ADR-P10-001：协调层物理位置约束

**决策**：Possession 相关协调层放入 `Z-Microkernel/orchestrator/`（因其是运行时核心功能），治理/决策协调层放入 `D-Governance/organs/`

**理由**：Possession 生命周期需要直接访问所有运行时服务（DomainBus/MessageBroker），适合 Z-Microkernel Authority=3。感知-决策-项目循环是业务逻辑，适合 D-Governance Authority=5

### ADR-P10-002：SLO 注入点采用 AOP 模式

**决策**：不修改 `SLODashboard` 内部，而是在 `uri_router.py` 的 finally 块注入 `SLOPipeline.record()`

**理由**：最小化对已有组件的侵入；uri_router 是所有跨域调用的必经路径，是最合适的 AOP 切入点

### ADR-P10-003：BOS-URI 分阶段覆盖，不强制一次性迁移

**决策**：Phase 10A 审计 + 工具化，Phase 10B 核心路径覆盖，Phase 10C 全量覆盖

**理由**：快速迁移所有 233+ callers 存在过大风险；审计工具先行，按优先级逐步迁移

---

## 依赖关系

```
Phase 10A（必须先完成）
├── adr_storage.py     [无外部依赖，独立可交付]
├── slo_pipeline.py    [依赖 Z-Microkernel/uri_router.py — 最小改动]
└── ci_gate.sh         [依赖 bin/metadata_audit.py + D-Immunity/ArchitectureValidator]

Phase 10B（依赖 10A）
├── possession_orchestrator.py  [依赖 D-Memory/HoloMemory + D-Economy/EnergyLedger + DomainBus]
├── perception_decision_bridge.py [依赖 D-Governance/committee + thinking_paths + SynapseRouter]
├── project_loop_orchestrator.py  [依赖 workflow_engine + cycle_runner + EnergyLedger]
└── harvest_scheduler.py          [依赖 D-Memory/NKS + FactGraph + HoloMemory]

Phase 10C
└── Arena 演化闭环 [依赖 possession_orchestrator + project_loop_orchestrator]
```

---

## 测试策略

| 组件 | 单元测试位置 | 集成测试位置 |
|------|-------------|-------------|
| adr_storage | tests/unit/test_m10_adr_storage.py | tests/integration/test_governance_persistence.py |
| slo_pipeline | tests/unit/test_m10_slo_pipeline.py | tests/integration/test_slo_recording.py |
| possession_orchestrator | tests/unit/test_m10_possession_v2.py | tests/integration/test_possession_lifecycle.py |
| perception_decision_bridge | tests/unit/test_m10_decision_bridge.py | tests/integration/test_perception_decision_flow.py |
| project_loop_orchestrator | tests/unit/test_m10_project_loop.py | tests/integration/test_project_cycle.py |
| harvest_scheduler | tests/unit/test_m10_harvest_scheduler.py | tests/integration/test_knowledge_harvest.py |

---

*关联文档：`docs/exec-plans/Phase-10-Consolidation.md` · `docs/exec-plans/tech-debt-tracker.md`*
