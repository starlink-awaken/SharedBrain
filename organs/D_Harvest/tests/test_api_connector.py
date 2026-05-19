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
# Test Api Connector ≡ Test
# 内涵 ≝ {Test, Api, Connector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestApiConnector)}
# 功能 ⊢ {Test_Api, Api_Connector, Connector_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
API Source Connector集成测试 - 验证API connector功能
"""
import asyncio
import sys

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# 添加项目根目录到Python路径
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.json_extractor import JsonContentExtractor
from organs.D_Harvest.sources.connectors.api import ApiSourceConfig, ApiSourceConnector


async def test_api_connector_basic() -> bool:
    """测试API Connector基本功能"""
    print("=" * 60)
    print("API Source Connector基本测试")
    print("=" * 60)

    # 1. 创建connector
    print("\n[1/4] 创建ApiSourceConnector...")
    config = ApiSourceConfig(
        url="https://jsonplaceholder.typicode.com/posts/1",
        method="GET",
        timeout=10.0,
        auth_type="none",
        pagination_type="none",
    )
    connector = ApiSourceConnector(config)
    print("✓ Connector创建成功")
    print(f"  source_id: {connector.source_id}")

    # 2. 测试fetch
    print("\n[2/4] 测试fetch...")
    try:
        raw_content = await connector.fetch()
        print("✓ Fetch成功")
        print(f"  URI: {raw_content.uri}")
        print(f"  Content-Type: {raw_content.content_type}")
        print(f"  Data size: {len(raw_content.data)} bytes")
        print(f"  Metadata: {raw_content.metadata}")

        # 解码并显示部分内容
        import json

        data = json.loads(raw_content.data.decode("utf-8"))
        print(f"  Response keys: {list(data.keys())}")
        print(f"  Title: {data.get('title', 'N/A')}")
    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print(f"✗ Fetch失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    # 3. 测试extractor
    print("\n[3/4] 测试JsonContentExtractor...")
    extractor = JsonContentExtractor()
    try:
        structured_list = await extractor.extract(raw_content)
        print("✓ Extract成功")
        if isinstance(structured_list, list) and len(structured_list) > 0:
            structured = structured_list[0]
            print(f"  Title: {structured.title}")
            print(f"  Body length: {len(structured.body)}")
            print(f"  URI: {structured.uri}")
            print(f"  Metadata keys: {list(structured.metadata.keys())}")
        else:
            print(f"  Result type: {type(structured_list)}")
    except (ValueError, TypeError, KeyError) as e:
        print(f"✗ Extract失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    # 4. 测试健康检查
    print("\n[4/4] 测试健康检查...")
    is_healthy = await connector.health_check()
    print(f"{'✓' if is_healthy else '✗'} 健康检查: {is_healthy}")

    print("\n" + "=" * 60)
    print("✓ API Connector基本测试通过！")
    print("=" * 60)
    return True


async def test_api_connector_pagination() -> bool:
    """测试API Connector分页功能"""
    print("\n" + "=" * 60)
    print("API Source Connector分页测试")
    print("=" * 60)

    # 测试query分页
    print("\n[1/2] 测试query分页...")
    config = ApiSourceConfig(
        url="https://jsonplaceholder.typicode.com/posts",
        method="GET",
        timeout=10.0,
        auth_type="none",
        pagination_type="query",
        pagination_param="_page",
        pagination_limit=10,
        max_pages=2,
    )
    connector = ApiSourceConnector(config)

    try:
        raw_content = await connector.fetch()
        import json

        data = json.loads(raw_content.data.decode("utf-8"))

        if isinstance(data, list):
            print("✓ Query分页成功")
            print(f"  获取了 {len(data)} 条数据")
            print(f"  前3条标题: {[item.get('title', 'N/A') for item in data[:3]]}")
        else:
            print(f"✗ 返回数据格式错误: {type(data)}")
            return False
    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print(f"✗ Query分页失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    # 测试无分页
    print("\n[2/2] 测试无分页模式...")
    config2 = ApiSourceConfig(
        url="https://jsonplaceholder.typicode.com/posts?_limit=5",
        method="GET",
        timeout=10.0,
        auth_type="none",
        pagination_type="none",
    )
    connector2 = ApiSourceConnector(config2)

    try:
        raw_content2 = await connector2.fetch()
        data2 = json.loads(raw_content2.data.decode("utf-8"))

        if isinstance(data2, list):
            print("✓ 无分页模式成功")
            print(f"  获取了 {len(data2)} 条数据")
        else:
            print(f"✗ 返回数据格式错误: {type(data2)}")
            return False
    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print(f"✗ 无分页模式失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    print("\n" + "=" * 60)
    print("✓ API Connector分页测试通过！")
    print("=" * 60)
    return True


async def test_api_with_orchestrator() -> bool:
    """测试API Connector与orchestrator集成"""
    print("\n" + "=" * 60)
    print("API Connector与Orchestrator集成测试")
    print("=" * 60)

    from organs.D_Harvest.orchestrator import HarvestOrchestrator
    from organs.D_Harvest.quality.gate import QualityGate
    from organs.D_Harvest.sources.registry import SourceRegistry

    # 初始化组件
    print("\n[1/3] 初始化组件...")
    registry = SourceRegistry("organs/D_Harvest/sources/config/")
    extractor = JsonContentExtractor()
    quality_gate = QualityGate()

    api_source = registry.get_source("test-api-jsonplaceholder")
    if not api_source:
        print("✗ 未找到测试API数据源")
        return False
    print(f"✓ 获取到API数据源: {api_source.source_id}")

    # 创建orchestrator
    print("\n[2/3] 创建orchestrator...")
    orchestrator = HarvestOrchestrator(
        source_registry=registry, content_extractor=extractor, quality_gate=quality_gate
    )
    print("✓ Orchestrator创建成功")

    # 测试connector获取
    connector = orchestrator._get_connector(api_source)
    print(f"✓ API Connector创建成功: {type(connector).__name__}")

    # 执行完整收割周期
    print("\n[3/3] 执行完整收割周期...")
    result = await orchestrator.harvest_cycle("test-api-jsonplaceholder")

    print("\n收割结果:")
    print(f"  成功: {result.success}")
    print(f"  条目数: {result.items_count}")
    if result.error:
        print(f"  错误: {result.error}")
        print(f"  错误类型: {result.error_type}")

    if result.success:
        print("\n" + "=" * 60)
        print("✓ API Connector与Orchestrator集成成功！")
        print("=" * 60)
        return True
    else:
        print("\n" + "=" * 60)
        print("✗ 集成测试失败")
        print("=" * 60)
        return False


async def main() -> int:
    """运行所有测试"""
    print("\n🚀 开始API Source Connector集成测试套件\n")

    # 测试1: 基本功能
    test1_passed = await test_api_connector_basic()

    # 测试2: 分页功能
    test2_passed = await test_api_connector_pagination()

    # 测试3: Orchestrator集成
    test3_passed = await test_api_with_orchestrator()

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"基本功能测试: {'✓ 通过' if test1_passed else '✗ 失败'}")
    print(f"分页功能测试: {'✓ 通过' if test2_passed else '✗ 失败'}")
    print(f"Orchestrator集成测试: {'✓ 通过' if test3_passed else '✗ 失败'}")
    print("=" * 60)

    if test1_passed and test2_passed and test3_passed:
        print("\n🎉 所有测试通过！API Source Connector已成功实现并集成！")
        return 0
    else:
        print("\n❌ 部分测试失败，需要修复")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
