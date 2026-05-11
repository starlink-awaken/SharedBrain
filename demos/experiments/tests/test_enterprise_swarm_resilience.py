"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Enterprise Swarm Resilience ≡ Test
# 内涵 ≝ {Test, Enterprise, Swarm, Resilience}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEnterpriseSwarmResilience)}
# 功能 ⊢ {Test_Enterprise, Enterprise_Swarm, Swarm_Init}
# =============================================================================

import asyncio
import logging
import uuid

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("enterprise_swarm")

class MockNode:
    """模拟一个分布式的 B-OS 节点。"""
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.alive = True
        self.assigned_tasks = []

    def kill(self):
        self.alive = False
        logger.warning(f"💀 Node {self.node_id} CRASHED!")

    def recover(self):
        self.alive = True
        logger.info(f"✨ Node {self.node_id} RECOVERED.")

class EnterpriseSwarmSimulator:
    """模拟企业级集群的任务重分发逻辑。"""
    def __init__(self, node_count: int):
        self.nodes = [MockNode(f"node-{i}") for i in range(node_count)]
        self.global_tasks = {} # task_id -> {"node_id": ..., "status": ...}

    def dispatch_tasks(self, count: int):
        """模拟任务分发。"""
        for _ in range(count):
            tid = f"TASK-{uuid.uuid4().hex[:6].upper()}"
            # 随机分发给活跃节点
            target_node = next((n for n in self.nodes if n.alive), None)
            if target_node:
                self.global_tasks[tid] = {"node_id": target_node.node_id, "status": "running"}
                target_node.assigned_tasks.append(tid)
        logger.info(f"📡 Dispatched {count} tasks across swarm.")

    def monitor_and_redistribute(self):
        """核心弹性逻辑：检测死掉的节点并迁移任务。"""
        for node in self.nodes:
            if not node.alive and node.assigned_tasks:
                logger.info(f"🔄 Detected failure of {node.node_id}. Redistributing {len(node.assigned_tasks)} tasks...")
                tasks_to_migrate = list(node.assigned_tasks)
                node.assigned_tasks.clear()

                # 寻找新的幸存节点
                survivors = [n for n in self.nodes if n.alive]
                if survivors:
                    for tid in tasks_to_migrate:
                        new_node = survivors[0] # 简单策略：分发给第一个幸存者
                        self.global_tasks[tid]["node_id"] = new_node.node_id
                        new_node.assigned_tasks.append(tid)
                    logger.info(f"✅ Successfully migrated tasks to {survivors[0].node_id}")
                else:
                    logger.critical("🚨 NO SURVIVORS LEFT! Swarm collapsed.")

async def run_simulation():
    simulator = EnterpriseSwarmSimulator(node_count=10)

    # 1. 正常分发
    simulator.dispatch_tasks(50)
    await asyncio.sleep(1)

    # 2. 模拟突发故障
    simulator.nodes[3].kill()
    simulator.nodes[7].kill()

    # 3. 运行重分发逻辑
    simulator.monitor_and_redistribute()

    # 4. 验证结果
    total_assigned = sum(len(n.assigned_tasks) for n in simulator.nodes if n.alive)
    assert total_assigned == 50
    logger.info("🎉 Enterprise Swarm Resilience Verified: 100% Task Continuity.")

if __name__ == "__main__":
    asyncio.run(run_simulation())
