---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Phase 1 and 2 design for role-worker collaboration enhancement.
Tags:
- implementation
- design
- phase-1
- phase-2
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementPhase12Design) :
    Define(Goal)    : 描述 role-worker 协作增强项目 Phase 1 与 Phase 2 的设计路径
    Define(Scope)   : 基础兼容、状态拆分、协作机制与早期实现边界
□ (Phase12_Design_Clear ↔ Contributors_can_execute_the_first_two_phases_without_ambiguity)
Constraint: "[!!] Multi-phase design docs must preserve sequencing and dependency clarity"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入该项目早期 phase 设计或实现时，参考本页。
>
> **使用时机**:
> 1. 规划 Phase 1/2 的设计与实现时
> 2. 评估早期阶段依赖与边界时
>
> **禁止行为**:
> - 不要跳过 Phase 1/2 依赖直接实现后续能力

# Role-Worker 协作机制增强 - Phase 1 & 2 设计

## 1. 概述

本文档详细说明 Phase 1（数据模型重构）和 Phase 2（绑定策略增强）的设计细节。

## 2. 数据模型设计

### 2.1 核心数据结构

```
┌─────────────────────────────────────────────────────────────────┐
│                        静态定义层                                │
├─────────────────────────────────────────────────────────────────┤
│ RoleProfile                                                       │
│   - role_id, name, type (不变)                                   │
│   - personality, permissions (定义时确定)                       │
│   - capabilities, symphony_phase                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        运行时状态层                               │
├─────────────────────────────────────────────────────────────────┤
│ RoleRuntimeState                                                  │
│   - role_id (外键)                                               │
│   - current_worker, current_task_id, session_id                 │
│   - binding_strategy, accumulated_load                          │
│   - version (乐观锁)                                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        会话层                                    │
├─────────────────────────────────────────────────────────────────┤
│ EnhancedSession                                                  │
│   - session_id, role_id, worker_id                              │
│   - task_context (TaskContext)                                  │
│   - memory_snapshot, working_data                               │
│   - checkpoint_enabled, last_checkpoint                         │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 TaskContext 结构

```python
@dataclass
class TaskContext:
    task_id: str
    task_type: str           # anchoring/scaffolding/implementation/polishing
    symphony_phase: int      # 1-4

    required_capabilities: list[str]
    priority: int           # 1-5
    budget_eu: float
    deadline: datetime | None
    constraints: TaskConstraints

    # 运行时
    _status: TaskStatus
    _assigned_worker: str | None
    _started_at: datetime | None
```

## 3. 绑定策略设计

### 3.1 多维度评分算法

```
TotalScore = PhaseScore × 40% + CapabilityScore × 30% + AffinityScore × 15% + LoadScore × 10% + HistoryScore × 5%
```

| 维度 | 权重 | 计算方法 |
|------|------|----------|
| Phase | 40% | 完全匹配=1.0, 相邻=0.5, 其他=0.0 |
| Capability | 30% | 匹配数/需求数 |
| Affinity | 15% | 基于历史绑定 |
| Load | 10% | 1 - (当前负载/最大并发) |
| History | 5% | 成功率 × 响应时间评分 |

### 3.2 策略选择

| 任务类型 | 策略 | 原因 |
|----------|------|------|
| Phase 1-2 (锚定/脚手架) | Long-Term | 需要上下文连续性 |
| 高优先级 (priority ≤ 2) | Long-Term | 保证稳定性 |
| 小预算 (EU < 10) | On-Demand | 快速完成 |
| 其他 | Hybrid | 平衡性能和资源 |

### 3.3 锁机制

```python
class WorkerLockManager:
    """Worker 锁管理器 - 防止并发绑定冲突"""

    _locks: dict[str, Lock] = {}

    @staticmethod
    def acquire(worker_id: str, timeout: float = 5.0) -> bool:
        """获取 Worker 锁"""

    @staticmethod
    def release(worker_id: str):
        """释放 Worker 锁"""
```

## 4. 实现清单

### 4.1 已完成

| 组件 | 文件 | 状态 |
|------|------|------|
| RoleRuntimeState | `organs/D-Memory/organs/role_runtime_state.py` | ✅ |
| TaskContext | `organs/D-Execution/organs/task_context.py` | ✅ |
| EnhancedSession | `organs/D-Memory/organs/enhanced_session.py` | ✅ |
| MultiDimensionBindingStrategy | `organs/D-Execution/organs/mapping/enhanced_binding_strategy.py` | ✅ |

### 4.2 待实现

| 组件 | 描述 | 优先级 |
|------|------|--------|
| AtomicStateManager | 原子状态管理 | P0 |
| SessionStorage | 会话持久化 | P0 |
| MemoryPushService | 内存推送 | P0 |
| PermissionGuard | 权限守卫 | P0 |

## 5. 测试结果

### 5.1 绑定策略测试

```
Phase 1 task -> Selected: kiro-cli (score: 96.8)
Phase 2 task -> Selected: gemini-cli (score: 96.8)
```

测试确认：
- Phase 1 任务正确分配给 kiro-cli (Phase 1 Worker)
- Phase 2 任务正确分配给 gemini-cli (Phase 2 Worker)
- 评分算法正确区分了不同 Phase 的匹配度

## 6. 后续计划

1. **Phase 3**: 状态管理原子化
   - 实现 AtomicStateManager
   - 实现会话持久化到 SQLite

2. **Phase 4**: 内存推送增强
   - 定义 WorkerMemoryInterface
   - 实现 MemoryPushService

3. **Phase 5**: 安全与审计
   - 集成权限检查
   - 完善审计日志
