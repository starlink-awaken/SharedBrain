"""
Phase 3a 基础架构测试
测试所有新创建的组件是否正常工作
"""
import sys
from pathlib import Path
import numpy as np

# 设置路径
ROOT = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Spore" / "init"))

print("=" * 60)
print("🧪 Testing Phase 3a: Basic Architecture")
print("=" * 60)
print(f"📁 BOS_ROOT: {ROOT}")
print()

# 测试计数
total_tests = 0
passed_tests = 0
failed_tests = 0

def test(name: str, func):
    """运行测试"""
    global total_tests, passed_tests, failed_tests
    total_tests += 1
    
    print(f"\n📋 Test {total_tests}: {name}")
    print("-" * 60)
    
    try:
        func()
        passed_tests += 1
        print("✅ PASSED")
        return True
    except Exception as e:
        failed_tests += 1
        print(f"❌ FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

# ==================== 测试 1: Exploration Engine ====================
print("\n" + "=" * 60)
print("Testing Exploration Engine")
print("=" * 60)

def test_exploration_engine():
    """测试探索引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "exploration_engine",
        str(ROOT / "organs" / "D-Genesis" / "organs" / "exploration_engine.py")
    )
    exploration_engine = importlib.util.module_from_spec(spec)
    sys.modules["exploration_engine"] = exploration_engine
    spec.loader.exec_module(exploration_engine)
    
    ExplorationEngine = exploration_engine.ExplorationEngine
    
    engine = ExplorationEngine(
        metadata_path="organs/D-Genesis/organs/exploration_engine.py"
    )
    
    # 注册臂
    engine.register_arm("arm1", initial_value=0.0)
    engine.register_arm("arm2", initial_value=0.0)
    engine.register_arm("arm3", initial_value=0.0)
    
    # 测试 UCB 策略
    engine.set_strategy("ucb")
    for _ in range(10):
        action = engine.select_action()
        reward = np.random.random()  # 随机奖励
        engine.update_reward(action, reward)
    
    stats = engine.get_all_stats()
    print(f"  📊 Total pulls: {stats['total_pulls']}")
    print(f"  📊 Strategy: {stats['strategy']}")
    
    # 测试 Epsilon-Greedy 策略
    engine.set_strategy("epsilon_greedy")
    action = engine.select_action()
    print(f"  📊 Selected action (epsilon-greedy): {action}")
    
    # 测试 Thompson Sampling 策略
    engine.set_strategy("thompson")
    action = engine.select_action()
    print(f"  📊 Selected action (thompson): {action}")
    
    # 获取臂统计
    arm_stats = engine.get_arm_stats("arm1")
    print(f"  📊 Arm 1 stats: {arm_stats}")
    
    assert stats['total_pulls'] > 0, "No pulls recorded"
    assert len(stats['arms']) == 3, "Incorrect number of arms"

test("Exploration Engine", test_exploration_engine)

# ==================== 测试 2: Reinforcement Learning Engine ====================
print("\n" + "=" * 60)
print("Testing Reinforcement Learning Engine")
print("=" * 60)

def test_rl_engine():
    """测试强化学习引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "reinforcement_learning_engine",
        str(ROOT / "organs" / "D-Genesis" / "organs" / "reinforcement_learning_engine.py")
    )
    rl_engine = importlib.util.module_from_spec(spec)
    sys.modules["reinforcement_learning_engine"] = rl_engine
    spec.loader.exec_module(rl_engine)
    
    ReinforcementLearningEngine = rl_engine.ReinforcementLearningEngine
    
    engine = ReinforcementLearningEngine(
        metadata_path="organs/D-Genesis/organs/reinforcement_learning_engine.py"
    )
    
    # 注册任务
    engine.register_task(
        task_id="task1",
        state_space=["state1", "state2"],
        action_space=["action1", "action2"],
        learning_rate=0.1,
        discount_factor=0.95,
        epsilon=0.1
    )
    
    # 添加经验
    for i in range(20):
        state = {"state1": np.random.random()}
        action = "action1" if np.random.random() > 0.5 else "action2"
        reward = np.random.random()
        next_state = {"state1": np.random.random()}
        done = i % 10 == 9
        
        engine.add_experience("task1", state, action, reward, next_state, done)
    
    # 选择动作
    action = engine.select_action("task1", {"state1": 0.5})
    print(f"  📊 Selected action: {action}")
    
    # 获取策略
    policy = engine.get_policy("task1")
    print(f"  📊 Policy: {policy}")
    
    # 获取统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert stats['total_experiences'] > 0, "No experiences recorded"
    assert policy is not None, "Policy is None"

test("Reinforcement Learning Engine", test_rl_engine)

# ==================== 测试 3: Meta-Learning Engine ====================
print("\n" + "=" * 60)
print("Testing Meta-Learning Engine")
print("=" * 60)

def test_meta_learning_engine():
    """测试元学习引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "meta_learning_engine",
        str(ROOT / "organs" / "D-Genesis" / "organs" / "meta_learning_engine.py")
    )
    meta_learning_engine = importlib.util.module_from_spec(spec)
    sys.modules["meta_learning_engine"] = meta_learning_engine
    spec.loader.exec_module(meta_learning_engine)
    
    MetaLearningEngine = meta_learning_engine.MetaLearningEngine
    MetaTask = meta_learning_engine.MetaTask
    
    engine = MetaLearningEngine(
        metadata_path="organs/D-Genesis/organs/meta_learning_engine.py"
    )
    
    # 注册元策略
    engine.register_meta_policy(
        policy_id="policy1",
        input_dim=10,
        output_dim=2,
        meta_lr=0.01,
        inner_lr=0.1,
        inner_steps=5
    )
    
    # 创建任务
    tasks = []
    for i in range(5):
        support_set = [
            {"features": np.random.randn(10), "label": np.random.randn(2)}
            for _ in range(5)
        ]
        query_set = [
            {"features": np.random.randn(10), "label": np.random.randn(2)}
            for _ in range(3)
        ]
        
        task = MetaTask(
            task_id=f"task{i}",
            support_set=support_set,
            query_set=query_set
        )
        tasks.append(task)
    
    # 添加任务到分布
    engine.add_tasks("dist1", tasks)
    
    # 元训练
    result = engine.meta_train("policy1", "dist1", epochs=10)
    print(f"  📊 Final loss: {result['final_loss']:.4f}")
    print(f"  📊 Avg loss: {result['avg_loss']:.4f}")
    
    # Few-shot 适应
    support_set = [
        {"features": np.random.randn(10), "label": np.random.randn(2)}
        for _ in range(3)
    ]
    adapted_params = engine.adapt_to_new_task("policy1", support_set)
    print(f"  📊 Adapted params: {list(adapted_params.keys())}")
    
    # 获取统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert result['final_loss'] > 0, "No loss recorded"
    assert adapted_params is not None, "Adapted params is None"

test("Meta-Learning Engine", test_meta_learning_engine)

# ==================== 测试 4: Knowledge Graph Engine ====================
print("\n" + "=" * 60)
print("Testing Knowledge Graph Engine")
print("=" * 60)

def test_knowledge_graph_engine():
    """测试知识图谱引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "knowledge_graph_engine",
        str(ROOT / "organs" / "D-Memory" / "organs" / "knowledge_graph_engine.py")
    )
    knowledge_graph_engine = importlib.util.module_from_spec(spec)
    sys.modules["knowledge_graph_engine"] = knowledge_graph_engine
    spec.loader.exec_module(knowledge_graph_engine)
    
    KnowledgeGraphEngine = knowledge_graph_engine.KnowledgeGraphEngine
    
    engine = KnowledgeGraphEngine(
        metadata_path="organs/D-Memory/organs/knowledge_graph_engine.py"
    )
    
    # 添加实体
    engine.add_entity(
        entity_id="entity1",
        entity_type="Person",
        name="Alice",
        properties={"age": 30},
        domain="D-Execution"
    )
    
    engine.add_entity(
        entity_id="entity2",
        entity_type="Person",
        name="Bob",
        properties={"age": 25},
        domain="D-Execution"
    )
    
    engine.add_entity(
        entity_id="entity3",
        entity_type="Organization",
        name="Company",
        properties={"size": 100},
        domain="D-Execution"
    )
    
    # 添加关系
    engine.add_relation(
        relation_id="relation1",
        source_entity="entity1",
        target_entity="entity2",
        relation_type="knows",
        properties={"since": 2020},
        weight=0.8
    )
    
    engine.add_relation(
        relation_id="relation2",
        source_entity="entity1",
        target_entity="entity3",
        relation_type="works_at",
        properties={"position": "Engineer"},
        weight=0.9
    )
    
    # 查询实体
    entities = engine.query_entities(entity_type="Person")
    print(f"  📊 Found {len(entities)} Person entities")
    
    # 查询关系
    relations = engine.query_relations(source_entity="entity1")
    print(f"  📊 Found {len(relations)} relations from entity1")
    
    # 查找路径
    paths = engine.find_path("entity2", "entity3", max_depth=2)
    print(f"  📊 Found {len(paths)} paths from entity2 to entity3")
    
    # 获取统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert len(entities) == 2, "Incorrect number of Person entities"
    assert len(relations) == 2, "Incorrect number of relations"
    assert stats['total_entities'] == 3, "Incorrect total entities"

test("Knowledge Graph Engine", test_knowledge_graph_engine)

# ==================== 测试 5: Sync Engine ====================
print("\n" + "=" * 60)
print("Testing Sync Engine")
print("=" * 60)

def test_sync_engine():
    """测试同步引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "sync_engine",
        str(ROOT / "organs" / "D-Memory" / "organs" / "sync_engine.py")
    )
    sync_engine = importlib.util.module_from_spec(spec)
    sys.modules["sync_engine"] = sync_engine
    spec.loader.exec_module(sync_engine)
    
    SyncEngine = sync_engine.SyncEngine
    
    engine = SyncEngine(
        metadata_path="organs/D-Memory/organs/sync_engine.py"
    )
    
    # 同步知识
    knowledge = {
        "entities": [
            {
                "entity_id": "entity1",
                "entity_type": "Person",
                "name": "Alice",
                "properties": {"age": 30}
            },
            {
                "entity_id": "entity2",
                "entity_type": "Person",
                "name": "Bob",
                "properties": {"age": 25}
            }
        ],
        "relations": [
            {
                "relation_id": "relation1",
                "source_entity": "entity1",
                "target_entity": "entity2",
                "relation_type": "knows",
                "properties": {"since": 2020}
            }
        ]
    }
    
    result = engine.sync_knowledge(
        source_domain="D-Execution",
        target_domain="D-Memory",
        knowledge=knowledge,
        conflict_resolution="merge"
    )
    
    print(f"  📊 Sync status: {result.status}")
    print(f"  📊 Entities synced: {result.entities_synced}")
    print(f"  📊 Relations synced: {result.relations_synced}")
    
    # 获取统计
    stats = engine.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert result.status in ["success", "partial"], "Invalid sync status"
    assert result.entities_synced == 2, "Incorrect entities synced"
    assert result.relations_synced == 1, "Incorrect relations synced"

test("Sync Engine", test_sync_engine)

# ==================== 测试 6: Version Control ====================
print("\n" + "=" * 60)
print("Testing Version Control")
print("=" * 60)

def test_version_control():
    """测试版本控制"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "version_control",
        str(ROOT / "organs" / "D-Memory" / "organs" / "version_control.py")
    )
    version_control = importlib.util.module_from_spec(spec)
    sys.modules["version_control"] = version_control
    spec.loader.exec_module(version_control)
    
    VersionControl = version_control.VersionControl
    
    vc = VersionControl(
        metadata_path="organs/D-Memory/organs/version_control.py"
    )
    
    # 创建版本
    version1_id = vc.create_version(
        entity_id="entity1",
        content={"name": "Alice", "age": 30},
        created_by="system"
    )
    
    version2_id = vc.create_version(
        entity_id="entity1",
        content={"name": "Alice", "age": 31},
        created_by="system"
    )
    
    version3_id = vc.create_version(
        entity_id="entity1",
        content={"name": "Alice", "age": 31, "city": "NYC"},
        created_by="system"
    )
    
    print(f"  📊 Created versions: {version1_id}, {version2_id}, {version3_id}")
    
    # 获取当前版本
    current = vc.get_current_version("entity1")
    print(f"  📊 Current version: {current.version}")
    print(f"  📊 Current content: {current.content}")
    
    # 计算差异
    diff = vc.calculate_diff("entity1", 1, 3)
    print(f"  📊 Diff from v1 to v3:")
    print(f"    Added: {diff.added}")
    print(f"    Removed: {diff.removed}")
    print(f"    Modified: {len(diff.modified)}")
    
    # 回滚
    vc.rollback("entity1", 1)
    current = vc.get_current_version("entity1")
    print(f"  📊 After rollback to v1, current version: {current.version}")
    
    # 获取统计
    stats = vc.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert current.version == 4, "Rollback failed"  # 回滚创建新版本（版本4）
    assert diff.added == ["city"], "Incorrect diff"
    assert len(diff.modified) == 1, "Incorrect diff"

test("Version Control", test_version_control)

# ==================== 测试 7: Transfer Orchestrator ====================
print("\n" + "=" * 60)
print("Testing Transfer Orchestrator")
print("=" * 60)

def test_transfer_orchestrator():
    """测试迁移编排器"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "transfer_orchestrator",
        str(ROOT / "organs" / "D-Execution" / "organs" / "transfer_orchestrator.py")
    )
    transfer_orchestrator = importlib.util.module_from_spec(spec)
    sys.modules["transfer_orchestrator"] = transfer_orchestrator
    spec.loader.exec_module(transfer_orchestrator)
    
    TransferOrchestrator = transfer_orchestrator.TransferOrchestrator
    
    orchestrator = TransferOrchestrator(
        metadata_path="organs/D-Execution/organs/transfer_orchestrator.py"
    )
    
    # 提交迁移任务
    knowledge = {
        "entities": [
            {
                "entity_id": "entity1",
                "entity_type": "Person",
                "name": "Alice"
            }
        ],
        "relations": []
    }
    
    task_id = orchestrator.submit_transfer(
        source_domain="D-Execution",
        target_domain="D-Memory",
        knowledge=knowledge
    )
    
    print(f"  📊 Task submitted: {task_id}")
    
    # 执行迁移
    result = orchestrator.execute_transfer(task_id)
    
    print(f"  📊 Transfer status: {result.status}")
    print(f"  📊 Entities transferred: {result.entities_transferred}")
    print(f"  📊 Relations transferred: {result.relations_transferred}")
    print(f"  📊 Validation passed: {result.validation_passed}")
    
    # 获取统计
    stats = orchestrator.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert result.status == "completed", "Transfer failed"
    assert result.entities_transferred == 1, "Incorrect entities transferred"
    assert result.validation_passed, "Validation failed"

test("Transfer Orchestrator", test_transfer_orchestrator)

# ==================== 测试 8: Knowledge Extractor ====================
print("\n" + "=" * 60)
print("Testing Knowledge Extractor")
print("=" * 60)

def test_knowledge_extractor():
    """测试知识提取器"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "knowledge_extractor",
        str(ROOT / "organs" / "D-Execution" / "organs" / "knowledge_extractor.py")
    )
    knowledge_extractor = importlib.util.module_from_spec(spec)
    sys.modules["knowledge_extractor"] = knowledge_extractor
    spec.loader.exec_module(knowledge_extractor)
    
    KnowledgeExtractor = knowledge_extractor.KnowledgeExtractor
    
    extractor = KnowledgeExtractor(
        metadata_path="organs/D-Execution/organs/knowledge_extractor.py"
    )
    
    # 从文本提取知识
    text = "Alice is a software engineer at Google. She knows Bob."
    
    result = extractor.extract_from_text(
        text=text,
        source_domain="D-Execution",
        entity_types=["Person", "Organization", "Role"]
    )
    
    print(f"  📊 Extraction ID: {result['extraction_id']}")
    print(f"  📊 Entities extracted: {len(result['entities'])}")
    print(f"  📊 Relations extracted: {len(result['relations'])}")
    print(f"  📊 Patterns extracted: {len(result['patterns'])}")
    
    # 打印提取的实体
    for entity in result['entities']:
        print(f"    - {entity['name']} ({entity['type']})")
    
    # 获取统计
    stats = extractor.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert result['extraction_id'] is not None, "No extraction ID"
    assert len(result['entities']) > 0, "No entities extracted"

test("Knowledge Extractor", test_knowledge_extractor)

# ==================== 测试 9: Mapping Engine ====================
print("\n" + "=" * 60)
print("Testing Mapping Engine")
print("=" * 60)

def test_mapping_engine():
    """测试映射引擎"""
    import importlib.util
    
    # 动态加载模块
    spec = importlib.util.spec_from_file_location(
        "mapping_engine",
        str(ROOT / "organs" / "D-Execution" / "organs" / "mapping_engine.py")
    )
    mapping_engine = importlib.util.module_from_spec(spec)
    sys.modules["mapping_engine"] = mapping_engine
    spec.loader.exec_module(mapping_engine)
    
    MappingEngine = mapping_engine.MappingEngine
    
    mapper = MappingEngine(
        metadata_path="organs/D-Execution/organs/mapping_engine.py"
    )
    
    # 创建映射
    source_knowledge = {
        "entities": [
            {
                "entity_id": "entity1",
                "name": "Alice",
                "entity_type": "Person",
                "properties": {"age": 30}
            },
            {
                "entity_id": "entity2",
                "name": "Bob",
                "entity_type": "Person",
                "properties": {"age": 25}
            }
        ],
        "relations": [
            {
                "relation_id": "relation1",
                "source_entity": "entity1",
                "target_entity": "entity2",
                "relation_type": "knows",
                "properties": {"since": 2020}
            }
        ]
    }
    
    target_knowledge = {
        "entities": [
            {
                "entity_id": "entity3",
                "name": "Alice",
                "entity_type": "Person",
                "properties": {"age": 30}
            },
            {
                "entity_id": "entity4",
                "name": "Charlie",
                "entity_type": "Person",
                "properties": {"age": 28}
            }
        ],
        "relations": [
            {
                "relation_id": "relation2",
                "source_entity": "entity3",
                "target_entity": "entity4",
                "relation_type": "knows",
                "properties": {"since": 2021}
            }
        ]
    }
    
    result = mapper.create_mapping(
        source_domain="D-Execution",
        target_domain="D-Memory",
        source_knowledge=source_knowledge,
        target_knowledge=target_knowledge,
        mapping_type="semantic"
    )
    
    print(f"  📊 Mapping ID: {result.mapping_id}")
    print(f"  📊 Entity mappings: {result.entity_mappings}")
    print(f"  📊 Relation mappings: {result.relation_mappings}")
    print(f"  📊 Avg confidence: {result.avg_confidence:.2f}")
    
    # 获取统计
    stats = mapper.get_statistics()
    print(f"  📊 Statistics: {stats}")
    
    assert result.mapping_id is not None, "No mapping ID"
    assert result.entity_mappings > 0, "No entity mappings"
    assert result.avg_confidence > 0, "Invalid confidence"

test("Mapping Engine", test_mapping_engine)

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("📊 Test Summary")
print("=" * 60)
print(f"  Total tests: {total_tests}")
print(f"  Passed: {passed_tests} ✅")
print(f"  Failed: {failed_tests} ❌")
print()

if failed_tests == 0:
    print("🎉 All tests passed!")
else:
    print(f"⚠️  {failed_tests} test(s) failed")

print("\n" + "=" * 60)
print("Phase 3a Basic Architecture Testing Complete")
print("=" * 60)
