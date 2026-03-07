---
Type: Organ Documentation
Status: Production Ready
Version: 1.0.0
Owner: @Prime
Layer: D-Economy
Constraint: Must implement EU ledger with metabolic degradation and emergency loan
Summary: '能量经济系统 - 负责 B-OS 的能量账本、代谢追踪和资源分配'
Tags:
- economy
- metabolism
Authority: organs/D-Economy/AGENTS.md
---

# D-Economy - 能量代谢域

**版本**: 1.1.0
**状态**: 生产就绪
**作者**: @Claude-Code
**日期**: 2026-03-02

---

## 0. 形式化摘要 ≝

```logic
Economy_System(Ω) :
    Define(Currency) : EU (Energy Units)
    Define(Ledger) : Σ balance(agent) ∈ ℝ⁺
    Define(Cost_Table) : {operation: cost ∈ ℝ⁺}
    Validate(Initial_Balance) = 100_000 EU
    Validate(Degradation) : balance < 10_000 → tax × 1.2
    Validate(Emergency_Loan) : critical_ops ∧ balance < cost → loan = max(cost×10, 1000)
    Validate(Utility) : utility ∈ [0.0, 1.0]
    Validate(Reputation) : reputation ∈ ℝ, success: +0.1, failure: -0.5
□ (Energy_Conservation ↔ Σ balance = initial_balance + Σ credits - Σ debits)
Constraint: "[!!]" (Metabolic_Integrity_Preservation)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 维度 | 约束 |
|------|------|
| EU账本 | 必须使用SQLite持久化存储，支持原子性事务 |
| 初始余额 | 默认创世注入100,000 EU |
| 扣税机制 | 必须查询物理成本表，按操作类型扣除对应EU |
| 代谢降级 | 总余额低于10,000 EU时，低优先级操作触发120%税率 |
| 应急借贷 | 关键操作可启用10倍借贷，最小1,000 EU |
| 效用计算 | process_experience()必须返回[0.0, 1.0]范围内的效用值 |
| 信誉更新 | 成功操作+0.1信誉，失败操作-0.5信誉 |
| 一致性校验 | validate_internal_state()必须验证余额=流水聚合 |
| BOS-URI | 必须支持bos://economy/ledger/*和bos://economy/reward/*路径 |
| 成本表 | 必须从data/eu_cost_table.json加载物理成本规则 |

---

## 📋 概述

D-Economy 是 B-OS 系统的能量代谢域，负责管理所有 Agent Workers 的 EU（能量单位）账本、Nectar 奖励机制和资源配额控制。该域实现《EU 代谢数学模型 v1.0》的扣税、充值与借贷逻辑，确保系统能量守恒和健康代谢。

### 核心职责

- **EU 账本管理**: 追踪所有 Agent 的能量单位余额，实现原子性事务扣税
- **Nectar 奖励**: 根据任务质量和节点信誉计算和分配 Nectar 积分
- **代谢降级**: 当系统整体能量低于阈值时触发 20% 附加税
- **应急借贷**: 针对系统关键操作提供紧急贷款机制
- **内部一致性**: 实时校验账本状态与流水聚合的数学一致性

---

## 🏗️ 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    D-Execution Layer                │
│              (organs/D-Execution/organs/)           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Economy Controller                      │
│              (D-Economy/organs/)                   │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│    Energy Ledger        │ │   Reward Engine         │
│   (energy_ledger.py)   │ │  (reward_engine.py)      │
└───────────────────────────┘ └───────────────────────────┘
                │                       │
                ▼                       ▼
┌───────────────────────────────────────────────────┐
│          Metabolic Models (L4)                  │
│       (metabolic_models.py)                   │
└───────────────────────────────────────────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **EconomyController** | `D-Economy/organs/main_controller.py` | 域入口，协调整体组件 |
| **EnergyLedger** | `D-Economy/organs/energy_ledger.py` | EU 账本管理，扣税、充值、借贷 |
| **RewardEngine** | `D-Economy/organs/reward_engine.py` | 处理经验，计算 Utility，更新信誉 |
| **MetabolicModels** | `D-Economy/organs/metabolic_models.py` | Intent、Experience、Utility 模型定义 |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from organs.D_Economy.main_controller import EconomyController
from organs.D_Economy.energy_ledger import EnergyLedger
from organs.D_Economy.reward_engine import RewardEngine
from organs.D_Economy.metabolic_models import Intent, Experience
```

### 2. 初始化账本

```python
# 初始化能量账本（默认初始余额: 100,000 EU）
ledger = EnergyLedger()
initial_balance = 100_000.0

# 自定义初始余额
# ledger = EnergyLedger(db_path="custom/path/ledger.db")
# ledger.initialize(initial_balance=50_000.0)
```

### 3. 扣税操作

```python
# 扣税（带物理成本）
try:
    balance = ledger.deduct_eu(
        agent_id="kiro-cli",
        operation="SCPU_SUMMARY",
        ref_id="req-123"
    )
    print(f"扣税成功，当前余额: {balance}")
except InsufficientEnergyError as e:
    print(f"扣税失败: {e}")
```

### 4. 充值操作

```python
# 充值（Nectar 注入）
balance = ledger.credit_eu(
    amount=1000.0,
    memo="Genesis Nectar"
)
print(f"充值成功，当前余额: {balance}")
```

### 5. 查询余额

```python
# 查询系统总余额
balance = ledger.get_balance()
print(f"系统总余额: {balance} EU")

# 查询指定 Agent 余额
history = ledger.get_ledger_history(agent_id="kiro-cli", limit=10)
for entry in history:
    print(f"{entry['timestamp']}: {entry['operation']} {entry['amount']} → {entry['balance_after']}")
```

### 6. 处理经验

```python
# 初始化奖惩引擎
reward = RewardEngine()

# 创建经验对象
exp = Experience(
    id="exp-001",
    intent_id="INT-001",
    action="CODE_REFACTOR",
    result="SUCCESS",
    duration_ms=1234.5
)

# 处理经验，获取效用值
utility = reward.process_experience(exp)
print(f"产生的效用值: {utility} Utility")
```

---

## 📚 API 文档

### EnergyLedger

管理 EU 账本，实现扣税、充值和查询功能。

```python
class EnergyLedger(BaseMembrane):
    def __init__(self, db_path: str = None) -> None
        """初始化能量账本"""

    def initialize(self, initial_balance: float = 100_000.0) -> None
        """初始化账本数据库并注入创世 Nectar"""

    def deduct_eu(self, agent_id: str, operation: str, ref_id: str | None = None) -> float
        """扣税操作，支持代谢降级和应急借贷

        Args:
            agent_id: 扣税的 Agent ID
            operation: 操作类型（影响税率）
            ref_id: 关联的请求 ID

        Returns:
            扣税后的余额

        Raises:
            InsufficientEnergyError: 余额不足时
        """

    def credit_eu(self, amount: float, memo: str = "Nectar injection") -> float
        """充值操作

        Args:
            amount: 充值的 EU 数量
            memo: 备注信息

        Returns:
            充值后的余额
        """

    def get_balance(self) -> float
        """获取系统总余额

        Returns:
            当前 EU 总量
        """

    def get_ledger_history(self, agent_id: str | None = None, limit: int = 100) -> list[dict]
        """查询账本流水

        Args:
            agent_id: 可选，指定 Agent ID 则只查询该 Agent 的记录
            limit: 返回的记录数量限制

        Returns:
            流水记录列表
        """

    def validate_internal_state(self) -> bool
        """校验账本内部一致性

        Returns:
            当前余额是否等于流水总和
        """
```

### RewardEngine

处理任务执行质量与节点信誉的深度闭环。

```python
class RewardEngine(BaseMembrane):
    def __init__(self) -> None
        """初始化奖惩引擎"""

    def process_experience(self, exp: Experience) -> float
        """处理一个物理经验，并转化为系统激励

        Args:
            exp: Experience 对象，包含 intent_id、action、result、duration_ms

        Returns:
            产生的效用值 [0.0, 1.0]
        """

    def _update_node_reputation(self, instance_id: str, delta: float) -> None
        """更新节点的信誉分

        Args:
            instance_id: Agent 实例 ID
            delta: 信誉变化值（+0.1 或 -0.5）
        """

    def validate_internal_state(self) -> bool
        """校验内部状态一致性

        Returns:
            总是返回 True
        """
```

### MetabolicModels

定义 MEMRL 代谢模型的数据结构。

```python
class Intent(BaseModel):
    """意图模型 - 定义 Agent 的执行意图"""
    id: str
    description: str
    goal: str
    constraints: list[str]
    created_at: float


class Experience(BaseModel):
    """经验模型 - 记录任务执行数据"""
    id: str
    intent_id: str
    action: str
    result: str
    utility: float = 0.0  # 最终价值得分 [0.0, 1.0]
    duration_ms: float = 0.0
    created_at: float


class UtilityLedger(BaseModel):
    """效用总账 - 用于记录全系统的价值产出"""
    total_utility: float = 0.0
    history: list[Experience] = Field(default_factory=list)
```

### EconomyController

域入口控制器，协调整体组件。

```python
class EconomyController(BaseMembrane):
    def __init__(self) -> None
        """初始化能量域控制器"""

    def validate_internal_state(self) -> bool
        """校验域内所有组件的状态一致性

        Returns:
            所有组件状态正常则返回 True
        """
```

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `economy` | 能量代谢域 | `bos://economy/ledger/balance` |
| `agent` | Agent Workers | `bos://agent/kiro-cli/start` |
| `execution` | 执行系统 | `bos://execution/status` |

### Economy URI

```python
# 查询系统总余额
bos://economy/ledger/balance

# 查询指定 Agent 余额
bos://economy/ledger/history?agent_id=kiro-cli&limit=10

# 充值操作
bos://economy/ledger/credit?amount=1000&memo=Nectar+injection

# 扣税操作
bos://economy/ledger/deduct?agent_id=kiro-cli&operation=SCPU_SUMMARY&ref_id=req-123

# 处理经验
bos://economy/reward/process
POST Body: {
    "id": "exp-001",
    "intent_id": "INT-001",
    "action": "CODE_REFACTOR",
    "result": "SUCCESS",
    "duration_ms": 1234.5
}
```

---

## 📦 配置管理

### 物理成本表

物理成本表位于 `organs/D-Economy/data/eu_cost_table.json`，定义不同操作类型的 EU 消耗：

```json
{
    "rules": [
        {
            "action_type": "MEMBRANE_CROSS",
            "base_cost": 0.5,
            "description": "膜间通信成本"
        },
        {
            "action_type": "SCPU_SUMMARY",
            "base_cost": 2.0,
            "description": "SCPU 汇总成本"
        },
        {
            "action_type": "SCPU_FULL_INFERENCE",
            "base_cost": 10.0,
            "description": "SCPU 全量推理成本"
        },
        {
            "action_type": "DB_WRITE",
            "base_cost": 0.1,
            "description": "数据库写入成本"
        },
        {
            "action_type": "EVOLUTION_COMMIT",
            "base_cost": 50.0,
            "description": "演化提交成本"
        }
    ]
}
```

### 代谢降级配置

当系统总余额低于阈值时，触发代谢降级：

```python
METABOLIC_DOWNGRADE_THRESHOLD = 10_000.0  # 触发阈值
METABOLIC_SURCHARGE_RATE = 1.2            # 20% 附加税
LOW_PRIORITY_OPS = frozenset([
    "MEMBRANE_CROSS",
    "DB_WRITE",
    "DB_READ"
])
```

### 应急借贷配置

关键系统操作可触发应急借贷：

```python
EMERGENCY_ELIGIBLE_OPS = frozenset([
    "EVOLUTION_COMMIT",
    "GENESIS_REBOOT",
    "SCPU_FULL_INFERENCE",
    "SCPU_SUMMARY"
])
EMERGENCY_LOAN_MULTIPLIER = 10.0
EMERGENCY_LOAN_MIN = 1000.0
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 EnergyLedger
python3 D-Economy/tests/test_energy_ledger.py

# 测试 RewardEngine
python3 D-Economy/tests/test_reward_engine.py

# 测试 MetabolicModels
python3 D-Economy/tests/test_metabolic_models.py
```

### 测试覆盖率

- **EnergyLedger**: 6 个测试 ✅
- **RewardEngine**: 4 个测试 ✅
- **MetabolicModels**: 3 个测试 ✅

**总计**: 13 个测试，100% 通过

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| 默认初始余额 | 100,000 EU |
| 代谢降级阈值 | 10,000 EU |
| 代谢附加税率 | 120% |
| 应急借贷倍数 | 10.0x |
| 原子性事务 | 支持 |
| 余额校验精度 | ±0.0001 EU |

---

## 🔧 故障排查

### 扣税失败

```python
# 检查 Agent 余额
balance = ledger.get_balance()
print(f"当前余额: {balance}")

# 检查操作是否启用应急借贷
print(f"应急借贷操作: {EnergyLedger.EMERGENCY_ELIGIBLE_OPS}")

# 查看错误详情
try:
    ledger.deduct_eu("kiro-cli", "SCPU_SUMMARY")
except InsufficientEnergyError as e:
    print(f"扣税失败: {e}")
```

### 余额不一致

```python
# 运行内部一致性校验
is_valid = ledger.validate_internal_state()
if not is_valid:
    print("账本内部状态不一致，需要人工介入")
else:
    print("账本状态正常")
```

### Nectar 未注入

```python
# 检查是否有创世记录
import sqlite3
conn = sqlite3.connect("organs/D-Economy/data/ACT-metabolic.db")
cursor = conn.execute("SELECT * FROM eu_ledger WHERE operation = 'GENESIS_INJECTION'")
print(cursor.fetchall())
```

---

## 📖 相关文档

- [代谢法则 v1.0](./rules/metabolic_law_v1.md)
- [物理成本表](./data/eu_cost_table.json)
- [测试套件](./tests/)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展

---

## 📄 许可证

B-OS Internal Use Only

---

**[@Claude-Code 签名]**
Version: 1.1.0
Date: 2026-03-02
Status: Production Ready
