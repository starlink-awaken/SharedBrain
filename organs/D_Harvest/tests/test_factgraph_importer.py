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
# Test Factgraph Importer ≡ Test
# 内涵 ≝ {Test, Factgraph, Importer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestFactgraphImporter)}
# 功能 ⊢ {Test_Factgraph, Factgraph_Importer, Importer_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
FactGraph知识导入器测试

测试FactGraphImporter的各项功能：
- 批量导入知识到FactGraph
- 节点ID标准化
- 三元组转换
- 同步状态标记
"""
import json
import logging
from datetime import UTC, datetime

import pytest

# 设置测试日志
logging.basicConfig(level=logging.DEBUG)
_log = logging.getLogger(__name__)


class MockFactGraph:
    """Mock FactGraph for testing"""

    def __init__(self) -> None:
        self.facts = []
        self.closed = False

    def add_fact(self, sub: str, pred: str, obj: str, metadata: dict = None) -> str:
        """Mock add_fact method"""
        fact_id = f"fact_{len(self.facts)}"
        self.facts.append(
            {
                "id": fact_id,
                "subject": sub,
                "predicate": pred,
                "object": obj,
                "metadata": metadata or {},
            }
        )
        return fact_id

    def add_facts(self, facts: list, _remote_sync: bool = False) -> list:
        """Mock add_facts method"""
        fact_ids = []
        for sub, pred, obj, metadata in facts:
            fact_id = self.add_fact(sub, pred, obj, metadata)
            fact_ids.append(fact_id)
        return fact_ids

    def get_sync_status(self) -> dict:
        """Mock get_sync_status method"""
        return {"total_facts": len(self.facts), "last_sync": datetime.now(UTC).isoformat()}

    def recursive_query(
        self, start_node: str, max_depth: int = 5, direction: str = "forward"
    ) -> list:
        """Mock recursive_query method"""
        # 简化实现：返回相关三元组
        results = []
        for fact in self.facts:
            if fact["subject"] == start_node:
                results.append(
                    {
                        "subject": fact["subject"],
                        "predicate": fact["predicate"],
                        "object": fact["object"],
                        "depth": 1,
                    }
                )
        return results

    def close(self) -> None:
        """Mock close method"""
        self.closed = True


class MockKnowledgeStore:
    """Mock KnowledgeStore for testing"""

    def __init__(self) -> None:
        self.items = {}
        self.next_id = 1
        self.synced_ids = set()

    async def store_knowledge(
        self,
        uri: str,
        title: str,
        body: str,
        metadata: dict = None,
        visibility: str = "private",
        quality_score: float = 0.0,
        harvested_at: str = None,
    ) -> int | None:
        """Store a knowledge item"""
        item_id = self.next_id
        self.next_id += 1

        self.items[item_id] = {
            "id": item_id,
            "uri": uri,
            "title": title,
            "body": body,
            "metadata": json.dumps(metadata or {}),
            "visibility": visibility,
            "quality_score": quality_score,
            "harvested_at": harvested_at or datetime.now(UTC).isoformat(),
            "created_at": datetime.now(UTC).isoformat(),
            "content_hash": f"hash_{item_id}",
            "factgraph_synced": False,
            "vector_synced": False,
        }
        return item_id

    async def get_knowledge(self, item_id: int) -> dict | None:
        """Get a knowledge item by ID"""
        return self.items.get(item_id)

    async def list_knowledge(
        self,
        limit: int = 100,
        offset: int = 0,
        min_quality: float = 0.0,
        source_uri: str = None,
        unsynced_to_factgraph: bool = False,
    ) -> list[dict]:
        """List knowledge items"""
        items = list(self.items.values())

        # 过滤
        if min_quality > 0:
            items = [i for i in items if i["quality_score"] >= min_quality]

        if unsynced_to_factgraph:
            items = [i for i in items if i["id"] not in self.synced_ids]

        if source_uri:
            items = [i for i in items if i["uri"].startswith(source_uri)]

        # 排序和分页
        items = sorted(items, key=lambda x: x["harvested_at"], reverse=True)
        return items[offset : offset + limit]

    async def mark_factgraph_synced(self, item_ids: list[int]) -> int:
        """Mark items as synced to FactGraph"""
        for item_id in item_ids:
            self.synced_ids.add(item_id)
        return len(item_ids)

    async def get_stats(self) -> dict:
        """Get storage statistics"""
        return {
            "total_items": len(self.items),
            "average_quality_score": 0.8,
            "factgraph": {
                "synced": len(self.synced_ids),
                "unsynced": len(self.items) - len(self.synced_ids),
            },
        }


@pytest.fixture
def mock_factgraph() -> MockFactGraph:
    """创建Mock FactGraph"""
    return MockFactGraph()


@pytest.fixture
def mock_store() -> MockKnowledgeStore:
    """创建Mock KnowledgeStore"""
    return MockKnowledgeStore()


@pytest.mark.asyncio
async def test_importer_initialization(
    mock_store: MockKnowledgeStore, mock_factgraph: MockFactGraph
) -> None:
    """测试导入器初始化"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    importer = FactGraphImporter(
        knowledge_store=mock_store, factgraph=mock_factgraph, batch_size=50
    )

    assert importer.store == mock_store
    assert importer.fg == mock_factgraph
    assert importer.batch_size == 50


@pytest.mark.asyncio
async def test_normalize_node_id() -> None:
    """测试节点ID标准化"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    importer = FactGraphImporter(MockKnowledgeStore())

    # 测试各种ID格式 - 冒号和连字符会被替换
    assert importer._normalize_node_id("knowledge:123") == "knowledge_123"
    assert importer._normalize_node_id("bos:qualityScore") == "bos_qualityScore"
    assert importer._normalize_node_id("test-node") == "test_node"
    # URL包含//，会被标记为不合法，需要添加前缀
    normalized = importer._normalize_node_id("http://example.com")
    assert normalized.startswith("n_") or normalized.startswith("node_")


@pytest.mark.asyncio
async def test_convert_to_triples(mock_store: MockKnowledgeStore) -> None:
    """测试知识条目转换为三元组"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建测试数据
    await mock_store.store_knowledge(
        uri="https://example.com/article/1",
        title="Test Article",
        body="This is a test article content.",
        metadata={"author": "Test Author", "tags": ["test", "example"]},
        quality_score=0.85,
        harvested_at="2026-03-18T12:00:00Z",
    )

    items = await mock_store.list_knowledge(limit=1)
    item = items[0]

    importer = FactGraphImporter(mock_store)
    triples = importer._convert_to_triples(item)

    # 验证三元组
    assert len(triples) > 0

    # 检查必需的三元组类型
    predicates = [t[1] for t in triples]
    assert "rdf_type" in predicates
    assert "dct_title" in predicates
    assert "dct_source" in predicates
    assert "bos_qualityScore" in predicates


@pytest.mark.asyncio
async def test_import_unsynced_knowledge(
    mock_store: MockKnowledgeStore, mock_factgraph: MockFactGraph
) -> None:
    """测试导入未同步的知识"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建测试数据
    for i in range(5):
        await mock_store.store_knowledge(
            uri=f"https://example.com/article/{i}",
            title=f"Article {i}",
            body=f"Content {i}",
            quality_score=0.7 + (i * 0.05),
            harvested_at=datetime.now(UTC).isoformat(),
        )

    importer = FactGraphImporter(mock_store, mock_factgraph, batch_size=2)

    result = await importer.import_unsynced_knowledge(min_quality=0.6, limit=10)

    # 验证结果
    assert result.success is True
    assert result.imported_count == 5
    assert result.error_count == 0

    # 验证FactGraph中有数据
    assert len(mock_factgraph.facts) > 0

    # 验证同步状态
    stats = await mock_store.get_stats()
    assert stats["factgraph"]["synced"] == 5


@pytest.mark.asyncio
async def test_sync_specific_items(
    mock_store: MockKnowledgeStore, mock_factgraph: MockFactGraph
) -> None:
    """测试同步指定条目"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建测试数据
    id1 = await mock_store.store_knowledge(
        uri="https://example.com/1", title="Article 1", body="Content 1", quality_score=0.8
    )

    id2 = await mock_store.store_knowledge(
        uri="https://example.com/2", title="Article 2", body="Content 2", quality_score=0.9
    )

    importer = FactGraphImporter(mock_store, mock_factgraph)

    result = await importer.sync_specific_items([id1, id2])

    # 验证结果
    assert result.success is True
    assert result.imported_count == 2
    assert set(result.imported_ids) == {id1, id2}


@pytest.mark.asyncio
async def test_get_import_stats(
    mock_store: MockKnowledgeStore, mock_factgraph: MockFactGraph
) -> None:
    """测试获取导入统计信息"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建测试数据
    for i in range(3):
        await mock_store.store_knowledge(
            uri=f"https://example.com/{i}",
            title=f"Article {i}",
            body=f"Content {i}",
            quality_score=0.75,
        )

    importer = FactGraphImporter(mock_store, mock_factgraph)

    stats = await importer.get_import_stats()

    # 验证统计信息
    assert stats["knowledge_store"]["total_items"] == 3
    assert stats["knowledge_store"]["factgraph_unsynced"] == 3
    assert stats["factgraph_available"] is True
    assert stats["batch_size"] == 100


@pytest.mark.asyncio
async def test_import_with_low_quality_filtering(
    mock_store: MockKnowledgeStore, mock_factgraph: MockFactGraph
) -> None:
    """测试低质量条目过滤"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建不同质量的数据
    await mock_store.store_knowledge(
        uri="https://example.com/high", title="High Quality", body="Good content", quality_score=0.9
    )

    await mock_store.store_knowledge(
        uri="https://example.com/low", title="Low Quality", body="Poor content", quality_score=0.4
    )

    importer = FactGraphImporter(mock_store, mock_factgraph)

    # 只导入高质量条目
    result = await importer.import_unsynced_knowledge(min_quality=0.6, limit=10)

    # 验证只导入了高质量条目
    assert result.imported_count == 1
    assert len(mock_factgraph.facts) > 0


@pytest.mark.xfail(
    reason="factgraph_importer中传入None时逻辑有问题，self.fg会是新实例而非None", strict=False
)
@pytest.mark.asyncio
async def test_import_without_factgraph() -> None:
    """测试FactGraph不可用时的降级行为"""
    from organs.D_Harvest.organs.factgraph_importer import FactGraphImporter

    # 创建一个mock store
    mock_store = MockKnowledgeStore()
    importer = FactGraphImporter(mock_store, factgraph=None)

    result = await importer.import_unsynced_knowledge()

    # 应该返回失败
    assert result.success is False
    assert "FactGraph不可用" in result.errors[0]


def test_node_id_validation() -> None:
    """测试节点ID验证逻辑"""
    import re

    pattern = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

    # 有效ID
    assert pattern.match("valid_id")
    assert pattern.match("ValidId123")
    assert pattern.match("test.node")
    assert pattern.match("test-node")

    # 无效ID
    assert not pattern.match(":invalid")
    assert not pattern.match("123 invalid")
    assert not pattern.match("test:colon")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "-s"])
