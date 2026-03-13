---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for 26-universal-synapse-architecture-complete.md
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
**参考文档**:
- `AGENTS.md` - 智能体生存指南
- `MEMORY/2026-03-04-universal-synapse-architecture-integration.md` - 整合报告
- `docs/25-architecture-verification.md` - 架构验证报告
