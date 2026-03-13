---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 26-universal-synapse-architecture-complete.md'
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



# Universal Synapse Architecture 完整实现文档

**版本**: 1.0.0
**日期**: 2026-03-04
**状态**: ✅ 生产就绪

---

## 1. 架构总览

Universal Synapse Architecture (通用突触架构) 是B-OS的核心执行层，提供：

- **统一Worker接口** - 所有Worker实现ISynapseWorker接口
- **消息总线** - MessageEnvelope标准消息格式
- **动态发现** - 运行时Worker注册和发现
- **智能路由** - 基于EU预算和能力的任务分发
- **能量代谢** - EU预算追踪和限制

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      UNIVERSAL SYNAPSE ARCHITECTURE                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     WORKER ECOSYSTEM                                 │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐              │   │
│  │  │ Internal │ │  Cli     │ │   Hitl   │ │  Sensor  │  ...         │   │
│  │  │   LLM    │ │  Avatar  │ │  Worker  │ │  Worker  │              │   │
│  │  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘              │   │
│  │       │            │            │            │                     │   │
│  │       └────────────┴────────────┴────────────┘                     │   │
│  │                    ISynapseWorker Interface                        │   │
│  └────────────────────────────────┬───────────────────────────────────┘   │
│                                   │                                         │
│  ┌────────────────────────────────▼───────────────────────────────────┐   │
│  │                    MESSAGE BUS LAYER                               │   │
│  │        bos_agent_router_bridge.py (SQLite-backed)                  │   │
│  │  - agent_send_envelope() / agent_receive_envelopes()               │   │
│  │  - MessageEnvelope: type, payload, eu_budget, ttl, context_hash   │   │
│  └────────────────────────────────┬───────────────────────────────────┘   │
│                                   │                                         │
│  ┌────────────────────────────────▼───────────────────────────────────┐   │
│  │                 ORCHESTRATION LAYER                                │   │
│  │  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │   │
│  │  │  Agent         │  │  Synapse       │  │  Synapse       │       │   │
│  │  │  Orchestrator  │  │  Registry      │  │  Router        │       │   │
│  │  │  (Symphony)    │  │  (Discovery)   │  │  (Routing)     │       │   │
│  │  └────────────────┘  └────────────────┘  └────────────────┘       │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Worker类型

### 2.1 InternalLlmWorker

**用途**: 低成本内部LLM执行
**文件**: `organs/D-Execution/organs/engine/internal_llm_worker.py`

```python
worker = InternalLlmWorker(
    agent_id="internal_llm_01",
    persona="You are a helpful AI assistant.",
    capabilities=["llm", "text_generation", "code"],
)
worker.run()
```

**特性**:
- Cost Class: `low` (50 EU max)
- Mode: `active`
- 继承: `AgentDaemonBase + ISynapseWorker`
- 自动注册到 `SynapseRegistry`

### 2.2 CliAvatarWorker

**用途**: 外部CLI工具包装器 (claude-code, aider等)
**文件**: `organs/D-Execution/organs/engine/cli_avatar_worker.py`

```python
worker = CliAvatarWorker(
    worker_id="cli_avatar_01",
    cli_command=["claude", "-p"],
    persona="You are an external CLI agent.",
    capabilities=["cli", "external", "code"],
)
worker.start()
```

**特性**:
- Cost Class: `medium` (300 EU max)
- Mode: `passive`
- 异步轮询消息总线
- 支持Context注入

### 2.3 HitlWorker (NEW)

**用途**: Human-In-The-Loop人机交互
**文件**: `organs/D-Execution/organs/engine/hitl_worker.py`

```python
worker = HitlWorker(
    agent_id="hitl_gate_01",
    persona="You are a human approval gateway.",
    capabilities=["human.approval", "human.input"],
)
worker.run()
```

**特性**:
- Cost Class: `high` (100 EU max)
- Mode: `active`
- 提示人类输入
- 支持"reject"拒绝任务

### 2.4 SensorWorker (NEW)

**用途**: 文件系统事件监控
**文件**: `organs/D-Execution/organs/engine/sensor_worker.py`

```python
worker = SensorWorker(
    agent_id="sensor_fs_01",
    persona="You are a file system sensor.",
    capabilities=["sensor.fs", "event.emitter"],
    watch_dir="/path/to/watch",
)
worker.run()
```

**特性**:
- Cost Class: `low` (10 EU max)
- Mode: `active`
- 后台线程监控目录
- 自动发送EVENT信封

---

## 3. 消息总线API

### 3.1 发送MessageEnvelope

```python
from bos_agent_router_bridge import agent_send_envelope
from nucleus.interfaces.synapse import MessageEnvelope

envelope = MessageEnvelope(
    source="my_agent",
    target="target_worker",
    type="COMMAND",  # or "EVENT", "RESPONSE"
    payload={
        "content": "Task description",
        "summary": "Brief summary"
    },
    eu_budget=50.0,
    ttl=300,  # 5 minutes
    context_hash="abc123"
)

msg_id = agent_send_envelope(envelope)
```

### 3.2 接收MessageEnvelopes

```python
from bos_agent_router_bridge import agent_receive_envelopes

envelopes = agent_receive_envelopes(target="my_agent")
for env in envelopes:
    print(f"From: {env.source}")
    print(f"Type: {env.type}")
    print(f"Payload: {env.payload}")
    print(f"EU Budget: {env.eu_budget}")
```

---

## 4. 动态发现与路由

### 4.1 SynapseRegistry

**用途**: 运行时Worker注册和发现

```python
from synapse_registry import get_synapse_registry

registry = get_synapse_registry()

# 注册Worker (Worker自动完成)
# synapse_id = registry.register(worker_instance)

# 发现Workers
matches = registry.discover(
    required_capabilities=["llm", "code"],
    cost_class="low",
    min_eu_budget=50.0
)

# 选择最佳Worker
best = registry.select_for_task(
    task_type="code_generation",
    eu_budget=100.0,
    strategy="cost_optimized"  # or "performance", "round_robin"
)
```

### 4.2 SynapseRouter

**用途**: 智能任务路由

```python
from synapse_router import get_synapse_router

router = get_synapse_router()

# 路由任务
success, result = router.route(
    envelope=message_envelope,
    task_type="code_generation"
)

# 结果:
# {
#     "status": "dispatched",
#     "synapse_id": "syn_low_abc123",
#     "receipt_id": "uuid",
#     "estimated_eu": 50.0
# }
```

### 4.3 内置路由规则

| 任务类型 | 必需能力 | 策略 | 超时 |
|----------|----------|------|------|
| `llm_quick_query` | llm, text_generation | COST_OPTIMIZED | 30s |
| `code_generation` | llm, code | PERFORMANCE | 120s |
| `external_cli_task` | cli, external | CAPABILITY_MATCH | 300s |
| `symphony_orchestration` | orchestration | PERFORMANCE | 600s |

---

## 5. EU代谢系统

### 5.1 Worker EU预算

每个Worker有自己的EU预算和消耗追踪：

```python
class MyWorker(AgentDaemonBase, ISynapseWorker):
    def __init__(self, ...):
        super().__init__(...)
        self.current_eu = 100.0  # 初始预算

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        # 验证EU预算
        if envelope.eu_budget > self.describe().max_eu_budget:
            raise ValueError("EU budget exceeds maximum")

        if self.current_eu < envelope.eu_budget:
            raise ValueError(f"Insufficient EU: need {envelope.eu_budget}")

        # 扣除EU
        self.current_eu -= envelope.eu_budget

        return Receipt(
            envelope_id=envelope.id,
            estimated_eu=envelope.eu_budget
        )
```

### 5.2 Worker EU配置

| Worker | Max EU | Cost Class |
|--------|--------|------------|
| InternalLlmWorker | 50 | low |
| CliAvatarWorker | 300 | medium |
| HitlWorker | 100 | high |
| SensorWorker | 10 | low |

---

## 6. 使用模式

### 6.1 模式1: 直接使用Worker

```python
from internal_llm_worker import InternalLlmWorker

worker = InternalLlmWorker(
    agent_id="llm_01",
    persona="AI assistant",
    capabilities=["llm"]
)
worker.run()  # 阻塞运行
```

### 6.2 模式2: 通过编排器分配任务

```python
from agent_orchestrator import ArterialOrchestrator

orchestrator = ArterialOrchestrator()
vision_id = orchestrator.receive_vision("Implement feature X")
await orchestrator.execute_symphony(vision_id)
```

### 6.3 模式3: 动态路由

```python
from synapse_router import get_synapse_router
from nucleus.interfaces.synapse import MessageEnvelope

router = get_synapse_router()

envelope = MessageEnvelope(
    target="synapse_pool",
    type="COMMAND",
    payload={"content": "Generate Python code"},
    eu_budget=100.0
)

success, result = router.route(envelope, task_type="code_generation")
```

### 6.4 模式4: 角色执行

```python
from role_execution_engine import SimpleRoleExecutor

executor = SimpleRoleExecutor()
session_id = executor.login("developer", eu_budget=200)

result = executor.execute(
    session_id,
    "Implement a REST API",
    task_type="code_generation"
)

executor.logout(session_id)
```

---

## 7. 演示脚本

### 7.1 HITL Worker演示

```bash
python3 bin/examples/run_hitl_worker_demo.py
```

演示人机交互流程，自动模拟输入"approve"。

### 7.2 Sensor Worker演示

```bash
python3 bin/examples/run_sensor_worker_demo.py
```

演示文件监控和EVENT信封发送。

### 7.3 Metabolism演示

```bash
python3 bin/examples/run_metabolism_demo.py
```

演示EU预算不足时的任务拒绝。

### 7.4 Synapse Registry演示

```bash
python3 demos/synapse_registry_demo.py
```

演示动态注册、发现和智能路由。

---

## 8. 文件清单

### 核心接口
- `nucleus/interfaces/synapse.py` - ISynapseWorker, MessageEnvelope, AgentCard, Receipt

### Worker实现
- `organs/D-Execution/organs/engine/internal_llm_worker.py` - LLM Worker
- `organs/D-Execution/organs/engine/cli_avatar_worker.py` - CLI Avatar Worker
- `organs/D-Execution/organs/engine/hitl_worker.py` - HITL Worker
- `organs/D-Execution/organs/engine/sensor_worker.py` - Sensor Worker

### 消息总线
- `nucleus/Z-Microkernel/organs/bos_agent_router_bridge.py` - MessageEnvelope总线

### 编排与路由
- `organs/D-Execution/organs/agent_orchestrator.py` - Symphony编排器
- `nucleus/Z-Microkernel/organs/synapse_registry.py` - 动态注册/发现
- `nucleus/Z-Microkernel/organs/synapse_router.py` - 智能路由
- `organs/D-Execution/organs/engine/role_execution_engine.py` - 角色执行

### 演示脚本
- `bin/examples/run_hitl_worker_demo.py`
- `bin/examples/run_sensor_worker_demo.py`
- `bin/examples/run_metabolism_demo.py`
- `demos/synapse_registry_demo.py`

### 测试
- `tests/test_synapse_registry.py` - Registry单元测试

---

## 9. 故障排除

### 9.1 ImportError

**问题**: 无法导入synapse_registry或其他模块

**解决**: 确保路径正确设置

```python
import sys
sys.path.insert(0, "nucleus/Z-Microkernel/organs")
from synapse_registry import get_synapse_registry
```

### 9.2 EU预算拒绝

**问题**: Task被拒绝，EU不足

**解决**: 增加envelope.eu_budget或减少Worker消耗

```python
envelope = MessageEnvelope(
    ...,
    eu_budget=100.0  # 增加预算
)
```

### 9.3 消息未送达

**问题**: Worker未收到消息

**检查**:
1. Worker已启动并注册
2. target字段匹配Worker ID
3. 消息状态为"pending"

```python
# 检查消息状态
import sqlite3
conn = sqlite3.connect("messages.db")
rows = conn.execute("SELECT * FROM messages WHERE target=?", ("worker_id",)).fetchall()
```

---

## 10. 后续增强

### 10.1 计划功能
- [ ] Worker自动扩缩容
- [ ] 基于历史的路由优化
- [ ] 跨节点Worker发现
- [ ] EU市场交易机制

### 10.2 扩展Worker类型
- [ ] DatabaseWorker - 数据库操作
- [ ] ApiWorker - REST API调用
- [ ] WebhookWorker - Webhook接收
- [ ] ScheduleWorker - 定时任务

---

## 11. 总结

Universal Synapse Architecture现已**完全实现**，提供：

✅ **4种Worker类型** - LLM、CLI、HITL、Sensor
✅ **统一消息格式** - MessageEnvelope
✅ **动态发现** - SynapseRegistry
✅ **智能路由** - SynapseRouter
✅ **能量代谢** - EU预算追踪
✅ **完整编排** - Symphony协议

架构已验证通过所有演示脚本和单元测试，可投入生产使用。

---

**参考文档**:
- `AGENTS.md` - 智能体生存指南
- `MEMORY/2026-03-04-universal-synapse-architecture-integration.md` - 整合报告
- `docs/25-architecture-verification.md` - 架构验证报告
