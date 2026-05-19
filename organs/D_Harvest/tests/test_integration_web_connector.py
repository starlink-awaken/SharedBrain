from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Integration Web Connector ≡ Test
# 内涵 ≝ {Test, Integration, Web, Connector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestIntegrationWebConnector)}
# 功能 ⊢ {Test_Integration, Integration_Web, Web_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
WebSourceConnector集成测试 - 验证orchestrator与connector的完整集成
测试真正的端到端数据收割流程
"""
import asyncio
import sys

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# 添加项目根目录到Python路径
project_root = ensure_project_root_on_sys_path()

# 现在可以直接导入了
try:
    from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
    from organs.D_Harvest.orchestrator import HarvestOrchestrator
    from organs.D_Harvest.quality.gate import QualityGate
    from organs.D_Harvest.sources.registry import SourceRegistry
except ImportError as e:
    print(f"导入失败: {e}")
    print(f"项目根目录: {project_root}")
    print(f"Python路径: {sys.path[:3]}")
    sys.exit(1)


async def test_web_connector_integration() -> bool:
    """测试WebSourceConnector完整集成流程"""
    print("=" * 60)
    print("WebSourceConnector集成测试")
    print("=" * 60)

    # 1. 初始化组件
    print("\n[1/5] 初始化组件...")
    registry = SourceRegistry("organs/D_Harvest/sources/config/")
    extractor = HtmlContentExtractor()
    quality_gate = QualityGate()

    print(f"✓ 加载了 {len(registry.sources)} 个数据源")
    for source_id, source in registry.sources.items():
        print(f"  - {source_id}: {source.type} (enabled={source.enabled})")

    # 2. 创建orchestrator
    print("\n[2/5] 创建orchestrator...")
    orchestrator = HarvestOrchestrator(
        source_registry=registry, content_extractor=extractor, quality_gate=quality_gate
    )
    print("✓ Orchestrator创建成功")

    # 3. 测试_get_connector方法
    print("\n[3/5] 测试connector获取...")
    test_source = registry.get_source("test-web-example")
    if test_source:
        print(f"✓ 获取到测试数据源: {test_source.source_id}")
        connector = orchestrator._get_connector(test_source)
        print(f"✓ Connector创建成功: {type(connector).__name__}")
        print(f"  - source_id: {connector.source_id}")
    else:
        print("✗ 未找到测试数据源")
        return False

    # 4. 测试健康检查
    print("\n[4/5] 测试健康检查...")
    is_healthy = await connector.health_check()
    print(f"{'✓' if is_healthy else '✗'} 健康检查: {is_healthy}")

    # 5. 执行完整收割周期
    print("\n[5/5] 执行完整收割周期...")
    result = await orchestrator.harvest_cycle("test-web-example")

    print("\n收割结果:")
    print(f"  成功: {result.success}")
    print(f"  条目数: {result.items_count}")
    if result.error:
        print(f"  错误: {result.error}")
        print(f"  错误类型: {result.error_type}")
    if result.checkpoints:
        print(f"  检查点: {len(result.checkpoints)} 个")

    # 验证结果
    if result.success:
        print("\n" + "=" * 60)
        print("✓ 集成测试通过！WebSourceConnector已成功集成到orchestrator")
        print("=" * 60)
        return True
    else:
        print("\n" + "=" * 60)
        print("✗ 集成测试失败")
        print("=" * 60)
        return False


async def test_connector_cache() -> bool:
    """测试connector缓存机制"""
    print("\n" + "=" * 60)
    print("Connector缓存测试")
    print("=" * 60)

    registry = SourceRegistry("organs/D_Harvest/sources/config/")
    extractor = HtmlContentExtractor()
    quality_gate = QualityGate()
    orchestrator = HarvestOrchestrator(
        source_registry=registry, content_extractor=extractor, quality_gate=quality_gate
    )

    test_source = registry.get_source("test-web-example")
    if not test_source:
        print("✗ 未找到测试数据源")
        return False

    # 第一次获取 - 应该创建新实例
    print("\n[1/3] 第一次获取connector...")
    connector1 = orchestrator._get_connector(test_source)
    print(f"✓ 获取成功: {id(connector1)}")

    # 第二次获取 - 应该返回缓存的实例
    print("\n[2/3] 第二次获取connector（应该从缓存获取）...")
    connector2 = orchestrator._get_connector(test_source)
    print(f"✓ 获取成功: {id(connector2)}")

    # 验证是同一个实例
    print("\n[3/3] 验证缓存...")
    if connector1 is connector2:
        print(f"✓ 缓存工作正常！两次返回同一实例 (id={id(connector1)})")
        return True
    else:
        print("✗ 缓存失败！返回了不同实例")
        return False


async def main() -> int:
    """运行所有测试"""
    print("\n🚀 开始WebSourceConnector集成测试套件\n")

    # 测试1: 完整集成流程
    test1_passed = await test_web_connector_integration()

    # 测试2: 缓存机制
    test2_passed = await test_connector_cache()

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"集成流程测试: {'✓ 通过' if test1_passed else '✗ 失败'}")
    print(f"缓存机制测试: {'✓ 通过' if test2_passed else '✗ 失败'}")
    print("=" * 60)

    if test1_passed and test2_passed:
        print("\n🎉 所有测试通过！WebSourceConnector已成功集成！")
        return 0
    else:
        print("\n❌ 部分测试失败，需要修复")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
