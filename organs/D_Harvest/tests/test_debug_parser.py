# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---
from __future__ import annotations

"""
调试HTML解析器 - 找出为什么extract失败
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from organs.D_Harvest.extractors.html_extractor import TextExtractor
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector


async def test_html_parser():
    """调试HTML解析器"""
    print("=" * 60)
    print("HTML解析器调试")
    print("=" * 60)

    # 1. 获取原始HTML
    print("\n[1/3] 获取原始HTML...")
    config = WebSourceConfig(
        url="https://example.com",
        timeout=10.0
    )
    connector = WebSourceConnector(config)
    raw_content = await connector.fetch()

    # 解码HTML
    if isinstance(raw_content.data, bytes):
        html = raw_content.data.decode('utf-8')
    else:
        html = raw_content.data

    print("✓ 获取HTML成功")
    print(f"  HTML长度: {len(html)} bytes")
    print(f"  前200个字符:\n{html[:200]}")

    # 2. 测试TextExtractor
    print("\n[2/3] 测试TextExtractor...")
    parser = TextExtractor()
    parser.feed(html)
    text = parser.get_text()

    print("✓ 解析完成")
    print(f"  提取的文本长度: {len(text)}")
    print(f"  提取的文本:\n{text}")

    # 3. 调试skip_tags状态
    print("\n[3/3] 调试解析器状态...")
    parser2 = TextExtractor()

    # 手动测试
    test_html = "<html><body><h1>Hello</h1><p>World</p></body></html>"
    print(f"  测试HTML: {test_html}")
    parser2.feed(test_html)
    test_text = parser2.get_text()
    print(f"  测试结果: '{test_text}' (长度: {len(test_text)})")

    # 检查example.com的实际HTML结构
    print("\n[调试] 检查example.com的HTML结构:")
    if '<script' in html:
        print("  - 包含<script>标签")
    if '<style' in html:
        print("  - 包含<style>标签")
    if '<body' in html or '<BODY' in html:
        print("  - 包含<body>标签")
    if '<title' in html:
        print("  - 包含<title>标签")

    return len(text) > 0


async def main():
    try:
        success = await test_html_parser()
        if success:
            print("\n✓ HTML解析器工作正常")
            return 0
        else:
            print("\n✗ HTML解析器有问题")
            return 1
    except Exception as e:  # noqa: BLE001
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
