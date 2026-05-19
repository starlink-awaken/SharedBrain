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
# Test Simple Fetch ≡ Test
# 内涵 ≝ {Test, Simple, Fetch}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestSimpleFetch)}
# 功能 ⊢ {Test_Simple, Simple_Fetch, Fetch_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
简单的WebSourceConnector fetch测试 - 测试基本的fetch功能
"""
import asyncio

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# 添加项目根目录到Python路径
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector


async def test_simple_fetch() -> bool:
    """测试简单的fetch和extract流程"""
    print("=" * 60)
    print("简单Fetch测试")
    print("=" * 60)

    # 1. 创建connector
    print("\n[1/4] 创建WebSourceConnector...")
    config = WebSourceConfig(
        url="https://example.com", timeout=10.0, max_retries=2, max_size=1000000
    )
    connector = WebSourceConnector(config)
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
    except (ConnectionError, TimeoutError, OSError) as e:
        print(f"✗ Fetch失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    # 3. 测试extractor
    print("\n[3/4] 测试HtmlContentExtractor...")
    extractor = HtmlContentExtractor()
    try:
        structured_list = await extractor.extract(raw_content)
        print("✓ Extract成功")
        if isinstance(structured_list, list) and len(structured_list) > 0:
            structured = structured_list[0]
            print(f"  Title: {structured.title}")
            print(f"  Body length: {len(structured.body)}")
            print(f"  URI: {structured.uri}")
            print(f"  Metadata: {structured.metadata}")
        else:
            print(f"  Result type: {type(structured_list)}")
            print(f"  Result: {structured_list}")
    except (ValueError, TypeError, KeyError) as e:
        print(f"✗ Extract失败: {e}")
        import traceback

        traceback.print_exc()
        return False

    # 4. 总结
    print("\n[4/4] 测试总结")
    print("=" * 60)
    print("✓ 所有测试通过！WebSourceConnector和HtmlContentExtractor工作正常")
    print("=" * 60)
    return True


async def main() -> int:
    try:
        success = await test_simple_fetch()
        return 0 if success else 1
    except Exception as e:  # noqa: BLE001
        print(f"\n❌ 测试异常: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
