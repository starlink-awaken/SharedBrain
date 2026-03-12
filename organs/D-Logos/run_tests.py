
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for run_tests.py'
Tags:
- auto-metadata
Authority: organs/D-Logos/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Tests ≡ Test
# 内涵 ≝ {Run, Tests}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, RunTests)}
# 功能 ⊢ {Run_Tests, Init_Run, Validate_Tests}
# =============================================================================


"""D-Logos 测试脚本 - 直接导入模块"""

import logging
import os
import shutil
import tempfile
from pathlib import Path

_log = logging.getLogger(__name__)

# 切换到 organs 目录
os.chdir("/Users/xiamingxing/Workspace/SharedBrain/organs")

print("=" * 60)
print("D-Logos 全面测试")
print("=" * 60)

# 1. 测试需求管理器
print("\n[1] 测试需求管理器...")
try:
    # 直接导入模块文件
    import importlib.util

    spec = importlib.util.spec_from_file_location("req_manager", "D-Logos/organs/req_manager.py")
    req_manager = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(req_manager)

    RequirementManager = req_manager.RequirementManager
    RequirementType = req_manager.RequirementType
    RequirementStatus = req_manager.RequirementStatus

    print("  ✅ 导入成功")

    # 创建测试
    temp_dir = tempfile.mkdtemp()
    root = Path(temp_dir)

    # 测试创建需求
    manager1 = RequirementManager(root)
    req1 = manager1.create_requirement(
        title="测试需求",
        req_type=RequirementType.FUNCTIONAL,
        description="测试描述",
    )
    assert req1.id.startswith("REQ-")
    print(f"  ✅ 创建需求: {req1.id}")

    # 测试保存和加载
    manager1.save_requirements()
    manager2 = RequirementManager(root)
    manager2.load_requirements()
    assert len(manager2.requirements) == 1
    loaded_req = list(manager2.requirements.values())[0]
    assert loaded_req.title == "测试需求"
    print(f"  ✅ 保存/加载需求: {loaded_req.id}")

    # 测试关联代码
    manager1.link_to_code(req1.id, "module.function")
    assert "module.function" in req1.related_code_entities
    print("  ✅ 关联代码")

    # 测试状态变更
    manager1.change_status(req1.id, RequirementStatus.REVIEW)
    assert req1.status == RequirementStatus.REVIEW
    print("  ✅ 状态变更")

    # 测试追踪矩阵
    matrix = manager1.get_traceability_matrix()
    assert matrix.coverage >= 0
    print(f"  ✅ 追踪矩阵: 覆盖率 {matrix.coverage:.1f}%")

    shutil.rmtree(temp_dir)
    print("  ✅ 需求管理器测试通过!")

except (ImportError, AssertionError, AttributeError, RuntimeError) as e:
    print(f"  ❌ 需求管理器测试失败: {e}")
    import traceback

    traceback.print_exc()

# 2. 测试元验证引擎
print("\n[2] 测试元验证引擎...")
try:
    spec = importlib.util.spec_from_file_location(
        "meta_validate", "D-Logos/organs/meta_validate.py"
    )
    meta_validate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(meta_validate)

    MetaValidateEngine = meta_validate.MetaValidateEngine
    ValidationStatus = meta_validate.ValidationStatus
    GroundTruth = meta_validate.GroundTruth

    print("  ✅ 导入成功")

    engine = MetaValidateEngine(Path("."))

    # 测试基准测试 - tiny
    result = engine.run_benchmark("tiny")
    assert result.suite_name == "tiny"
    assert result.total_tests == 10
    print(f"  ✅ 基准测试(tiny): {result.total_tests} 个测试, 通过率 {result.pass_rate:.1%}")

    # 测试基准测试 - small
    result = engine.run_benchmark("small")
    assert result.suite_name == "small"
    assert result.total_tests == 20
    print(f"  ✅ 基准测试(small): {result.total_tests} 个测试, 通过率 {result.pass_rate:.1%}")

    # 测试语法验证
    class MockReport:
        total_declarations = 10
        total_entities = 15
        matched_count = 8

    valid, errors = engine._verify_syntax(MockReport())
    assert valid
    print("  ✅ 语法验证通过")

    # 测试逻辑验证
    valid, errors = engine._verify_logic(MockReport())
    assert valid
    print("  ✅ 逻辑验证通过")

    # 测试置信度计算
    confidence = engine._calculate_confidence(True, True, True, 0, 0)
    assert confidence.score >= 0.5
    print(f"  ✅ 置信度: {confidence.score:.3f}")

    # 测试误报检测
    class MockIssue:
        description = "deprecated API"

    assert engine._is_likely_false_positive(MockIssue())
    print("  ✅ 误报检测通过")

    # 测试漏报检测
    entity = {"name": "public_api", "id": "api-1"}
    assert engine._is_likely_false_negative(entity)
    print("  ✅ 漏报检测通过")

    # 测试完整验证流程
    class FullMockReport:
        id = "test-report"
        total_declarations = 100
        total_entities = 120
        matched_count = 90
        issues = []

    verification = engine.verify_alignment_result(FullMockReport())
    assert verification.status in [ValidationStatus.VALID, ValidationStatus.PARTIAL]
    print(f"  ✅ 完整验证: {verification.status.value}")

    print("  ✅ 元验证引擎测试通过!")

except (ImportError, AssertionError, AttributeError, RuntimeError) as e:
    print(f"  ❌ 元验证引擎测试失败: {e}")
    import traceback

    traceback.print_exc()

# 3. 测试元演化引擎
print("\n[3] 测试元演化引擎...")
try:
    spec = importlib.util.spec_from_file_location("meta_evolve", "D-Logos/organs/meta_evolve.py")
    meta_evolve = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(meta_evolve)

    MetaEvolveEngine = meta_evolve.MetaEvolveEngine
    ChangeSemanticsAnalyzer = meta_evolve.ChangeSemanticsAnalyzer
    ChangeType = meta_evolve.ChangeType
    ImpactLevel = meta_evolve.ImpactLevel

    print("  ✅ 导入成功")

    analyzer = ChangeSemanticsAnalyzer()

    # 测试 API 新增识别
    before = ""
    after = """def new_function():
    pass
"""
    change_type, changes = analyzer._classify_change(before, after)
    assert change_type == ChangeType.API_ADD
    print(f"  ✅ API新增检测: {change_type.value}")

    # 测试 API 删除识别
    before = """def old_func():
    pass
"""
    after = ""
    change_type, changes = analyzer._classify_change(before, after)
    assert change_type == ChangeType.API_REMOVE
    print(f"  ✅ API删除检测: {change_type.value}")

    # 测试参数变化检测
    before = """def func(x):
    pass
"""
    after = """def func(x, y):
    pass
"""
    change_type, changes = analyzer._classify_change(before, after)
    assert change_type in [ChangeType.PARAM_ADD, ChangeType.API_SIGNATURE_CHANGE]
    print(f"  ✅ 参数变化检测: {change_type.value}")

    # 测试函数签名提取
    code = """def my_func(a: int, b: str = "default") -> bool:
    pass
"""
    sig = analyzer._extract_function_signature(code, "my_func")
    assert sig is not None
    assert "my_func" in sig
    print(f"  ✅ 函数签名提取: {sig[:30]}...")

    # 测试受影响实体提取
    changes = [
        {"type": "add", "entity": "function", "name": "func1"},
        {"type": "add", "entity": "class", "name": "MyClass"},
    ]
    entities = analyzer._extract_affected_entities(changes)
    assert "function:func1" in entities
    assert "class:MyClass" in entities
    print(f"  ✅ 受影响实体: {entities}")

    # 测试影响级别评估
    impact, breaking = analyzer._assess_impact(ChangeType.API_REMOVE, [])
    assert impact == ImpactLevel.BREAKING
    assert breaking
    print(f"  ✅ 影响级别: {impact.value} (破坏性: {breaking})")

    # 测试完整分析
    engine = MetaEvolveEngine(Path("."))
    semantics = engine.analyze_code_changes("", after, "test.py")
    assert semantics.change_type == ChangeType.API_ADD
    assert semantics.confidence >= 0
    print(f"  ✅ 完整分析: {semantics.change_type.value}, 置信度 {semantics.confidence:.2f}")

    # 测试影响预测
    impact_pred = engine.predict_impact(semantics)
    assert impact_pred.priority in ["P0", "P1", "P2"]
    print(f"  ✅ 影响预测: {impact_pred.priority}, 工作量 {impact_pred.estimated_effort}")

    print("  ✅ 元演化引擎测试通过!")

except (ImportError, AssertionError, AttributeError, RuntimeError) as e:
    print(f"  ❌ 元演化引擎测试失败: {e}")
    import traceback

    traceback.print_exc()

# 4. 测试 CLI 模块
print("\n[4] 测试 CLI 模块...")
try:
    spec = importlib.util.spec_from_file_location("cli", "D-Logos/organs/cli.py")
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)

    print("  ✅ 导入成功")

    assert hasattr(cli, "fix_type_a")
    assert hasattr(cli, "fix_type_c")
    print("  ✅ CLI 函数存在")

    import inspect

    sig = inspect.signature(cli.fix_type_a)
    assert "rec" in sig.parameters
    print("  ✅ fix_type_a 函数签名正确")

    sig = inspect.signature(cli.fix_type_c)
    assert "rec" in sig.parameters
    print("  ✅ fix_type_c 函数签名正确")

    print("  ✅ CLI 模块测试通过!")

except (ImportError, AssertionError, AttributeError, RuntimeError) as e:
    print(f"  ❌ CLI 模块测试失败: {e}")
    import traceback

    traceback.print_exc()

# 总结
print("\n" + "=" * 60)
print("✅ 所有测试完成!")
print("=" * 60)
