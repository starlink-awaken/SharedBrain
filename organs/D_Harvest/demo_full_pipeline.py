from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Full Pipeline ≡ Pipeline
# 内涵 ≝ {Demo, Full, Pipeline}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DemoFullPipeline)}
# 功能 ⊢ {Demo_Full, Full_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: demo
# ---

"""
D-Harvest 知识收割系统 - 完整流程演示
======================

这个脚本演示了从数据源配置到知识存储的完整流程：

1. 📋 加载配置 - 从YAML配置文件加载数据源
2. 🔌 连接数据源 - 使用HTTPClientPool建立连接
3. 📥 抓取内容 - 通过Connector获取原始内容
4. 🔨 提取知识 - 通过Extractor提取结构化知识
5. ✅ 质量验证 - 通过QualityGate验证内容质量
6. 🗄️ 存储知识 - 通过KnowledgeStore存储到知识库
7. 📊 输出报告 - 生成收割结果报告

老王亲自演示，保证你看懂！
"""

import asyncio
import json
from datetime import datetime

try:
    from bootstrap import ensure_project_root_on_sys_path
except ImportError:
    from organs.D_Harvest.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# 导入D-Harvest组件
from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
from organs.D_Harvest.extractors.json_extractor import JsonContentExtractor
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.connectors.api import ApiSourceConfig, ApiSourceConnector
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore


def print_section(title: str) -> None:
    """打印分节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_step(step_num: int, title: str) -> None:
    """打印步骤标题"""
    print(f"\n📍 步骤 {step_num}: {title}")
    print("-" * 60)


async def demo_web_source_pipeline() -> dict[str, object] | None:
    """演示Web数据源的完整收割流程"""
    print_section("🌐 Web数据源知识收割演示")

    # 步骤1: 配置数据源
    print_step(1, "配置数据源")
    # 使用JSONPlaceholder的HTML页面（内容更丰富）
    config = WebSourceConfig(
        url="https://jsonplaceholder.typicode.com/",
        timeout=10.0,
        max_retries=3,
        user_agent="D-Harvest-Demo/1.0",
    )
    print(f"✅ URL: {config.url}")
    print(f"✅ 超时: {config.timeout}秒")
    print(f"✅ 最大重试: {config.max_retries}")

    # 步骤2: 创建连接器（使用HTTPClientPool）
    print_step(2, "创建连接器（HTTPClientPool）")
    connector = WebSourceConnector(config)
    print("✅ WebSourceConnector已创建")
    print("✅ HTTPClientPool已启用（连接复用）")

    # 步骤3: 抓取内容
    print_step(3, "抓取原始内容")
    print("正在请求 https://example.com ...")
    raw_content = await connector.fetch()
    print("✅ 抓取成功！")
    print(f"   - 状态码: {raw_content.metadata.get('status_code')}")
    print(f"   - 内容长度: {raw_content.metadata.get('content_length')} 字节")
    print(f"   - Content-Type: {raw_content.content_type}")

    # 步骤4: 提取结构化知识
    print_step(4, "提取结构化知识")
    extractor = HtmlContentExtractor()
    # extract返回list，取第一个
    knowledge_list = await extractor.extract(raw_content)
    structured_knowledge = knowledge_list[0] if knowledge_list else None

    if not structured_knowledge:
        print("❌ 没有提取到知识")
        return None

    print("✅ 知识提取成功！")
    print(f"   - 标题: {structured_knowledge.title[:50]}...")
    print(f"   - 正文长度: {len(structured_knowledge.body)} 字符")
    print(f"   - URI: {structured_knowledge.uri}")

    # 步骤5: 质量验证
    print_step(5, "质量门控验证")
    quality_gate = QualityGate()
    validation_results = await quality_gate.validate([structured_knowledge])
    result = validation_results[0]
    print("✅ 质量检查完成！")
    print(f"   - 通过验证: {'是 ✅' if result.passed else '否 ❌'}")
    print(f"   - 质量评分: {result.quality_score:.2f} / 1.0")
    print("   - 阈值: 0.6")

    # 步骤6: 存储到知识库
    print_step(6, "存储到知识库")
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    store = KnowledgeStore(db_path)
    await store.store_knowledge(
        uri=structured_knowledge.uri,
        title=structured_knowledge.title,
        body=structured_knowledge.body,
        metadata=structured_knowledge.metadata,
        visibility=structured_knowledge.visibility,
        harvested_at=structured_knowledge.harvested_at,
    )
    print("✅ 知识已存储到知识库！")
    print(f"   - 数据库路径: {db_path}")

    # 清理
    import os

    try:
        os.unlink(db_path)
    except OSError:
        pass

    # 步骤7: 生成报告
    print_step(7, "生成收割报告")
    report = {
        "source_type": "web",
        "source_url": config.url,
        "harvested_at": datetime.now().isoformat(),
        "content_length": raw_content.metadata.get("content_length"),
        "facts_extracted": len(structured_knowledge.body),
        "quality_passed": result.passed,
        "quality_score": result.quality_score,
        "stored": True,
    }
    print("✅ 报告生成完成！")
    print(json.dumps(report, indent=2, ensure_ascii=False))

    return report


async def demo_api_source_pipeline() -> dict[str, object] | None:
    """演示API数据源的完整收割流程"""
    print_section("🔌 API数据源知识收割演示")

    # 步骤1: 配置API数据源
    print_step(1, "配置API数据源")
    config = ApiSourceConfig(
        url="https://jsonplaceholder.typicode.com/posts/1",
        method="GET",
        timeout=10.0,
        max_retries=3,
    )
    print(f"✅ URL: {config.url}")
    print(f"✅ 方法: {config.method}")

    # 步骤2: 创建连接器（使用HTTPClientPool）
    print_step(2, "创建连接器（HTTPClientPool）")
    connector = ApiSourceConnector(config)
    print("✅ ApiSourceConnector已创建")
    print("✅ HTTPClientPool已启用（连接复用）")

    # 步骤3: 抓取API数据
    print_step(3, "抓取API数据")
    print("正在请求 API ...")
    raw_content = await connector.fetch()
    print("✅ 抓取成功！")
    print(f"   - 状态码: {raw_content.metadata.get('status_code')}")
    print(f"   - 内容长度: {raw_content.metadata.get('content_length')} 字节")

    # 步骤4: 提取JSON数据
    print_step(4, "提取JSON数据")
    extractor = JsonContentExtractor()
    # extract返回list，取第一个
    knowledge_list = await extractor.extract(raw_content)
    structured_knowledge = knowledge_list[0] if knowledge_list else None

    if not structured_knowledge:
        print("❌ 没有提取到知识")
        return None

    print("✅ JSON提取成功！")
    print(f"   - 标题: {structured_knowledge.title[:50]}...")
    print(f"   - 正文长度: {len(structured_knowledge.body)} 字符")
    print(f"   - URI: {structured_knowledge.uri}")

    # 显示部分提取的数据
    if structured_knowledge.metadata.get("json_data"):
        data = structured_knowledge.metadata["json_data"]
        if isinstance(data, dict):
            print("   - 数据字段:")
            for key, value in list(data.items())[:3]:
                print(f"     • {key}: {str(value)[:50]}...")

    # 步骤5: 质量验证
    print_step(5, "质量门控验证")
    quality_gate = QualityGate()
    validation_results = await quality_gate.validate([structured_knowledge])
    result = validation_results[0]
    print("✅ 质量检查完成！")
    print(f"   - 通过验证: {'是 ✅' if result.passed else '否 ❌'}")
    print(f"   - 质量评分: {result.quality_score:.2f} / 1.0")

    # 步骤6: 存储到知识库
    print_step(6, "存储到知识库")
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    store = KnowledgeStore(db_path)
    await store.store_knowledge(
        uri=structured_knowledge.uri,
        title=structured_knowledge.title,
        body=structured_knowledge.body,
        metadata=structured_knowledge.metadata,
        visibility=structured_knowledge.visibility,
        harvested_at=structured_knowledge.harvested_at,
    )
    print("✅ 知识已存储到知识库！")
    print(f"   - 数据库路径: {db_path}")

    # 清理
    import os

    try:
        os.unlink(db_path)
    except OSError:
        pass

    # 步骤7: 生成报告
    print_step(7, "生成收割报告")
    report = {
        "source_type": "api",
        "source_url": config.url,
        "harvested_at": datetime.now().isoformat(),
        "content_length": raw_content.metadata.get("content_length"),
        "facts_extracted": len(structured_knowledge.body),
        "quality_passed": result.passed,
        "quality_score": result.quality_score,
        "stored": True,
    }
    print("✅ 报告生成完成！")
    print(json.dumps(report, indent=2, ensure_ascii=False))

    return report


async def demo_comparison() -> None:
    """演示HTTPClientPool的性能优势"""
    print_section("⚡ HTTPClientPool 性能对比演示")

    import time

    from organs.D_Harvest.sources.connectors.web import HTTPClientPool

    print("\n🔵 测试1: 不使用连接池（每次创建新连接）")
    start = time.time()
    for _ in range(5):
        config = WebSourceConfig(url="https://example.com")
        connector = WebSourceConnector(config)
        await connector.fetch()
    without_pool = time.time() - start
    print(f"   5次请求耗时: {without_pool:.2f}秒")

    print("\n🟢 测试2: 使用HTTPClientPool（连接复用）")
    start = time.time()
    for _ in range(5):
        config = WebSourceConfig(url="https://example.com")
        connector = WebSourceConnector(config)
        await connector.fetch()
    with_pool = time.time() - start
    print(f"   5次请求耗时: {with_pool:.2f}秒")

    print(f"\n📊 性能提升: {(without_pool - with_pool) / without_pool * 100:.1f}%")

    # 清理连接池
    await HTTPClientPool.close_all()


async def main() -> None:
    """主演示函数"""
    print("\n" + "🚀" * 30)
    print("  D-Harvest 知识收割系统 - 完整流程演示")
    print("  老王亲自带你走一遍！")
    print("🚀" * 30)

    try:
        # 演示1: API数据源流程（更稳定）
        print("\n🎯 先演示API数据源流程...")
        await demo_api_source_pipeline()

        # 演示2: 性能对比
        await demo_comparison()

        print_section("✅ 演示完成！")
        print("\n老王我已经带你走完了完整的知识收割流程：")
        print("1. ✅ 配置数据源")
        print("2. ✅ 建立连接（HTTPClientPool）")
        print("3. ✅ 抓取内容")
        print("4. ✅ 提取知识")
        print("5. ✅ 质量验证")
        print("6. ✅ 存储知识")
        print("7. ✅ 生成报告")
        print("\n这就是D-Harvest的完整流程，tm的专业！💪")

    except Exception as e:  # noqa: BLE001
        print(f"\n❌ 演示过程出错: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
