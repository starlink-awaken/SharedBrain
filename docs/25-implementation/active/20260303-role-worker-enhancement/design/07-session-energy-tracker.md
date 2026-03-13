---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 07-session-energy-tracker.md'
Tags:
- auto-metadata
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



# SessionEnergyTracker 详细实施设计

> **版本**: 1.0.0
> **状态**: 待 Review
> **目标**: Role-Worker 会话能量核算

## 1. 问题分析

### 1.1 现状

- D-Economy 已实现 EnergyLedger
- 会话操作未追踪能量消耗
- 缺少会话级别能量预算

### 1.2 需求

- 会话操作自动扣费
- 能量预算管理
- 告警机制
- 结算报告

## 2. 架构设计

### 2.1 核心概念

```
SessionEnergyTracker
├── budget: float           # 会话能量预算
├── consumed: float        # 已消耗能量
├── reserved: float        # 预留能量
├── operations: dict       # 操作统计
└── warning_threshold: float # 告警阈值

OperationCost (枚举)
├── SESSION_CREATE = 10.0
├── SESSION_UPDATE = 1.0
├── CHECKPOINT = 5.0
└── ...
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
        agent_id: str,
        ledger: EnergyLedger,
        budget: float = 1000.0,
        warning_threshold: float = 0.8,
    ):
        self.session_id = session_id
        self.agent_id = agent_id
        self.ledger = ledger
        self.budget = budget
        self.warning_threshold = warning_threshold

        self.consumed = 0.0
        self.reserved = 0.0
        self.operations: dict[str, int] = {}
        self._closed = False

    def charge(
        self,
        operation: str,
        usage: dict | None = None,
    ) -> float:
        """扣费"""

        if self._closed:
            raise SessionEnergyClosedError("Session is closed")

        # 计算成本
        cost = self._calculate_cost(operation, usage)

        # 检查预算
        remaining = self.get_balance()
        if remaining < cost:
            raise InsufficientEnergyError(
                remaining=remaining,
                required=cost,
                operation=operation,
            )

        # 调用账本扣费
        try:
            actual_cost = self.ledger.deduct_usage(
                agent_id=self.agent_id,
                operation=f"SESSION_{operation.upper()}",
                ref_id=self.session_id,
                usage=usage,
            )
        except Exception:
            # 如果账本调用失败，使用本地计算的成本
            actual_cost = cost

        self.consumed += actual_cost
        self.operations[operation] = self.operations.get(operation, 0) + 1

        # 检查告警
        if remaining <= self.budget * (1 - self.warning_threshold):
            self._on_warning(remaining)

        return actual_cost

    def reserve(self, amount: float) -> bool:
        """预留能量"""

        remaining = self.get_balance()
        if remaining < amount:
            return False

        self.reserved += amount
        return True

    def release(self, amount: float):
        """释放预留"""
        self.reserved = max(0, self.reserved - amount)

    def get_balance(self) -> float:
        """获取剩余预算"""
        return self.budget - self.consumed - self.reserved

    def close(self) -> dict:
        """关闭会话 - 返回结算报告"""

        self._closed = True
        self.charge("SESSION_END")

        return {
            "session_id": self.session_id,
            "agent_id": self.agent_id,
            "budget": self.budget,
            "consumed": self.consumed,
            "balance": self.get_balance(),
            "operations": dict(self.operations),
            "closed_at": datetime.now(timezone.utc).isoformat(),
        }

    def _calculate_cost(
        self,
        operation: str,
        usage: dict | None,
    ) -> float:
        """计算操作成本"""

        # 优先使用预定义成本
        try:
            cost = OperationCost[operation.upper()].value
        except KeyError:
            cost = 1.0  # 默认成本

        # 如果有 usage，按照 token 计算
        if usage and any("tokens" in k for k in usage):
            total_tokens = (
                usage.get("prompt_tokens", 0) +
                usage.get("completion_tokens", 0)
            )
            cost = max(cost, total_tokens * 0.001)

        return cost

    def _on_warning(self, remaining: float):
        """告警回调"""
        # 可扩展：发送告警事件
        pass


class SessionEnergyManager:
    """会话能量管理器 - 跨会话调度"""

    def __init__(self, ledger: EnergyLedger):
        self.ledger = ledger
        self._trackers: dict[str, SessionEnergyTracker] = {}

    def create_tracker(
        self,
        session_id: str,
        agent_id: str,
        budget: float = 1000.0,
    ) -> SessionEnergyTracker:
        """创建会话能量追踪器"""

        if session_id in self._trackers:
            raise SessionAlreadyExistsError(session_id)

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

    def close_tracker(self, session_id: str) -> dict | None:
        """关闭追踪器"""

        tracker = self._trackers.pop(session_id, None)
        if not tracker:
            return None

        return tracker.close()

    def get_total_consumed(self) -> float:
        """获取总消耗"""
        return sum(t.consumed for t in self._trackers.values())

    def get_all_sessions(self) -> list[dict]:
        """获取所有会话状态"""
        return [
            {
                "session_id": t.session_id,
                "consumed": t.consumed,
                "balance": t.get_balance(),
            }
            for t in self._trackers.values()
        ]
```

## 3. 异常定义

```python
class SessionEnergyError(Exception):
    """基础异常"""
    pass


class InsufficientEnergyError(SessionEnergyError):
    """能量不足"""
    def __init__(self, remaining: float, required: float, operation: str):
        self.remaining = remaining
        self.required = required
        self.operation = operation
        super().__init__(
            f"Insufficient energy for {operation}: have {remaining}, need {required}"
        )


class SessionEnergyClosedError(SessionEnergyError):
    """会话已关闭"""
    pass


class SessionAlreadyExistsError(SessionEnergyError):
    """会话已存在"""
    pass
```

## 4. 实现步骤

### Step 1: 创建异常类

**文件**: `organs/D-Memory/organs/session_energy.py`

- 定义各种异常

### Step 2: 实现 SessionEnergyTracker

- `charge()` 扣费
- `reserve()` / `release()` 预留管理
- `close()` 结算

### Step 3: 实现 SessionEnergyManager

- 追踪器生命周期
- 聚合统计

### Step 4: 单元测试

| 测试项 | 验证 |
|--------|------|
| T1 | 扣费正确 |
| T2 | 预算检查 |
| T3 | 预留释放 |
| T4 | 结算报告 |
| T5 | 并发安全 |

## 5. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 创建扣费 | 创建会话自动扣费 |
| T2 | 操作扣费 | 每次操作正确扣费 |
| T3 | 预算告警 | 低于阈值触发 |
| T4 | 结算 | 关闭返回完整报告 |
| T5 | 管理器 | 跨会话管理 |

## 6. Review 要点

### @Architect
- [ ] 能量模型与 D-Economy 一致

### @Devil
- [ ] 异常处理完整

### @Sage
- [ ] 成本计算合理

### @Keeper
- [ ] 权限和安全
