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
# Demo Federation ≡ Module
# 内涵 ≝ {Demo, Federation}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoFederation)}
# 功能 ⊢ {Demo_Federation, Init_Demo, Validate_Federation}
# =============================================================================

"""
FamilyHiveNetwork + FederatedMemory 演示

运行: python docs/archive/legacy_20260428/demos/demo_federation.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from organs.D_Gateway.organs.family_hive import FamilyHiveNetwork, NodeRole
from organs.D_Memory.organs.federated_memory import FederatedMemory


async def demo_federation():
    """演示联邦网络"""
    print("=" * 60)
    print("FamilyHiveNetwork + FederatedMemory Demo")
    print("=" * 60)

    # 创建3个节点
    print("\n[1] Creating 3 nodes...")
    FamilyHiveNetwork(
        node_id="node-a",
        role=NodeRole.PRIMARY,
        endpoint="ws://localhost:8001"
    )
    memory_a = FederatedMemory("node-a")

    FamilyHiveNetwork(
        node_id="node-b",
        role=NodeRole.SECONDARY,
        endpoint="ws://localhost:8002"
    )
    memory_b = FederatedMemory("node-b")

    FamilyHiveNetwork(
        node_id="node-c",
        role=NodeRole.SECONDARY,
        endpoint="ws://localhost:8003"
    )
    memory_c = FederatedMemory("node-c")

    # 配置信任关系
    print("\n[2] Configuring trust relationships...")
    memory_a.add_sync_peer("node-b", trust_level=0.9)
    memory_a.add_sync_peer("node-c", trust_level=0.7)
    memory_b.add_sync_peer("node-a", trust_level=0.9)
    memory_b.add_sync_peer("node-c", trust_level=0.8)
    memory_c.add_sync_peer("node-a", trust_level=0.7)
    memory_c.add_sync_peer("node-b", trust_level=0.8)

    # 节点A存储知识
    print("\n[3] Node A storing knowledge...")
    memory_a.put("project_context", {
        "name": "SharedBrain",
        "version": "11.0.0",
        "architecture": "7-Chakra"
    }, trust_level=0.9)

    memory_a.put("team_members", [
        {"name": "@Prime", "role": "architect"},
        {"name": "@Architect", "role": "engineer"}
    ], trust_level=0.8)

    # 节点B存储知识
    print("\n[4] Node B storing knowledge...")
    memory_b.put("deployment_config", {
        "cloud": "aws",
        "region": "us-east-1",
        "instances": 5
    }, trust_level=0.9)

    # 模拟同步
    print("\n[5] Simulating network sync...")

    # A -> B
    sync_ab = memory_a.prepare_sync_data("node-b")
    if sync_ab:
        result = memory_b.apply_sync_data(sync_ab)
        print(f"  A -> B: {result['added']} added, {result['conflicts']} conflicts")

    # B -> A
    sync_ba = memory_b.prepare_sync_data("node-a")
    if sync_ba:
        result = memory_a.apply_sync_data(sync_ba)
        print(f"  B -> A: {result['added']} added, {result['conflicts']} conflicts")

    # B -> C
    sync_bc = memory_b.prepare_sync_data("node-c")
    if sync_bc:
        result = memory_c.apply_sync_data(sync_bc)
        print(f"  B -> C: {result['added']} added, {result['conflicts']} conflicts")

    # 验证同步结果
    print("\n[6] Verification...")
    print(f"  Node A entries: {len(memory_a._local_memory.values())}")
    print(f"  Node B entries: {len(memory_b._local_memory.values())}")
    print(f"  Node C entries: {len(memory_c._local_memory.values())}")

    # 检查特定知识
    ctx_a = memory_a.get("project_context")
    ctx_b = memory_b.get("project_context")
    ctx_c = memory_c.get("project_context")

    print(f"\n  project_context in A: {ctx_a is not None}")
    print(f"  project_context in B: {ctx_b is not None}")
    print(f"  project_context in C: {ctx_c is not None}")

    # 演示冲突解决
    print("\n[7] Conflict resolution demo...")

    # A更新知识
    memory_a.put("project_context", {
        "name": "SharedBrain",
        "version": "11.1.0",  # 更新版本
        "architecture": "7-Chakra"
    }, trust_level=0.95)

    # 再次同步
    sync_ab2 = memory_a.prepare_sync_data("node-b")
    if sync_ab2:
        result = memory_b.apply_sync_data(sync_ab2)
        print(f"  A -> B (update): {result['updated']} updated")

    # 验证更新
    ctx_b_updated = memory_b.get("project_context")
    print(f"  Version in B after sync: {ctx_b_updated.get('version')}")

    # 统计
    print("\n[8] Statistics...")
    stats_a = memory_a.get_stats()
    stats_b = memory_b.get_stats()
    stats_c = memory_c.get_stats()

    print(f"  Node A: {stats_a['total_entries']} entries, {stats_a['sync_peers']} peers")
    print(f"  Node B: {stats_b['total_entries']} entries, {stats_b['sync_peers']} peers")
    print(f"  Node C: {stats_c['total_entries']} entries, {stats_c['sync_peers']} peers")

    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(demo_federation())
