---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: D-Economy 集成方案 for the role-worker collaboration enhancement project.
Tags:
- implementation
- design
- roles
- workers
- economy-integration
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementEconomyIntegration) :
    Define(Goal)    : 描述 role-worker 协作增强与 D-Economy 的集成方案
    Define(Scope)   : 经济域集成、能量消耗与能力耦合边界
□ (Component_Design_Clear ↔ Contributors_can_implement_the_component_with_clear_design_boundaries)
Constraint: "[!!] Detailed design docs must keep component boundaries, dependencies, and assumptions explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及《D-Economy 集成方案》对应的组件或方案时，参考本页。
>
> **使用时机**:
> 1. 需要理解该组件/方案的实现边界时
> 2. 评审该组件的实现边界和依赖时
>
> **禁止行为**:
> - 不要把详细设计退化成仅有愿景、没有实现约束的说明

# D-Economy 集成方案

> **状态**: 待设计
> **目标**: Role-Worker 会话能量核算

## 1. 问题分析

### 1.1 现状

- D-Economy 已实现能量账本（EnergyLedger）
- Role-Worker 会话消耗能量但未追踪
- 缺少会话级别的能量统计

### 1.2 需求

- 会话创建时预分配能量
- 会话操作自动扣费
- 支持能量预算和告警
- 故障恢复时结算

## 2. 架构设计

### 2.1 核心概念

```
SessionEnergyTracker
├── budget: float           # 会话能量预算
├── consumed: float        # 已消耗能量
├── reserved: float        # 预留能量（操作保证）
└── operations: dict       # 操作计数统计

OperationCost (Enum)
├── SESSION_CREATE = 10.0
├── SESSION_UPDATE = 1.0
├── CHECKPOINT = 5.0
├── TASK_EXECUTE = 20.0
├── MEMORY_WRITE = 0.5
├── MEMORY_READ = 0.1
└── SESSION_END = 2.0
```

### 2.2 接口设计

```python
class OperationCost(Enum):
    """会话操作能量成本"""
    SESSION_CREATE = 10.0
    SESSION_UPDATE = 1.0
    SESSION_RESUME = 5.0
    CHECKPOINT_CREATE = 5.0
    CHECKPOINT_RESTORE = 3.0
    TASK_EXECUTE = 20.0
    TASK_SWITCH = 8.0
    MEMORY_WRITE = 0.5
    MEMORY_READ = 0.1
    SESSION_END = 2.0


class SessionEnergyTracker:
    """会话能量追踪器"""

    def __init__(
        self,
        session_id: str,
        agent_id: str,  # role_id 或 worker_id
        ledger: EnergyLedger,
        budget: float = 1000.0,
    ):
        self.session_id = session_id
        self.agent_id = agent_id
        self.ledger = ledger
        self.budget = budget
        self.consumed = 0.0
        self.reserved = 0.0
        self.operations: dict[str, int] = {}

    def charge(
        self,
        operation: str,
        usage: dict | None = None,
    ) -> float:
        """扣费"""

        # 获取成本
        cost = self._get_operation_cost(operation, usage)

        # 检查预算
        if self.consumed + cost > self.budget:
            raise InsufficientEnergyError(
                self.budget - self.consumed, cost
            )

        # 调用账本扣费
        actual_cost = self.ledger.deduct_usage(
            agent_id=self.agent_id,
            operation=f"SESSION_{operation}",
            ref_id=self.session_id,
            usage=usage,
        )

        self.consumed += actual_cost
        self.operations[operation] = self.operations.get(operation, 0) + 1

        return actual_cost

    def reserve(self, amount: float) -> bool:
        """预留能量（用于操作保证）"""
        if self.consumed + self.reserved + amount > self.budget:
            return False
        self.reserved += amount
        return True

    def release(self, amount: float):
        """释放预留"""
        self.reserved = max(0, self.reserved - amount)

    def get_balance(self) -> float:
        """获取剩余预算"""
        return self.budget - self.consumed - self.reserved

    def _get_operation_cost(
        self, operation: str, usage: dict | None
    ) -> float:
        """计算操作成本"""

        # 优先使用预定义成本
        base_cost = OperationCost.__members__.get(
            operation.upper(),
            OperationCost.SESSION_UPDATE,
        )

        # 如果有 usage，按照 token 计算
        if usage and any("tokens" in k for k in usage):
            total_tokens = (
                usage.get("prompt_tokens", 0) +
                usage.get("completion_tokens", 0)
            )
            return total_tokens * 0.001

        return base_cost.value
```

### 2.3 集成到 Session

```python
class EnhancedSession:
    """增强会话 - 带能量追踪"""

    def __init__(
        self,
        energy_ledger: EnergyLedger | None = None,
        budget: float = 1000.0,
    ):
        self.energy_tracker: SessionEnergyTracker | None = None

        if energy_ledger:
            self.energy_tracker = SessionEnergyTracker(
                session_id=self.session_id,
                agent_id=self.role_id,  # 使用 role_id 作为扣费主体
                ledger=energy_ledger,
                budget=budget,
            )

    def create(self) -> bool:
        """创建会话"""
        result = super().create()

        if self.energy_tracker:
            self.energy_tracker.charge("SESSION_CREATE")

        return result

    def create_checkpoint(self) -> bool:
        """创建检查点"""
        result = super().create_checkpoint()

        if self.energy_tracker:
            self.energy_tracker.charge("CHECKPOINT_CREATE")

        return result

    def update_activity(self):
        """更新活跃"""
        super().update_activity()

        if self.energy_tracker:
            self.energy_tracker.charge("SESSION_UPDATE")
```

### 2.4 能量管理器

```python
class SessionEnergyManager:
    """会话能量管理器 - 跨会话能量调度"""

    def __init__(self, ledger: EnergyLedger):
        self.ledger = ledger
        self._trackers: dict[str, SessionEnergyTracker] = {}

    def create_session(
        self,
        session_id: str,
        agent_id: str,
        budget: float = 1000.0,
    ) -> SessionEnergyTracker:
        """创建会话能量追踪器"""

        tracker = SessionEnergyTracker(
            session_id=session_id,
            agent_id=agent_id,
            ledger=self.ledger,
            budget=budget,
        )

        tracker.charge("SESSION_CREATE")
        self._trackers[session_id] = tracker

        return tracker

    def get_tracker(self, session_id: str) -> SessionEnergyTracker | None:
        """获取追踪器"""
        return self._trackers.get(session_id)

    def close_session(self, session_id: str) -> dict:
        """关闭会话 - 返回结算报告"""

        tracker = self._trackers.pop(session_id, None)
        if not tracker:
            return {}

        tracker.charge("SESSION_END")

        return {
            "session_id": session_id,
            "budget": tracker.budget,
            "consumed": tracker.consumed,
            "balance": tracker.get_balance(),
            "operations": tracker.operations,
        }

    def get_total_consumed(self) -> float:
        """获取所有会话总消耗"""
        return sum(t.consumed for t in self._trackers.values())

    def cleanup_expired(self, timeout_seconds: int = 3600) -> list[str]:
        """清理超时会话"""
        # 实现超时清理逻辑
        pass
```

## 3. 能量流

```
┌─────────────────────────────────────────────────────────────┐
│                      D-Economy                              │
│  ┌─────────────────┐  ┌─────────────────┐                 │
│  │  EnergyLedger   │  │ SessionEnergy   │                 │
│  │  (核心账本)      │◄─│ Manager         │                 │
│  └─────────────────┘  └────────┬────────┘                 │
│                                 │                           │
└─────────────────────────────────│───────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    D-Execution                              │
│  ┌─────────────────┐  ┌─────────────────┐                 │
│  │  EnhancedSession│  │ SessionEnergy   │                 │
│  │  + 能量追踪       │◄─│ Tracker         │                 │
│  └─────────────────┘  └─────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

## 4. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 创建扣费 | 会话创建自动扣费 |
| T2 | 操作扣费 | 每次操作正确扣费 |
| T3 | 预算检查 | 预算不足时抛出异常 |
| T4 | 结算报告 | 会话结束返回消耗报告 |
| T5 | 预留机制 | 操作预留能量正确管理 |

## 5. 实施计划

| 步骤 | 任务 | 预计时间 |
|------|------|----------|
| 1 | OperationCost 枚举 | 0.5h |
| 2 | SessionEnergyTracker | 1.5h |
| 3 | SessionEnergyManager | 1h |
| 4 | 与 EnhancedSession 集成 | 1h |
| 5 | 测试 | 2h |

## 6. Review 要点

- [ ] @Architect: 能量模型是否与 D-Economy 一致
- [ ] @Devil: 异常处理是否完整
- [ ] @Sage: 成本计算是否合理
- [ ] @Keeper: 权限和安全
