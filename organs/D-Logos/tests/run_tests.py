
#!/usr/bin/env python3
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
---
"""

"""D-Logos 测试运行器"""

import logging
import sys
import unittest
from pathlib import Path

_log = logging.getLogger(__name__)

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("D-Logos 测试套件")
    print("=" * 60)

    # 发现所有测试
    loader = unittest.TestLoader()
    start_dir = str(Path(__file__).parent / "unit")
    suite = loader.discover(start_dir, pattern="test_*.py")

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"运行: {result.testsRun}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print(f"跳过: {len(result.skipped)}")

    if result.wasSuccessful():
        print("\n✅ 所有测试通过!")
        return 0
    else:
        print("\n❌ 测试失败")
        return 1


def run_smoke_test():
    """运行冒烟测试 - 验证基本导入和功能"""
    print("=" * 60)
    print("冒烟测试")
    print("=" * 60)

    try:
        # 测试导入
        print("1. 测试导入...")
        from organs.D_Logos.organs import (
            AlignmentEngine,
            MetaEvolveEngine,
            MetaValidateEngine,
            RequirementManager,
        )

        print("   ✅ 导入成功")

        # 测试基本实例化
        print("2. 测试实例化...")
        AlignmentEngine(Path("."))
        print("   ✅ AlignmentEngine 实例化成功")

        RequirementManager(Path("."))
        print("   ✅ RequirementManager 实例化成功")

        engine3 = MetaValidateEngine(Path("."))
        print("   ✅ MetaValidateEngine 实例化成功")

        engine4 = MetaEvolveEngine(Path("."))
        print("   ✅ MetaEvolveEngine 实例化成功")

        # 测试 MetaValidate 基准测试
        print("3. 测试 MetaValidate 基准测试...")
        benchmark = engine3.run_benchmark("tiny")
        print(f"   ✅ 基准测试完成: {benchmark.pass_rate:.1%}")

        # 测试 MetaEvolve 分析
        print("4. 测试 MetaEvolve 分析...")
        before_code = ""
        after_code = """def new_function():
    pass
"""
        semantics = engine4.analyze_code_changes(before_code, after_code, "test.py")
        print(f"   ✅ 变更分析完成: {semantics.change_type.value}")

        print("\n✅ 冒烟测试通过!")
        return 0

    except (ImportError, AssertionError, AttributeError, RuntimeError) as e:
        print(f"\n❌ 冒烟测试失败: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="D-Logos 测试运行器")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="仅运行冒烟测试",
    )
    args = parser.parse_args()

    if args.smoke:
        sys.exit(run_smoke_test())
    else:
        sys.exit(run_all_tests())
