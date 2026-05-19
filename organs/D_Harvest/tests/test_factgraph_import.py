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
# Test Factgraph Import ≡ Test
# 内涵 ≝ {Test, Factgraph, Import}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestFactgraphImport)}
# 功能 ⊢ {Test_Factgraph, Factgraph_Import, Import_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
FactGraph知识导入测试

验证从KnowledgeStore到FactGraph的知识导入功能
"""
import asyncio
import tempfile
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# 添加项目根目录到路径
ensure_project_root_on_sys_path()


async def test_factgraph_import() -> None:
    """测试FactGraph知识导入"""
    from organs.D_Harvest.storage.factgraph_importer import FactGraphImporter
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore
    from organs.D_Memory.organs.fact_graph import FactGraph

    print("🚀 开始测试FactGraph知识导入...")

    # 创建临时数据库
    with tempfile.TemporaryDirectory() as tmpdir:
        knowledge_db = Path(tmpdir) / "knowledge.db"
        factgraph_db = Path(tmpdir) / "fact_graph.db"

        # 初始化存储
        knowledge_store = KnowledgeStore(knowledge_db)
        fact_graph = FactGraph(str(factgraph_db))

        print("✅ 存储初始化成功")

        # 添加测试数据到KnowledgeStore
        print("\n📝 添加测试数据...")

        item_id_1 = await knowledge_store.store_knowledge(
            uri="https://example.com/article1",
            title="测试文章1",
            body="这是一个测试文章的内容，包含了一些有用的信息。",
            metadata={"author": "测试作者", "tags": ["测试", "导入"], "category": "技术"},
            visibility="private",
            quality_score=0.8,
        )

        item_id_2 = await knowledge_store.store_knowledge(
            uri="https://example.com/article2",
            title="测试文章2",
            body="这是另一个测试文章，质量较低。",
            metadata={"author": "另一个作者"},
            visibility="federated",
            quality_score=0.5,
        )

        item_id_3 = await knowledge_store.store_knowledge(
            uri="https://example.com/article3",
            title="高质量文章",
            body="这是一篇高质量的文章，包含了很多有价值的技术细节和深入的探讨。",
            metadata={"author": "专家作者", "tags": ["技术", "高质量"], "category": "深度"},
            visibility="private",
            quality_score=0.9,
        )

        print(f"✅ 添加了3个测试条目 (ID: {item_id_1}, {item_id_2}, {item_id_3})")

        # 创建导入器
        importer = FactGraphImporter(knowledge_store, fact_graph)

        # 测试1: 模拟运行
        print("\n🔍 测试1: 模拟运行 (dry_run=True)")
        result_dry = await importer.import_batch(limit=10, min_quality=0.6, dry_run=True)
        print(f"   模拟导入结果: {result_dry}")
        assert result_dry["success"], "Dry run should succeed"
        assert result_dry["imported"] == 2, "Should find 2 items above quality threshold"

        # 测试2: 实际导入
        print("\n📥 测试2: 实际导入")
        result_import = await importer.import_batch(limit=10, min_quality=0.6, dry_run=False)
        print(f"   导入结果: {result_import}")
        assert result_import["success"], "Import should succeed"
        assert result_import["imported"] > 0, "Should import some items"

        # 测试3: 查询FactGraph验证导入
        print("\n🔍 测试3: 验证FactGraph中的数据")

        # 查询导入的三元组
        cursor = fact_graph._storage.execute(
            "SELECT COUNT(*) as count FROM fact_triples"
        ).fetchone()
        triple_count = cursor["count"] if cursor else 0
        print(f"   FactGraph中的三元组总数: {triple_count}")
        assert triple_count > 0, "Should have triples in FactGraph"

        # 查询特定来源的三元组
        cursor = fact_graph._storage.execute(
            "SELECT COUNT(*) as count FROM fact_triples WHERE sub LIKE ?", ("%article1%",)
        ).fetchone()
        article1_count = cursor["count"] if cursor else 0
        print(f"   文章1的三元组数量: {article1_count}")
        assert article1_count > 0, "Should have triples for article1"

        # 测试4: 验证同步标记
        print("\n✅ 测试4: 验证同步标记")

        # 获取未同步的条目
        unsynced = await knowledge_store.list_knowledge(unsynced_to_factgraph=True)
        print(f"   未同步的条目数: {len(unsynced)}")
        # 低质量的文章2应该未同步
        assert len(unsynced) >= 1, "At least article2 should be unsynced (low quality)"

        # 测试5: 单个条目导入
        print("\n📥 测试5: 导入单个低质量条目")
        result_single = await importer.import_single(item_id_2, dry_run=False)
        print(f"   单个导入结果: {result_single}")
        assert result_single["success"], "Single import should succeed"
        assert result_single["imported"] == 1, "Should import 1 item"

        # 测试6: 重复导入检查
        print("\n🔍 测试6: 重复导入检查")
        result_duplicate = await importer.import_single(item_id_1, dry_run=False)
        print(f"   重复导入结果: {result_duplicate}")
        assert result_duplicate["success"], "Duplicate import should succeed"
        assert result_duplicate["skipped"] == 1, "Should skip already synced item"

        # 获取统计信息
        stats = importer.get_stats()
        print(f"\n📊 导入统计: {stats}")

        # 清理
        knowledge_store.close()

        print("\n🎉 所有测试通过!")


if __name__ == "__main__":
    asyncio.run(test_factgraph_import())
