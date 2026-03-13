---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Layer: L2
Created: 2026-03-08
Phase: 10
Summary: Phase 10 架构方案 — 补全 D-Monitoring、打通认知闭环、修复 NotImplementedError、引入结构化错误体系
Tags:
  - phase-10
  - architecture
  - observability
  - cognitive-loop
  - structured-errors
Updated: 2026-03-13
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



# Phase 10 架构方案：Synaptic Consolidation

> Phase 10 不引入新域或新架构层。演进方向：**横向连接加强**——通过 CognitiveBus/BOS-URI 打通 D-Monitoring、D-Governance 与其他域的横切关注点连接。

---

## 演进方向

```
演进前：                        演进后：
┌─────────┐  ┌──────────┐     ┌─────────┐  ┌──────────┐
│D-Exec   │  │D-Memory  │     │D-Exec   │←→│D-Memory  │
└────┬────┘  └────┬─────┘     └────┬────┘  └────┬─────┘
     │            │                 │            │
     ↓            ↓                 ↓            ↓
┌────────────────────────┐    ┌──────────────────────────────┐
│    Z-Microkernel       │    │    Z-Microkernel             │
│  (CognitiveBus, URI)   │    │  + EventStore + TraceLink    │
└────────────────────────┘    └──────┬───────────────────────┘
                                     │
                              ┌──────↓──────┐  ┌────────────┐
                              │D-Monitoring  │←→│D-Governance│
                              │(实时可观测)   │  │(决策审计)   │
                              └─────────────┘  └────────────┘
```

---

## 新增模块一览

### Phase 10A（基座固化）

| 模块 | 位置 | 说明 | 解决问题 |
|------|------|------|---------|
| `metrics_collector.py` | `organs/D-Monitoring/organs/` | 实时指标采集聚合 | D-Monitoring 12% 空壳 |
| `alert_router.py` | `organs/D-Monitoring/organs/` | 告警分级路由到角色 | 告警无路由 |
| `slo_recorder.py` | `organs/D-Monitoring/organs/` | SLO 真实 recording | TD-015 |
| `trace_integrator.py` | `organs/D-Monitoring/organs/` | TraceContext → Monitoring 桥接 | 全链路追踪断裂 |
| `role_runtime_state_sqlite.py` | `organs/D-Memory/organs/` | 4 个 NotImplementedError 填充 | 角色状态无法持久化 |
| `structured_error.py` | `nucleus/interfaces/` | BosError + ErrorCatalog 合约 | TD-004 |

### Phase 10B（闭环联通）✅ COMPLETED

| 模块 | 位置 | 说明 | 解决问题 | 状态 |
|------|------|------|---------|------|
| `cognitive_loop.py` | `organs/D_Governance/organs/` | 认知闭环协调器 (OBSERVE→THINK→ACT→LEARN 4-phase) | F-03 认知断裂 | ✅ |
| `retrospective.py` | `organs/D_Governance/organs/` | RetrospectiveEngine 复盘引擎 (lesson capture) | 经验无系统化提取 | ✅ |
| `audit_query.py` | `organs/D-Immunity/organs/` | AuditQueryEngine 结构化审计查询 API (cross-domain event audit) | 审计仅写不查 | ✅ |
| `harvest_scheduler.py` | `organs/D-Memory/organs/` | HarvestScheduler + KnowledgeFreshness (knowledge decay model) | 知识老化无感知 | ✅ |
| `event_store.py` | `nucleus/Z-Microkernel/` | EventStore (CognitiveBus persistence, SQLite append-only) | 事件无持久化 | ✅ |
| `conductor_cmd.py` | `bin/bos_cli/` | bos conductor CLI (phase-plan/cycle-run/gate-review subcommands) | Conductor 未接入 CLI | ✅ |
| `status.py` | `bin/bos_cli/` | bos status dashboard (offline health, domain maturity) | 系统状态不可见 | ✅ |

### Phase 10C（CI 门禁 + 进化指标）

| 模块 | 位置 | 说明 | 解决问题 | 状态 |
|------|------|------|---------|------|
| `gate_review.py` | `bin/devtools/` | GateReviewer (test count/ruff/metadata/symlinks) CI gate runner | 门禁非自动化 | ✅ |
| `ci_gate.sh` | `bin/devtools/` | p10a-ci-gate bash script (pre-commit gate) | 无预提交门控 | ✅ |
| `thinking_bridge.py` | `organs/D_Governance/organs/` | ThinkingBridge (connect ThinkingPath to real task execution) | 17模式未绑定任务 | 🔄 |
| `evolution_metrics.py` | `organs/D_Monitoring/organs/` | EvolutionMetrics (track system maturity over time) | 演化无量化指标 | 🔄 |
| `rl_dashboard.py` | `organs/D_Monitoring/organs/` | RLDashboard (real Q-table + training data integration) | RL 仪表盘待完成 | 🔄 |

---

## 关键组件详细设计

### 1. D-Monitoring 核心管道

```
TraceContext (每次请求)
  → MetricsCollector.collect()       # 从 TraceContext 提取延迟/错误率
    → SLORecorder.record()           # TD-015 修复：真实 recording
      → AlertRouter.evaluate()       # 阈值评估
        → RoleNotifier.notify(role)  # 路由到对应角色
```

**数据库**：`data/db/organs/monitoring/metrics.db` (SQLite WAL)

**指标聚合**：P50/P95/P99 延迟，可用率，错误率（5分钟窗口）

**告警级别**：INFO → WARNING → CRITICAL → EMERGENCY  
**路由规则**：按域路由（执行域错误 → @Operator，安全告警 → @SecurityOfficer）  
**抑制策略**：相同告警 5 分钟内不重复

---

### 2. 认知闭环（CognitiveLoop）

**位置**：`organs/D_Governance/organs/cognitive_loop.py`  
**归属依据**（ADR-P10-005）：认知闭环本质是治理流程，D-Governance 是自然归属

```python
class CognitiveLoop:
    async def run(
        self,
        intent: str,
        context: dict | None = None,
    ) -> CognitiveCycleResult:
        # 1. Perception: SynapseHub 感知
        # 2. Cognition: ThinkingPath 思维模式选择（17 种）
        # 3. Deliberation: Committee 审议
        # 4. Decision: ADR 自动生成 + 持久化
        # 5. Execution: Symphony 编排
        # 6. Retrospective: 经验提取 → HoloMemory
```

---

### 3. 角色运行时状态持久化

**当前问题**：`RoleRuntimeStateStorage` 接口有 4 个 `NotImplementedError`

```python
class SQLiteRoleRuntimeStateStorage(RoleRuntimeStateStorage):
    """实现 save_state / load_state / delete_state / list_states"""
    DB_PATH = "data/db/organs/memory/role_state.db"
```

---

### 4. 结构化错误体系

**错误码格式**（ADR-P10-003）：`E{domain_code}{sequence}`

| domain_code | 域 | 示例 |
|-------------|---|------|
| 1 | Execution | E1001=TaskTimeout |
| 2 | Memory | E2001=MemoryNotFound |
| 3 | Gateway | E3001=GatewayUnreachable |
| 4 | Immunity | E4001=PermissionDenied |
| 0 | Kernel | E0001=URIRouterError |

```python
@dataclass
class BosError:
    code: str          # E1001
    domain: str        # D-Execution
    severity: str      # ERROR | WARNING | CRITICAL
    message: str       # Human-readable
    context: dict      # Structured context
    trace_id: str      # Link to TraceContext
    suggestion: str    # Remediation hint
```

---

### 5. CognitiveBus EventStore（ADR-P10-002）

**位置**：改造 `nucleus/Z-Microkernel/organs/domain/domain_bus.py`

**决策**：append-only SQLite 表，WAL 模式，`data/db/core/event_store.db`

**性能约束**：异步写入 + 100 events/batch，预计 < 100K 事件/天

**Retention**：由 D-Excretion Lysosome 协议管理（清理规则可配置）

---

## 改造模块

| 模块 | 改造内容 |
|------|----------|
| `organs/D-Monitoring/slo_dashboard.py` | 接入真实 MetricsCollector 数据 |
| `organs/D-Monitoring/alerting.py` | 重构为完整 AlertingSystem，增加路由逻辑 |
| `organs/D-Monitoring/rl_dashboard.py` | 接入真实 Q-table 和训练数据 |
| `organs/D_Governance/organs/committee.py` | 增加自动 ADR 生成逻辑 |
| `organs/D_Governance/organs/cycle_runner.py` | 与 CognitiveLoop 集成 |
| `bin/bos_cli/main.py` | 注册 `bos status` + 激活 conductor 子命令 |
| `nucleus/Z-Microkernel/organs/domain/domain_bus.py` | 增加 EventStore |
| `config/plugins/examples/calculator/` | eval() → ast 安全解析器（TD-014 P0）|

---

## 架构决策记录（ADR）

### ADR-P10-001: D-Monitoring 推拉混合模式

**决策**：MetricsCollector pull 定期采集 + CognitiveBus event push 接收异常事件  
**理由**：纯 pull 高负载时延迟；纯 push 组件故障时丢失事件；混合模式兼具可靠性和实时性

### ADR-P10-002: EventStore 基于 SQLite append-only

**决策**：CognitiveBus 事件持久化到 `data/db/core/event_store.db`  
**理由**：与系统已有 SQLite 使用保持一致（SynapseRegistry/RFC Pipeline/FederationLedger）；事件量 < 100K/天，SQLite 完全胜任  
**约束**：Retention 由 D-Excretion Lysosome 协议管理

### ADR-P10-003: 结构化错误域前缀编码

**决策**：错误码格式 `E{domain_code}{sequence}`（见上表）  
**理由**：按域编码使错误来源一目了然，便于 AlertRouter 路由和 Agent 解析

### ADR-P10-004: 不新增 L4 业务域

**决策**：Phase 10 不创建新的 D-* 域，10 个域封顶  
**理由**：10 个域已覆盖数字生命体核心能力空间；新增域增加管理复杂度，当前优先深化而非拓宽

### ADR-P10-005: 认知闭环在 D-Governance 层编排

**决策**：CognitiveLoop 位于 D-Governance 域  
**理由**：认知闭环本质是治理流程（感知→思考→决策→执行→复盘），D-Governance 是治理域的自然归属；通过 BOS-URI 调用其他域，遵守跨域通信约束

---

## 成熟度矩阵更新（Phase 10A/10B 成就）

### 域评分更新（2026-03-08 基线 → Phase 10B 完成后）

| 域 | Phase 10 基线 | Phase 10A | Phase 10B | 变化驱动 |
|----|-------------|-----------|-----------|---------|
| D-Execution | 78 | 80 | 82 | RoleRuntimeState SQLite 实现 |
| D-Memory | 72 | 74 | 76 | HarvestScheduler + KnowledgeFreshness |
| D-Gateway | 70 | 70 | 70 | 稳定，无变化 |
| D-Immunity | 68 | 70 | 74 | AuditQueryEngine 跨域审计 |
| D-Economy | 65 | 65 | 65 | 稳定 |
| D-Genesis | 60 | 60 | 60 | 稳定 |
| D-Logos | 62 | 62 | 62 | 稳定 |
| D-Excretion | 40 | 40 | 40 | 稳定 |
| D-Governance | 30 | 42 | 62 | CognitiveLoop + RetrospectiveEngine + Conductor CLI |
| D-Monitoring | 12 | 55 | 60 | 完整观测管道 + EventStore |

### 维度评分更新

| # | 维度 | 10 基线 | 10A | 10B | 关键提升 |
|---|------|---------|-----|-----|---------|
| 1 | 系统功能/架构 | 72 | 75 | 78 | 跨域连接加强 |
| 2 | 感知/思考/决策 | 45 | 50 | 65 | CognitiveLoop 4-phase |
| 3 | 立项/审议/提案 | 40 | 44 | 52 | RetrospectiveEngine lesson capture |
| 4 | 任务编排/调度 | 70 | 72 | 74 | Conductor CLI 接入 |
| 5 | 突触发现/注册/执行 | 75 | 75 | 75 | 稳定 |
| 6 | 愿望/目标/项目管理 | 35 | 50 | 60 | phase-plan/cycle-run 端到端 |
| 7 | 角色/身份/能力 | 55 | 62 | 64 | RoleRuntimeState 持久化 |
| 8 | 通信/广播/事件 | 60 | 65 | 72 | EventStore CognitiveBus 持久化 |
| 9 | 记忆/知识收割/检索 | 65 | 68 | 72 | HarvestScheduler 定期收割 |
| 10 | 分化/进化/演化 | 50 | 50 | 52 | 稳定 |
| 11 | 可观测/日志/监控 | 20 | 62 | 66 | 完整 SLO 管道 + TraceIntegrator |
| 12 | 规范/审计/门禁 | 55 | 58 | 68 | AuditQueryEngine + GateReviewer CI |

---

## Phase 10C 目标（CI 门禁 + 进化指标）

### 新增组件

| 组件 | 目标 | 关联 ADR |
|------|------|---------|
| GateReviewer | 自动化 CI 门禁：测试数/ruff/元数据/符号链接 | ADR-011–014 体系 |
| ci_gate.sh | 预提交 bash 门控脚本 | — |
| ThinkingBridge | ThinkingPath 17模式绑定到真实任务 | ADR-011 |
| EvolutionMetrics | 系统成熟度随时间量化 | — |
| RLDashboard | 真实 Q-table + 训练数据集成 | — |

### 10C 成功标准

- CI gate script 无错运行（`bash bin/devtools/ci_gate.sh`）
- GateReviewer 产出 PASS/FAIL 摘要（`GateReviewer(10).summary_text()`）
- ≥15 新测试通过（`tests/unit/test_m10c_gate_reviewer.py`）
- 4 个 Phase 10 ADR 归档（`docs/90-internal/governance/adr/ADR-011 through ADR-014`）
- Ruff 0 错误，测试总数 ≥5529

---

## 测试策略

| 组件 | 单元测试 | 集成测试 |
|------|---------|---------|
| metrics_collector | `tests/unit/test_m10_metrics_collector.py` | `tests/integration/test_monitoring_pipeline.py` |
| slo_recorder | `tests/unit/test_m10_slo_recorder.py` | `tests/integration/test_slo_recording.py` |
| cognitive_loop | `tests/unit/test_m10_cognitive_loop.py` | `tests/integration/test_cognitive_loop_e2e.py` |
| role_runtime_state_sqlite | `tests/unit/test_m10_role_runtime_state.py` | `tests/integration/test_role_state_persistence.py` |
| structured_error | `tests/unit/test_m10_structured_error.py` | — |
| audit_query | `tests/unit/test_m10_audit_query.py` | `tests/integration/test_audit_trail.py` |

**门禁标准**（每个门禁）：
```bash
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

---

## Phase 10 代码增量预估

| 阶段 | 新增文件 | 新增 LOC | 新增测试 | 修改文件 |
|------|---------|---------|---------|---------|
| 10A | 6 | ~2,500 | ~40 | 5 |
| 10B | 5 | ~2,000 | ~35 | 6 |
| 10C | 2 | ~800 | ~20 | 8 |
| **合计** | **13** | **~5,300** | **~95** | **19** |

---

*关联文档：`docs/exec-plans/Phase-10-Consolidation.md` · `docs/exec-plans/tech-debt-tracker.md`*
