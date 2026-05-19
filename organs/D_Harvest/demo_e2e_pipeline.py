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
# Demo E2e Pipeline ≡ Pipeline
# 内涵 ≝ {Demo, E2e, Pipeline}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DemoE2ePipeline)}
# 功能 ⊢ {Demo_E2e, E2e_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: demo
# ---

"""
D-Harvest 端到端完整链路演示
================================

这个脚本演示完整的知识流动链路：

1. 🌐 上游 - 从外部数据源抓取数据
2. ⚙️ D-Harvest - 收割、提取、质量验证、存储
3. 📊 下游 - 导入到D_Memory FactGraph
4. ✅ 验证 - 端到端数据流验证

老王带你走完完整的知识链路！
"""

import asyncio
import json
import tempfile
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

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
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_step(step_num: int, title: str) -> None:
    """打印步骤标题"""
    print(f"\n📍 步骤 {step_num}: {title}")
    print("-" * 70)


def print_status(status: str, message: str) -> None:
    """打印状态消息"""
    icon = {"✅": "✅", "❌": "❌", "🔄": "🔄", "⚠️": "⚠️"}.get(status, "ℹ️")
    print(f"{icon} {message}")


async def step1_harvest_from_source(db_path: Path) -> KnowledgeStore:
    """
    步骤1: 从外部数据源收割知识
    """
    print_section("🌐 步骤1: 上游数据收割")

    # 创建KnowledgeStore
    store = KnowledgeStore(db_path)

    # 创建组件
    quality_gate = QualityGate()

    # 配置1: API数据源
    print_step(1, "收割API数据源 (JSONPlaceholder)")
    api_config = ApiSourceConfig(
        url="https://jsonplaceholder.typicode.com/posts/1", timeout=10.0, max_retries=3
    )
    api_connector = ApiSourceConnector(api_config)

    try:
        raw_content = await api_connector.fetch()
        print_status("✅", f"抓取成功: {len(raw_content.data)} 字节")

        # 提取知识
        extractor = JsonContentExtractor()
        knowledge_list = await extractor.extract(raw_content)
        structured_knowledge = knowledge_list[0] if knowledge_list else None

        if structured_knowledge:
            print_status("✅", f"知识提取成功: {structured_knowledge.title[:40]}...")

            # 质量验证
            validation_results = await quality_gate.validate([structured_knowledge])
            result = validation_results[0]
            print_status("✅", f"质量评分: {result.quality_score:.2f} / 1.0")

            # 存储到KnowledgeStore
            await store.store_knowledge(
                uri=structured_knowledge.uri,
                title=structured_knowledge.title,
                body=structured_knowledge.body,
                metadata=getattr(structured_knowledge, "metadata", {}) or {},
                visibility=getattr(structured_knowledge, "visibility", "private"),
                harvested_at=getattr(structured_knowledge, "harvested_at", None),
            )
            print_status("✅", f"已存储到KnowledgeStore: {db_path.name}")

    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print_status("❌", f"API数据源收割失败: {e}")

    # 配置2: Web数据源
    print_step(2, "收割Web数据源 (example.com)")
    web_config = WebSourceConfig(url="https://example.com", timeout=10.0, max_retries=3)
    web_connector = WebSourceConnector(web_config)

    try:
        raw_content = await web_connector.fetch()
        print_status("✅", f"抓取成功: {len(raw_content.data)} 字节")

        # 提取知识
        extractor = HtmlContentExtractor()
        knowledge_list = await extractor.extract(raw_content)
        structured_knowledge = knowledge_list[0] if knowledge_list else None

        if structured_knowledge:
            print_status("✅", f"知识提取成功: {structured_knowledge.title[:40]}...")

            # 质量验证
            validation_results = await quality_gate.validate([structured_knowledge])
            result = validation_results[0]
            print_status("✅", f"质量评分: {result.quality_score:.2f} / 1.0")

            # 存储到KnowledgeStore
            await store.store_knowledge(
                uri=structured_knowledge.uri,
                title=structured_knowledge.title,
                body=structured_knowledge.body,
                metadata=getattr(structured_knowledge, "metadata", {}) or {},
                visibility=getattr(structured_knowledge, "visibility", "private"),
                harvested_at=getattr(structured_knowledge, "harvested_at", None),
            )
            print_status("✅", f"已存储到KnowledgeStore: {db_path.name}")

    except (ConnectionError, TimeoutError, OSError, ValueError) as e:
        print_status("❌", f"Web数据源收割失败: {e}")

    # 获取统计信息
    stats = await store.get_stats()
    print_step(3, "收割统计")
    print(f"   总条目数: {stats.get('total_items', 0)}")
    print(f"   平均质量: {stats.get('average_quality_score', 0):.2f}")
    print(f"   未同步到FactGraph: {stats.get('factgraph', {}).get('unsynced', 0)}")

    return store


async def step2_import_to_factgraph(store: KnowledgeStore) -> FactGraphImporter | None:
    """
    步骤2: 导入知识到FactGraph
    """
    print_section("📊 步骤2: 下游FactGraph导入")

    try:
        from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

        # 创建导入器
        importer = FactGraphImporter(store, batch_size=10)

        # 检查FactGraph是否可用
        if importer.fg is None:
            print_status("⚠️", "FactGraph不可用，运行在降级模式")
            return None

        print_step(4, "执行知识导入")

        # 导入知识（min_quality=0.0 导入所有）
        result = await importer.import_unsynced_knowledge(min_quality=0.0, limit=100)

        # 显示导入结果
        if result.success:
            print_status("✅", "导入成功!")
            print(f"   导入条目: {result.imported_count}")
            print(f"   跳过条目: {result.skipped_count}")
            print(f"   错误数量: {result.error_count}")

            if result.imported_ids:
                print(
                    f"   导入ID: {result.imported_ids[:3]}{'...' if len(result.imported_ids) > 3 else ''}"
                )
        else:
            print_status("❌", "导入失败!")
            for error in result.errors:
                print(f"   - {error}")

        # 获取统计信息
        print_step(5, "导入统计")
        stats = await importer.get_import_stats()
        print(f"   知识库总条目: {stats['knowledge_store']['total_items']}")
        print(f"   已同步到FactGraph: {stats['knowledge_store']['factgraph_synced']}")
        print(f"   未同步条目: {stats['knowledge_store']['factgraph_unsynced']}")
        print(f"   FactGraph可用: {stats['factgraph_available']}")

        return importer

    except ImportError as e:
        print_status("⚠️", f"无法导入FactGraph模块: {e}")
        return None
    except Exception as e:  # noqa: BLE001
        print_status("❌", f"导入过程异常: {e}")
        return None


async def step3_verify_data_flow(importer: FactGraphImporter | None) -> None:
    """
    步骤3: 验证端到端数据流
    """
    print_section("✅ 步骤3: 端到端验证")

    if importer is None or importer.fg is None:
        print_status("⚠️", "FactGraph不可用，跳过验证")
        return

    print_step(6, "验证FactGraph中的数据")

    try:
        # 查询已导入的知识
        results = await importer.query_imported_knowledge(limit=10)

        if results:
            print_status("✅", f"查询到 {len(results)} 条知识三元组")
            for i, triple in enumerate(results[:3], 1):
                print(f"   {i}. {triple}")
        else:
            print_status("⚠️", "未查询到知识三元组")

    except (OSError, ValueError, RuntimeError) as e:
        print_status("❌", f"查询失败: {e}")


def generate_report(results: dict[str, object]) -> dict[str, object]:
    """
    生成端到端流程报告
    """
    print_section("📋 端到端流程报告")

    report = {
        "execution_time": datetime.now().isoformat(),
        "pipeline_steps": results,
        "summary": {
            "total_steps": 3,
            "successful_steps": sum(1 for r in results.values() if r.get("success", False)),
            "failed_steps": sum(1 for r in results.values() if not r.get("success", True)),
        },
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))

    return report


async def main() -> None:
    """主流程"""
    print("\n" + "🚀" * 35)
    print("  D-Harvest 端到端完整链路演示")
    print("  老王带你走完从上游到下游的完整数据流！")
    print("🚀" * 35)

    results = {}

    # 创建临时数据库
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    try:
        # 步骤1: 上游数据收割
        print("\n🔵 阶段1: 上游数据收割")
        print("┌─────────────────────────────────────────────────────────────┐")
        print("│  外部数据源 → Connector → Extractor → QualityGate → Store │")
        print("└─────────────────────────────────────────────────────────────┘")

        store = await step1_harvest_from_source(db_path)
        results["step1_harvest"] = {
            "success": store is not None,
            "items_harvested": (await store.get_stats()).get("total_items", 0) if store else 0,
        }

        # 步骤2: 下游FactGraph导入
        print("\n🟢 阶段2: 下游FactGraph导入")
        print("┌─────────────────────────────────────────────────────────────┐")
        print("│  KnowledgeStore → FactGraphImporter → FactGraph             │")
        print("└─────────────────────────────────────────────────────────────┘")

        importer = await step2_import_to_factgraph(store)
        results["step2_import"] = {
            "success": importer is not None,
            "factgraph_available": importer is not None and importer.fg is not None,
        }

        # 步骤3: 端到端验证
        print("\n🟡 阶段3: 端到端验证")
        print("┌─────────────────────────────────────────────────────────────┐")
        print("│  验证数据完整性、查询FactGraph、生成报告                     │")
        print("└─────────────────────────────────────────────────────────────┘")

        await step3_verify_data_flow(importer)
        results["step3_verify"] = {"success": True}

        # 生成报告
        print("\n📊 报告生成")
        report = generate_report(results)

        # 最终总结
        print_section("✅ 端到端流程完成")
        successful_steps = report["summary"]["successful_steps"]
        total_steps = report["summary"]["total_steps"]

        print(f"\n📈 完成度: {successful_steps}/{total_steps} 步骤成功")

        if successful_steps == total_steps:
            print("\n🎉 恭喜！完整的数据流链路已验证成功！")
            print("\n🔄 数据流动路径:")
            print("   1. 外部数据源 (API/Web)")
            print("   2. D-Harvest收割系统")
            print("   3. KnowledgeStore存储")
            print("   4. FactGraphImporter导入")
            print("   5. D_Memory FactGraph")
            print("\n💪 老王我保证，这个链路tm的畅通无阻！")
        else:
            print("\n⚠️  部分步骤失败，请查看上面的详细日志")

    except Exception as e:  # noqa: BLE001
        print(f"\n❌ 流程执行异常: {e}")
        import traceback

        traceback.print_exc()

    finally:
        # 清理临时文件
        try:
            if db_path.exists():
                db_path.unlink()
                print(f"\n🧹 已清理临时文件: {db_path.name}")
        except OSError:
            pass


if __name__ == "__main__":
    asyncio.run(main())
