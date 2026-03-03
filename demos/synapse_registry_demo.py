#!/usr/bin/env python3
"""
=============================================================================
Synapse Registry & Role Execution Demo
=============================================================================

演示内容:
1. 动态突触注册/发现
2. 基于EU预算的智能路由
3. 角色执行引擎的使用
4. 多突触类型协同工作

运行: python demos/synapse_registry_demo.py
=============================================================================
"""

import os
import sys
import time
from pathlib import Path

# Setup paths
BOS_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "interfaces"))
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs" / "engine"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Gateway" / "mcp_server"))

print("=" * 70)
print("🧠 B-OS Synapse Registry & Role Execution Demo")
print("=" * 70)

# =============================================================================
# Step 1: Import Core Components
# =============================================================================
print("\n📦 Step 1: Importing Core Components...")

try:
    from synapse import MessageEnvelope, Receipt
    from synapse_registry import get_synapse_registry, SynapseStatus
    from synapse_router import get_synapse_router, RoutingStrategy
    from role_execution_engine import get_role_execution_engine, SimpleRoleExecutor
    print("   ✅ Core components imported")
except ImportError as e:
    print(f"   ❌ Import error: {e}")
    sys.exit(1)

# =============================================================================
# Step 2: Mock Synapse Workers
# =============================================================================
print("\n🤖 Step 2: Creating Mock Synapse Workers...")

from synapse import ISynapseWorker, AgentCard

class MockLlmSynapse(ISynapseWorker):
    """模拟低成本LLM突触"""
    def __init__(self, name: str):
        self.name = name
        self.task_count = 0

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["llm", "text_generation", "summarization"],
            cost_class="low",
            mode="active",
            max_eu_budget=50.0
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        self.task_count += 1
        print(f"   📝 [{self.name}] Accepted task: {envelope.payload.get('content', '')[:50]}...")
        return Receipt(
            envelope_id=envelope.id,
            status="accepted",
            estimated_eu=10.0
        )

    def heartbeat(self) -> dict:
        return {"healthy": True, "tasks": self.task_count}


class MockCodeSynapse(ISynapseWorker):
    """模拟代码生成突触（中等成本）"""
    def __init__(self, name: str):
        self.name = name
        self.task_count = 0

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["llm", "code", "code_generation", "debugging"],
            cost_class="medium",
            mode="active",
            max_eu_budget=200.0
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        self.task_count += 1
        print(f"   💻 [{self.name}] Accepted code task: {envelope.payload.get('content', '')[:50]}...")
        return Receipt(
            envelope_id=envelope.id,
            status="accepted",
            estimated_eu=50.0
        )

    def heartbeat(self) -> dict:
        return {"healthy": True, "tasks": self.task_count}


class MockExternalCliSynapse(ISynapseWorker):
    """模拟外部CLI突触（高成本，被动模式）"""
    def __init__(self, name: str):
        self.name = name
        self.task_count = 0

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["cli", "external", "shell", "system"],
            cost_class="high",
            mode="passive",
            max_eu_budget=500.0
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        self.task_count += 1
        print(f"   🖥️  [{self.name}] Accepted external task: {envelope.payload.get('content', '')[:50]}...")
        return Receipt(
            envelope_id=envelope.id,
            status="accepted",
            estimated_eu=100.0
        )

    def heartbeat(self) -> dict:
        return {"healthy": True, "tasks": self.task_count}


# 创建突触实例
llm_synapse_1 = MockLlmSynapse("FastLLM-01")
llm_synapse_2 = MockLlmSynapse("FastLLM-02")
code_synapse = MockCodeSynapse("CodeGen-01")
external_synapse = MockExternalCliSynapse("ExternalCLI-01")

print("   ✅ Created 4 mock synapses")

# =============================================================================
# Step 3: Dynamic Registration
# =============================================================================
print("\n📝 Step 3: Dynamic Registration...")

# 使用内存数据库进行演示
registry = get_synapse_registry(db_path=":memory:")

# 注册所有突触
synapse_ids = {
    "llm_1": registry.register(llm_synapse_1),
    "llm_2": registry.register(llm_synapse_2),
    "code": registry.register(code_synapse),
    "external": registry.register(external_synapse),
}

print(f"   ✅ Registered {len(synapse_ids)} synapses:")
for key, sid in synapse_ids.items():
    print(f"      • {key}: {sid}")

# =============================================================================
# Step 4: Discovery Demo
# =============================================================================
print("\n🔍 Step 4: Synapse Discovery...")

# 发现所有低成本突触
print("   Finding all 'low' cost synapses:")
low_cost = registry.discover(cost_class="low")
for s in low_cost:
    print(f"      • {s.synapse_id}: {s.agent_card.capabilities}")

# 发现具有代码能力的突触
print("   Finding synapses with 'code' capability:")
code_capable = registry.discover(required_capabilities=["code"])
for s in code_capable:
    print(f"      • {s.synapse_id}: cost_class={s.agent_card.cost_class}")

# 发现满足最小EU预算的突触
print("   Finding synapses with min EU budget 100:")
high_budget = registry.discover(min_eu_budget=100)
for s in high_budget:
    print(f"      • {s.synapse_id}: max_eu={s.agent_card.max_eu_budget}")

# =============================================================================
# Step 5: Intelligent Routing
# =============================================================================
print("\n🚦 Step 5: Intelligent Routing...")

# Note: Must use the same registry instance for router
from synapse_router import SynapseRouter
router = SynapseRouter(registry=registry)

# 任务1: 简单查询 (低成本)
print("   Task 1: Simple query (should route to low cost)")
msg1 = MessageEnvelope(
    source="demo",
    target="synapse_pool",
    type="QUERY",
    payload={"content": "Summarize this document briefly", "summary": "Quick summary task"},
    eu_budget=20.0,
    ttl=60
)
success1, result1 = router.route(msg1, task_type="llm_quick_query")
print(f"      Result: {result1}")

# 任务2: 代码生成 (中等成本)
print("   Task 2: Code generation (should route to medium cost)")
msg2 = MessageEnvelope(
    source="demo",
    target="synapse_pool",
    type="CODE",
    payload={"content": "Implement a quicksort function in Python", "summary": "Code generation task"},
    eu_budget=100.0,
    ttl=120
)
success2, result2 = router.route(msg2, task_type="code_generation")
print(f"      Result: {result2}")

# 任务3: 外部任务 (高成本)
print("   Task 3: External CLI task (should route to high cost)")
msg3 = MessageEnvelope(
    source="demo",
    target="synapse_pool",
    type="EXTERNAL",
    payload={"content": "Run system diagnostics", "summary": "External system task"},
    eu_budget=200.0,
    ttl=300
)
success3, result3 = router.route(msg3, task_type="external_cli_task")
print(f"      Result: {result3}")

# =============================================================================
# Step 6: Selection Strategies
# =============================================================================
print("\n🎯 Step 6: Selection Strategies...")

# 成本优化策略
print("   Using COST_OPTIMIZED strategy:")
selected = registry.select_for_task(
    task_type="query",
    eu_budget=50,
    strategy="cost_optimized"
)
if selected:
    print(f"      Selected: {selected.synapse_id} (cost_class={selected.agent_card.cost_class})")

# 性能优先策略
print("   Using PERFORMANCE strategy:")
selected = registry.select_for_task(
    task_type="complex_task",
    eu_budget=300,
    strategy="performance"
)
if selected:
    print(f"      Selected: {selected.synapse_id} (cost_class={selected.agent_card.cost_class})")

# =============================================================================
# Step 7: Role Execution Engine
# =============================================================================
print("\n👤 Step 7: Role Execution Engine...")

# 创建执行引擎，使用相同的注册表
from role_execution_engine import RoleExecutionEngine
engine = RoleExecutionEngine(registry=registry, router=router)
executor = SimpleRoleExecutor()
executor.engine = engine  # 替换为使用相同注册表的引擎

# 登录开发者角色
print("   Logging in as 'developer' role...")
session_id = executor.login("developer", eu_budget=500)
print(f"      Session ID: {session_id}")

# 执行一些任务
print("   Executing tasks:")

result_a = executor.execute(
    session_id,
    "Review this code for potential bugs",
    task_type="llm_quick_query"
)
print(f"      Task A (code review): success={result_a.success}, synapse={result_a.synapse_id}")

result_b = executor.execute(
    session_id,
    "Implement a REST API endpoint",
    task_type="code_generation"
)
print(f"      Task B (code gen): success={result_b.success}, synapse={result_b.synapse_id}")

# 查看会话状态
session_info = executor.engine.get_session_info(session_id)
print(f"      Session tasks: {session_info['task_count']}")
print(f"      Remaining EU: {session_info['eu_budget']}")

# 登出
executor.logout(session_id)
print("   ✅ Logged out")

# =============================================================================
# Step 8: Statistics
# =============================================================================
print("\n📊 Step 8: Registry Statistics...")

all_synapses = registry.list_synapses()
print(f"   Total synapses: {len(all_synapses)}")
for s in all_synapses:
    print(f"      • {s['synapse_id']}: tasks={s['total_tasks']}, status={s['status']}")

routing_stats = router.get_routing_stats()
print(f"   Routing rules: {routing_stats['routing_rules']}")

# =============================================================================
# Step 9: Cleanup
# =============================================================================
print("\n🧹 Step 9: Cleanup...")

# 注销所有突触
for key, sid in synapse_ids.items():
    registry.unregister(sid)
    print(f"   ✅ Unregistered {key}")

print("\n" + "=" * 70)
print("✅ Demo Complete!")
print("=" * 70)
print("""
Summary:
--------
1. ✅ Dynamic synapse registration at runtime
2. ✅ Capability-based discovery with multiple filters
3. ✅ Intelligent routing based on EU budget and task type
4. ✅ Role execution engine with session management
5. ✅ Multiple selection strategies (cost/performance optimized)

Next Steps:
-----------
- Integrate with actual InternalLlmWorker and CliAvatarWorker
- Add health monitoring and circuit breakers
- Implement memory persistence for roles
- Connect to Symphony orchestration
""")
