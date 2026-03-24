# SharedBrain 架构优化实施方案

> 版本: v1.0
> 生成时间: 2026-03-24
> 状态: 待审批

---

## 一、问题汇总

### 1.1 代码审计结果

| 问题 | 位置 | 严重度 | 当前状态 |
|------|------|--------|----------|
| D-Gateway 直接导入 D-Memory | `uri_registrar.py:118,210` | 🔴 高 | 使用 importlib 动态导入（部分解耦） |
| D-Execution 直接导入 D-Memory | `engine/hatcher.py` | 🔴 高 | 直接导入 |
| D-Execution 直接导入 D-Memory | `engine/association_engine.py` | 🔴 高 | 直接导入 |
| D-Execution 直接导入 D-Memory | `swarm_lifecycle_manager.py` | 🔴 高 | 直接导入 |

### 1.2 架构问题分类

```
┌─────────────────────────────────────────────────────────────┐
│                        问题分类                               │
├──────────────┬──────────────┬──────────────┬───────────────┤
│   分层违规    │   链路断点    │   闭环缺失    │   机制未落地  │
├──────────────┼──────────────┼──────────────┼───────────────┤
│ L2→L3 直接   │ 记忆→排泄    │ 记忆蒸馏    │ D-Governance │
│ 依赖          │              │ 反馈缺失    │ 实际使用      │
└──────────────┴──────────────┴──────────────┴───────────────┘
```

---

## 二、实施方案

### 方案 A: 完善知识生命周期闭环 (高优先级)

#### 问题
```
当前流程:
D-Harvest → D-Genesis → D-Memory → (缺失) → D-Excretion

问题:
- 记忆遗忘/过期没有触发知识蒸馏
- 知识蒸馏结果没有写回记忆
```

#### 实施方案

**步骤 1: 在 HoloMemory 中添加过期事件触发器**

```python
# organs/D-Memory/organs/holo_memory.py

class HoloMemory:
    def __init__(self):
        # ... existing code ...
        self._expiration_callbacks: list[Callable] = []

    def register_expiration_callback(self, callback: Callable):
        """注册记忆过期回调"""
        self._expiration_callbacks.append(callback)

    def _trigger_expiration_events(self, expired_keys: list[str]):
        """触发过期事件"""
        for callback in self._expiration_callbacks:
            try:
                callback(expired_keys)
            except Exception as e:
                _log.warning(f"Expiration callback failed: {e}")
```

**步骤 2: 创建记忆到排泄的桥接模块**

```python
# organs/D-Memory/organs/memory_excretion_bridge.py

class MemoryExcretionBridge:
    """桥接 D-Memory 与 D-Excretion 的知识蒸馏流程"""

    def __init__(self):
        self._holo = HoloMemory()
        self._excretion_router = None  # 延迟初始化

    def on_memory_expiring(self, expired_keys: list[str]):
        """当记忆过期时触发知识蒸馏评估"""
        # 1. 评估过期记忆的潜在价值
        valuable_memories = self._evaluate_value(expired_keys)

        # 2. 如果有价值，触发蒸馏
        if valuable_memories:
            self._trigger_distillation(valuable_memories)

    def _evaluate_value(self, keys: list[str]) -> list[dict]:
        """评估记忆价值"""
        # 基于访问频率、引用次数、重要性评分
        pass

    def _trigger_distillation(self, memories: list[dict]):
        """触发蒸馏流程"""
        # 通过 BOS-URI 调用 D-Excretion
        pass

    def on_distillation_complete(self, distilled_knowledge: dict):
        """蒸馏完成后，将知识写回记忆"""
        # 将提炼的知识写回 D-Memory
        for item in distilled_knowledge:
            self._holo.wm_store(
                key=f"distilled:{item['topic']}",
                value=item['summary'],
                importance=0.8  # 蒸馏后的知识重要性较高
            )
```

**步骤 3: 注册到 HoloMemory**

```python
# 在 HoloMemory 初始化时
bridge = MemoryExcretionBridge()
self.register_expiration_callback(bridge.on_memory_expiring)
```

#### 预期效果

```
优化后:
D-Harvest → D-Genesis → D-Memory → (过期事件) → D-Excretion → (蒸馏结果) → D-Memory
```

---

### 方案 B: 解耦 D-Gateway 与 D-Memory 直接依赖 (高优先级)

#### 问题

当前 `uri_registrar.py` 使用 `importlib` 动态导入 D-Memory，但仍有直接依赖。

#### 实施方案

**步骤 1: 创建统一的消息/事件总线**

```python
# nucleus/Z-Microkernel/organs/event_bus.py

from typing import Any, Callable, Dict, List
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging

_log = logging.getLogger(__name__)

class EventType(Enum):
    MEMORY_WRITTEN = "memory.written"
    MEMORY_READ = "memory.read"
    MEMORY_EXPIRED = "memory.expired"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"
    ENERGY_CHARGED = "energy.charged"
    ENERGY_DEPLETED = "energy.depleted"

@dataclass
class BosEvent:
    """B-OS 跨域事件"""
    event_type: EventType
    source: str  # 事件来源域
    target: str | None  # 目标域，None 表示广播
    payload: dict
    trace_id: str | None = None

class EventBus:
    """B-OS 事件总线 - 解耦跨域通信"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._subscribers: Dict[EventType, List[Callable]] = {}
            cls._instance._lock = asyncio.Lock()
        return cls._instance

    def subscribe(self, event_type: EventType, handler: Callable):
        """订阅事件"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        _log.info(f"[EventBus] Subscribed handler to {event_type.value}")

    async def publish(self, event: BosEvent):
        """发布事件"""
        _log.debug(f"[EventBus] Publishing {event.event_type.value} from {event.source}")

        handlers = self._subscribers.get(event.event_type, [])
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                _log.error(f"[EventBus] Handler error for {event.event_type.value}: {e}")

# 全局实例
_event_bus = None

def get_event_bus() -> EventBus:
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus
```

**步骤 2: 修改 D-Gateway 通过事件总线通信**

```python
# organs/D-Gateway/organs/uri_registrar.py (修改)

async def _memory_handler(uri: str, params: dict | None = None) -> Any:
    """Handle bos://gateway/memory/* actions - 通过事件总线解耦"""
    try:
        from nucleus.Z_Microkernel.organs.event_bus import get_event_bus, EventType, BosEvent
        from nucleus.interfaces.bos_uri import BOSUri

        parsed = BOSUri.parse(uri)
        p = params or {}

        # 改为发布事件，由 D-Memory 订阅处理
        if parsed.action == "sync":
            event = BosEvent(
                event_type=EventType.MEMORY_WRITTEN,
                source="gateway",
                target="memory",
                payload={
                    "action": "sync",
                    "node_id": p.get("node_id", "local"),
                    "keys": p.get("keys", []),
                }
            )
            await get_event_bus().publish(event)
            return {"status": "published", "event": "memory.sync.requested"}

        # ... 其他处理
```

**步骤 3: D-Memory 订阅事件**

```python
# organs/D-Memory/organs/holo_memory.py (修改)

async def on_gateway_event(self, event: BosEvent):
    """处理来自 D-Gateway 的事件"""
    if event.event_type == EventType.MEMORY_WRITTEN:
        # 处理来自 gateway 的记忆写入请求
        action = event.payload.get("action")
        if action == "sync":
            await self._handle_sync_request(event.payload)

# 在初始化时订阅
from nucleus.Z_Microkernel.organs.event_bus import get_event_bus, EventType

_event_bus = get_event_bus()
_event_bus.subscribe(EventType.MEMORY_WRITTEN, self.on_gateway_event)
```

---

### 方案 C: D-Execution 与 D-Memory 解耦 (中优先级)

#### 问题

D-Execution 直接导入 D-Memory 模块，违反分层原则。

#### 实施方案

**步骤 1: 通过 BOS-URI 调用替代直接导入**

```python
# 当前代码 (organs/D-Execution/organs/engine/hatcher.py)
# ❌ 直接导入
from organs.D_Memory.organs.holo_memory import HoloMemory

# 优化后
# ✅ 通过 URIRouter 调用
async def get_memory_context(self, task_id: str) -> dict:
    router = get_uri_router()
    result = await router.route("bos://memory/context", {"task_id": task_id})
    return result
```

**步骤 2: 注册 D-Memory 端点**

```python
# organs/D-Memory/organs/uri_registrar.py

def register_memory_routes(router):
    @router.handle("bos://memory/context")
    async def get_context(params: dict) -> dict:
        holo = HoloMemory()
        return holo.get_task_context(params.get("task_id"))
```

---

### 方案 D: 建立能量流动的同步/异步边界 (中优先级)

#### 问题

能量扣费/奖励的时序不明确。

#### 实施方案

```python
# organs/D-Economy/organs/metabolism.py

class MetabolismConfig:
    """能量流动配置"""

    # EU 扣费: 同步 (任务执行前必须确认)
    CHARGE_MODE_SYNC = "sync"

    # Nectar 奖励: 异步 (任务完成后触发)
    REWARD_MODE_ASYNC = "async"

    # 能量危机: 事件驱动
    CRISIS_MODE_EVENT = "event"

class Metabolism:
    async def charge_for_task(self, task: Task) -> bool:
        """同步扣费 - 任务执行前必须确认"""
        # 1. 查询余额
        balance = self._ledger.get_balance(task.agent_id)

        # 2. 计算成本
        cost = self._calculate_cost(task)

        # 3. 余额不足则拒绝
        if balance < cost:
            # 触发能量危机事件
            await self._publish_crisis_event(task.agent_id, balance, cost)
            return False

        # 4. 同步扣费
        self._ledger.debit(task.agent_id, cost)
        return True

    async def reward_for_completion(self, task: Task, quality: float):
        """异步奖励 - 任务完成后触发"""
        # 奖励通过事件队列异步处理
        event = BosEvent(
            event_type=EventType.ENERGY_CHARGED,
            source="execution",
            target="economy",
            payload={
                "agent_id": task.agent_id,
                "quality": quality,
                "task_id": task.id,
            }
        )
        await get_event_bus().publish(event)
```

---

## 三、实施路线图

### Phase 1: 基础设施 (第1周)

| 任务 | 文件 | 负责人 | 验收标准 |
|------|------|--------|----------|
| 创建 EventBus | `nucleus/Z-Microkernel/organs/event_bus.py` | - | 单元测试通过 |
| 定义 EventType 枚举 | 同上 | - | 覆盖所有核心事件 |
| 集成到 BaseMembrane | `nucleus/Z-Microkernel/organs/base_membrane.py` | - | 可订阅/发布事件 |

### Phase 2: 解耦 D-Gateway (第2周)

| 任务 | 文件 | 负责人 | 验收标准 |
|------|------|--------|----------|
| 修改 uri_registrar | `D-Gateway/organs/uri_registrar.py` | - | 通过事件总线通信 |
| 添加 D-Memory 事件订阅 | `D-Memory/organs/holo_memory.py` | - | 可接收 gateway 事件 |
| 端到端测试 | - | - | memory/sync 正常工作 |

### Phase 3: 解耦 D-Execution (第3周)

| 任务 | 文件 | 负责人 | 验收标准 |
|------|------|--------|----------|
| 替换直接导入 | `D-Execution/organs/engine/hatcher.py` | - | 无直接 D-Memory 导入 |
| 替换直接导入 | `D-Execution/organs/swarm_lifecycle_manager.py` | - | 无直接 D-Memory 导入 |
| 注册 BOS-URI 端点 | `D-Memory/organs/uri_registrar.py` | - | 覆盖所有调用场景 |

### Phase 4: 知识闭环 (第4周)

| 任务 | 文件 | 负责人 | 验收标准 |
|------|------|--------|----------|
| 创建 MemoryExcretionBridge | `D-Memory/organs/memory_excretion_bridge.py` | - | 新模块创建 |
| 实现过期回调 | `holo_memory.py` | - | 可触发过期事件 |
| 实现蒸馏回调 | `D-Excretion/organs/knowledge_distiller.py` | - | 可接收蒸馏请求 |
| 端到端测试 | - | - | 过期记忆自动蒸馏 |

### Phase 5: 能量边界 (第5周)

| 任务 | 文件 | 负责人 | 验收标准 |
|------|------|--------|----------|
| 定义 MetabolismConfig | `D-Economy/organs/metabolism.py` | - | 明确同步/异步边界 |
| 实现同步扣费 | 同上 | - | 任务执行前扣费 |
| 实现异步奖励 | 同上 | - | 任务完成后奖励 |
| 能量危机事件 | 同上 | - | 余额不足触发事件 |

---

## 四、风险与回滚

### 风险评估

| 风险 | 影响 | 概率 | 缓解措施 |
|------|------|------|----------|
| 事件总线性能瓶颈 | 高 | 低 | 本地队列 + 异步处理 |
| 循环依赖引入 | 高 | 中 | 静态分析工具检测 |
| 旧代码兼容 | 中 | 中 | 保留原有接口，渐进迁移 |

### 回滚计划

每个 Phase 完成后：
1. 运行完整测试套件
2. 性能基准对比
3. 如有问题，通过 Feature Flag 回退

---

## 五、验收标准

### 5.1 技术验收

- [ ] 无 L2 → L3 直接依赖
- [ ] 事件总线延迟 < 10ms
- [ ] 所有原有 BOS-URI 接口兼容

### 5.2 功能验收

- [ ] 知识生命周期闭环
- [ ] 能量流动时序明确
- [ ] D-Governance 可观测

### 5.3 性能验收

- [ ] 事件处理吞吐量 > 1000/s
- [ ] 端到端延迟增加 < 5%

---

## 六、附录

### A. 事件类型定义

```python
class EventType(Enum):
    # 记忆域
    MEMORY_WRITTEN = "memory.written"
    MEMORY_READ = "memory.read"
    MEMORY_EXPIRED = "memory.expired"
    MEMORY_CONSOLIDATED = "memory.consolidated"

    # 执行域
    TASK_SUBMITTED = "task.submitted"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"

    # 经济域
    ENERGY_CHARGED = "energy.charged"
    ENERGY_DEBITED = "energy.debited"
    ENERGY_CRISIS = "energy.crisis"

    # 排泄域
    DISTILLATION_REQUESTED = "distillation.requested"
    DISTILLATION_COMPLETED = "distillation.completed"

    # 监控域
    METRIC_RECORDED = "metric.recorded"
    ALERT_TRIGGERED = "alert.triggered"
```

### B. 相关文件清单

```
修改文件:
- nucleus/Z-Microkernel/organs/event_bus.py (新增)
- organs/D-Gateway/organs/uri_registrar.py
- organs/D-Memory/organs/holo_memory.py
- organs/D-Memory/organs/memory_excretion_bridge.py (新增)
- organs/D-Execution/organs/engine/hatcher.py
- organs/D-Execution/organs/swarm_lifecycle_manager.py
- organs/D-Economy/organs/metabolism.py

测试文件:
- tests/unit/organs/test_event_bus.py (新增)
- tests/integration/test_memory_lifecycle.py (新增)
```
