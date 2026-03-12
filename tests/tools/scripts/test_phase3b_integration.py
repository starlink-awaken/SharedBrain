#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Phase3b Integration ≡ Test
# 内涵 ≝ {Test, Phase3b, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPhase3bIntegration)}
# 功能 ⊢ {Test_Phase3b, Phase3b_Integration, Integration_Init}
# =============================================================================

"""
Phase 3b: 核心功能集成测试

测试范围：
1. Policy Gradient 算法（强化学习）
2. MAML 优化循环（元学习）
3. RAFT 共识协议（同步引擎）
4. 知识分支管理（版本控制）
5. 语义推理能力（知识提取）
6. 上下文感知映射（映射引擎）
"""

import sys
from pathlib import Path

import pytest

# 设置路径
ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Spore" / "init"))


import numpy as np


def run_test(name, func):
    """运行测试"""
    print(f"\n📋 Test: {name}")
    print("-" * 60)
    try:
        func()
        print("✅ PASSED")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"❌ FAILED: {str(e)}")
        import traceback

        traceback.print_exc()
        return False


# ==================== 测试 1: Policy Gradient ====================
print("\n" + "=" * 60)
print("Testing Policy Gradient (Reinforcement Learning)")
print("=" * 60)


def test_policy_gradient():
    """测试 Policy Gradient 算法"""
    import importlib.util

    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "reinforcement_learning_engine",
        str(ROOT / "organs" / "D-Genesis" / "organs" / "reinforcement_learning_engine.py"),
    )
    rl_engine = importlib.util.module_from_spec(spec)
    sys.modules["reinforcement_learning_engine"] = rl_engine
    spec.loader.exec_module(rl_engine)

    ReinforcementLearningEngine = rl_engine.ReinforcementLearningEngine

    # 创建引擎
    engine = ReinforcementLearningEngine(
        metadata_path="organs/D-Genesis/organs/reinforcement_learning_engine.py"
    )

    # 注册 Policy Gradient 任务
    engine.register_task(
        task_id="pg_task",
        state_space=["state"],
        action_space=["action_a", "action_b"],
        learning_rate=0.01,
        discount_factor=0.99,
        epsilon=0.0,  # Policy Gradient 不使用 epsilon-greedy
        algorithm="policy_gradient",
    )

    # 添加经验
    for i in range(20):
        state = {"state": i}
        action = "action_a" if i % 2 == 0 else "action_b"
        reward = 1.0 if i % 2 == 0 else -1.0
        next_state = {"state": i + 1}
        done = i == 19

        engine.add_experience("pg_task", state, action, reward, next_state, done)

    # 训练
    result = engine.train_from_buffer("pg_task")
    print(f"  📊 Training result: {result}")

    # 选择动作
    action = engine.select_action("pg_task", {"state": 0})
    print(f"  📊 Selected action: {action}")

    # 统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert result["status"] == "success", "Training failed"
    assert stats["policy_gradient_tasks"] == 1, "Policy Gradient task not registered"


run_test("Policy Gradient", test_policy_gradient)

# ==================== 测试 2: MAML 优化循环 ====================
print("\n" + "=" * 60)
print("Testing MAML Optimization Loop (Meta-Learning)")
print("=" * 60)


def test_maml_optimization():
    """测试 MAML 优化循环"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "meta_learning_engine",
        str(ROOT / "organs" / "D-Genesis" / "organs" / "meta_learning_engine.py"),
    )
    meta_engine = importlib.util.module_from_spec(spec)
    sys.modules["meta_learning_engine"] = meta_engine
    spec.loader.exec_module(meta_engine)

    MetaLearningEngine = meta_engine.MetaLearningEngine

    # 创建引擎
    engine = MetaLearningEngine(metadata_path="organs/D-Genesis/organs/meta_learning_engine.py")

    # 注册元策略
    engine.register_meta_policy(
        policy_id="maml_policy",
        input_dim=10,
        output_dim=2,
        meta_lr=0.01,
        inner_lr=0.1,
        inner_steps=5,
    )

    # 创建任务分布
    tasks = []
    for _i in range(5):
        support_set = [
            {"features": np.random.randn(10), "label": np.random.randn(2)} for _ in range(5)
        ]
        query_set = [
            {"features": np.random.randn(10), "label": np.random.randn(2)} for _ in range(3)
        ]
        tasks.append(engine.create_task(support_set, query_set))

    # 注册任务分布
    distribution_id = engine.register_distribution("maml_distribution", tasks)

    # 元训练（MAML 优化循环）
    result = engine.meta_train(
        policy_id="maml_policy", distribution_id=distribution_id, epochs=10, batch_size=3
    )
    print(f"  📊 Meta training result: {result}")

    # 统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert result["status"] == "success", "Meta training failed"
    assert "best_loss" in result, "Best loss not in result"
    assert "converged" in result, "Convergence status not in result"


run_test("MAML Optimization", test_maml_optimization)

# ==================== 测试 3: RAFT 共识协议 ====================
print("\n" + "=" * 60)
print("Testing RAFT Consensus Protocol (Sync Engine)")
print("=" * 60)


def test_raft_consensus():
    """测试 RAFT 共识协议"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "sync_engine", str(ROOT / "organs" / "D-Memory" / "organs" / "sync_engine.py")
    )
    sync_engine = importlib.util.module_from_spec(spec)
    sys.modules["sync_engine"] = sync_engine
    spec.loader.exec_module(sync_engine)

    SyncEngine = sync_engine.SyncEngine

    # 创建引擎
    engine = SyncEngine(metadata_path="organs/D-Memory/organs/sync_engine.py")

    # 启动选举
    elected = engine.start_election()
    print(f"  📊 Election result: {elected}")

    # 发送心跳
    heartbeat = engine.send_heartbeat()
    print(f"  📊 Heartbeat sent: {heartbeat}")

    # 同步知识
    knowledge = {
        "entities": [{"entity_id": "e1", "type": "Person", "name": "Alice"}],
        "relations": [{"relation_id": "r1", "type": "knows", "source": "e1", "target": "e2"}],
    }
    result = engine.sync_knowledge("D-Execution", "D-Memory", knowledge)
    print(f"  📊 Sync result: {result}")

    # 统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert elected, "Election failed"
    assert result["consensus_achieved"], "Consensus not achieved"
    assert stats["node_role"] == "leader", "Node is not leader"


run_test("RAFT Consensus", test_raft_consensus)

# ==================== 测试 4: 知识分支管理 ====================
print("\n" + "=" * 60)
print("Testing Branch Management (Version Control)")
print("=" * 60)


def test_branch_management():
    """测试知识分支管理"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "version_control", str(ROOT / "organs" / "D-Memory" / "organs" / "version_control.py")
    )
    vc = importlib.util.module_from_spec(spec)
    sys.modules["version_control"] = vc
    spec.loader.exec_module(vc)

    VersionControl = vc.VersionControl

    # 创建版本控制
    vc = VersionControl(metadata_path="organs/D-Memory/organs/version_control.py")

    # 创建主分支版本
    v1 = vc.create_version(
        entity_id="entity1", content={"name": "Alice", "age": 30}, created_by="system"
    )
    print(f"  📊 Version 1: {v1}")

    # 创建分支
    branch_id = vc.create_branch("feature_branch")
    print(f"  📊 Branch created: {branch_id}")

    # 在分支上创建版本
    v2 = vc.create_version(
        entity_id="entity1",
        content={"name": "Alice", "age": 31},
        created_by="user",
        branch_id=branch_id,
    )
    print(f"  📊 Version 2 (branch): {v2}")

    # 合并分支
    merge_result = vc.merge_branch(branch_id, "main")
    print(f"  📊 Merge result: {merge_result}")

    # 统计
    stats = vc.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert stats["total_branches"] == 1, "Branch not created"
    assert stats["total_merges"] == 1, "Merge not performed"


run_test("Branch Management", test_branch_management)

# ==================== 测试 5: 语义推理能力 ====================
print("\n" + "=" * 60)
print("Testing Semantic Reasoning (Knowledge Extractor)")
print("=" * 60)


@pytest.mark.ollama
def test_semantic_reasoning():
    """测试语义推理能力"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "knowledge_extractor",
        str(ROOT / "organs" / "D-Execution" / "organs" / "knowledge_extractor.py"),
    )
    extractor = importlib.util.module_from_spec(spec)
    sys.modules["knowledge_extractor"] = extractor
    spec.loader.exec_module(extractor)

    KnowledgeExtractor = extractor.KnowledgeExtractor

    # 创建提取器
    extractor = KnowledgeExtractor(metadata_path="organs/D-Execution/organs/knowledge_extractor.py")

    # 提取知识
    text = (
        "Alice works for Google Inc, which is located in Mountain View. Bob is a partner of Alice."
    )
    result = extractor.extract_from_text(text, "D-Execution")
    print(f"  📊 Extraction result: {result}")

    # 检查推理结果
    inferences = result.get("inferences", [])
    print(f"  📊 Inferences: {len(inferences)}")
    for inference in inferences:
        print(f"    - {inference['type']}: {inference['content']}")

    # 统计
    stats = extractor.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert len(result["entities"]) > 0, "No entities extracted"
    assert len(result["relations"]) > 0, "No relations extracted"
    assert len(result["inferences"]) > 0, "No inferences made"


run_test("Semantic Reasoning", test_semantic_reasoning)

# ==================== 测试 6: 上下文感知映射 ====================
print("\n" + "=" * 60)
print("Testing Context-Aware Mapping (Mapping Engine)")
print("=" * 60)


def test_context_aware_mapping():
    """测试上下文感知映射"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "mapping_engine", str(ROOT / "organs" / "D-Execution" / "organs" / "mapping_engine.py")
    )
    mapper = importlib.util.module_from_spec(spec)
    sys.modules["mapping_engine"] = mapper
    spec.loader.exec_module(mapper)

    MappingEngine = mapper.MappingEngine

    # 创建映射引擎
    mapper = MappingEngine(metadata_path="organs/D-Execution/organs/mapping_engine.py")

    # 创建映射（带上下文）
    source_entities = [{"entity_id": "e1", "type": "Person", "text": "Alice"}]
    source_relations = [{"relation_id": "r1", "type": "works_for", "source": "e1", "target": "e2"}]

    context = {"confidence_boost": 0.1, "domain_similarity": 0.8}

    mapping_id = mapper.create_mapping(
        source_domain="D-Execution",
        target_domain="D-Memory",
        source_knowledge={"entities": source_entities, "relations": source_relations},
        target_knowledge={},
        context=context,
    )
    print(f"  📊 Mapping created: {mapping_id}")

    # 获取映射详情
    mapping_details = mapper.get_mapping(mapping_id)
    print(f"  📊 Mapping details: {mapping_details}")

    # 统计
    stats = mapper.get_statistics()
    print(f"  📊 Statistics: {stats}")

    assert mapping_details["avg_confidence"] > 0, "Confidence too low"
    assert stats["total_mappings"] == 1, "Mapping not created"


run_test("Context-Aware Mapping", test_context_aware_mapping)

# ==================== 测试总结 ====================
print("\n" + "=" * 60)
print("📊 Test Summary")
print("=" * 60)
print("  All Phase 3b tests completed!")
print("  Testing advanced features:")
print("    ✓ Policy Gradient algorithm")
print("    ✓ MAML optimization loop")
print("    ✓ RAFT consensus protocol")
print("    ✓ Knowledge branch management")
print("    ✓ Semantic reasoning")
print("    ✓ Context-aware mapping")

print("\n" + "=" * 60)
print("Phase 3b Core Feature Integration Testing Complete")
print("=" * 60)
