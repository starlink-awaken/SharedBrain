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
# Test Knowledge Store ≡ Test
# 内涵 ≝ {Test, Knowledge, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestKnowledgeStore)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
测试知识库存储功能

验证SQLite存储的核心功能：
- 存储知识条目
- 去重逻辑
- 查询和过滤
- 同步状态标记
- 统计信息
"""
# CRITICAL: Add project root to path BEFORE any imports
import asyncio
import tempfile
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Harvest.storage.knowledge_store import KnowledgeStore


async def test_knowledge_store_basic() -> None:
    """测试基本存储功能"""
    print("=" * 60)
    print("测试1: 基本存储功能")
    print("=" * 60)

    # 使用临时数据库
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_knowledge.db"
        store = KnowledgeStore(db_path)

        # 测试存储
        item_id = await store.store_knowledge(
            uri="https://example.com/article1",
            title="测试文章1",
            body="这是一篇测试文章的内容。" * 100,
            metadata={"author": "老王", "tags": ["测试"]},
            quality_score=0.8,
        )

        assert item_id is not None, "存储失败"
        print(f"✅ 成功存储知识条目 #{item_id}")

        # 测试读取
        item = await store.get_knowledge(item_id)
        assert item is not None, "读取失败"
        assert item["title"] == "测试文章1", "标题不匹配"
        assert item["quality_score"] == 0.8, "质量分数不匹配"
        print(f"✅ 成功读取知识条目: {item['title']}")

        # 测试去重
        duplicate_id = await store.store_knowledge(
            uri="https://example.com/article1",
            title="测试文章1",
            body="这是一篇测试文章的内容。" * 100,
            quality_score=0.8,
        )

        assert duplicate_id is None, "去重失败"
        print("✅ 去重功能正常")

        store.close()


async def test_knowledge_store_query() -> None:
    """测试查询功能"""
    print("\n" + "=" * 60)
    print("测试2: 查询和过滤功能")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_query.db"
        store = KnowledgeStore(db_path)

        # 存储多条数据
        items = [
            ("https://example.com/high", "高质量文章", "内容" * 200, 0.9),
            ("https://example.com/medium", "中等质量文章", "内容" * 150, 0.6),
            ("https://example.com/low", "低质量文章", "内容" * 50, 0.3),
            ("https://other.com/article", "其他来源", "内容" * 100, 0.7),
        ]

        for uri, title, body, score in items:
            await store.store_knowledge(uri=uri, title=title, body=body, quality_score=score)

        print(f"✅ 存储了 {len(items)} 条知识")

        # 测试质量过滤
        high_quality = await store.list_knowledge(min_quality=0.7)
        assert len(high_quality) == 2, f"质量过滤失败，期望2条，实际{len(high_quality)}条"
        print(f"✅ 质量过滤正常：>=0.7分的文章有 {len(high_quality)} 条")

        # 测试来源过滤
        example_items = await store.list_knowledge(source_uri="https://example.com/")
        assert len(example_items) == 3, f"来源过滤失败，期望3条，实际{len(example_items)}条"
        print(f"✅ 来源过滤正常：example.com的文章有 {len(example_items)} 条")

        store.close()


async def test_sync_status() -> None:
    """测试同步状态标记"""
    print("\n" + "=" * 60)
    print("测试3: 同步状态标记")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_sync.db"
        store = KnowledgeStore(db_path)

        # 存储数据
        ids = []
        for i in range(5):
            item_id = await store.store_knowledge(
                uri=f"https://example.com/article{i}",
                title=f"文章{i}",
                body="内容" * 100,
                quality_score=0.7,
            )
            ids.append(item_id)

        print(f"✅ 存储了 {len(ids)} 条知识")

        # 标记部分为已同步
        await store.mark_factgraph_synced(ids[:3])
        print("✅ 标记前3条为已同步到FactGraph")

        # 查询未同步的
        unsynced = await store.list_knowledge(unsynced_to_factgraph=True)
        assert len(unsynced) == 2, f"未同步查询失败，期望2条，实际{len(unsynced)}条"
        print(f"✅ 未同步查询正常：还有 {len(unsynced)} 条待同步")

        # 标记向量同步
        await store.mark_vector_synced(ids[3:5])
        print("✅ 标记第4-5条为已向量同步")

        store.close()


async def test_statistics() -> None:
    """测试统计信息"""
    print("\n" + "=" * 60)
    print("测试4: 统计信息")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_stats.db"
        store = KnowledgeStore(db_path)

        # 存储数据
        for i in range(10):
            await store.store_knowledge(
                uri=f"https://example.com/article{i}",
                title=f"文章{i}",
                body="内容" * 100,
                quality_score=0.5 + (i * 0.05),
            )

        print("✅ 存储了10条知识")

        # 获取统计
        stats = await store.get_stats()
        print("\n📊 存储统计：")
        print(f"  总条目数: {stats['total_items']}")
        print(f"  平均质量分数: {stats['average_quality_score']}")
        print(f"  FactGraph同步: {stats['factgraph']['synced']}/{stats['total_items']}")
        print(f"  向量同步: {stats['vector']['synced']}/{stats['total_items']}")

        assert stats["total_items"] == 10, "总条目数不正确"
        assert stats["factgraph"]["synced"] == 0, "初始状态应该都是未同步"
        print("✅ 统计信息正确")

        # 测试来源统计
        await store.update_source_stats("test-source", success=True, items_count=5)
        await store.update_source_stats("test-source", success=False)
        await store.update_source_stats("another-source", success=True, items_count=3)

        print("✅ 来源统计更新成功")

        store.close()


async def test_export_for_embedding() -> None:
    """测试向量嵌入导出"""
    print("\n" + "=" * 60)
    print("测试5: 向量嵌入导出")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_export.db"
        store = KnowledgeStore(db_path)

        # 存储不同质量的数据
        for i in range(5):
            await store.store_knowledge(
                uri=f"https://example.com/article{i}",
                title=f"文章{i}",
                body="内容" * 100,
                quality_score=0.4 + (i * 0.15),  # 0.4, 0.55, 0.7, 0.85, 1.0
            )

        print("✅ 存储了5条不同质量的知识")

        # 导出高质量未同步的
        export_items = await store.export_for_embedding(limit=10, unsynced_only=True)

        # 应该只导出质量>=0.6的（3条：0.7, 0.85, 1.0）
        assert len(export_items) == 3, f"导出失败，期望3条，实际{len(export_items)}条"
        print(f"✅ 导出了 {len(export_items)} 条高质量待嵌入知识")

        # 标记为已同步
        exported_ids = [item["id"] for item in export_items[:2]]
        await store.mark_vector_synced(exported_ids)

        # 再次导出，应该剩1条（3条标记了2条）
        export_items2 = await store.export_for_embedding(limit=10, unsynced_only=True)
        assert len(export_items2) == 1, f"导出失败，期望1条，实际{len(export_items2)}条"
        print(f"✅ 导出过滤正常：还有 {len(export_items2)} 条待嵌入")

        store.close()


async def main() -> None:
    """运行所有测试"""
    print("\n🧪 开始测试KnowledgeStore\n")

    try:
        await test_knowledge_store_basic()
        await test_knowledge_store_query()
        await test_sync_status()
        await test_statistics()
        await test_export_for_embedding()

        print("\n" + "=" * 60)
        print("🎉 所有测试通过！")
        print("=" * 60)

    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        raise
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
