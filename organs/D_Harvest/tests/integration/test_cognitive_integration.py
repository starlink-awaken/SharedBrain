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
# Test Cognitive Integration ≡ Test
# 内涵 ≝ {Test, Cognitive, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestCognitiveIntegration)}
# 功能 ⊢ {Test_Cognitive, Cognitive_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
CognitiveLoop 集成测试

验证 D-Harvest 与 CognitiveLoop 的集成：
1. 知识查询接口正常工作
2. CognitiveLoop 能够在 THINK 阶段获取知识
3. 知识上下文正确注入
"""

import tempfile
from collections.abc import AsyncGenerator, Generator
from pathlib import Path
from typing import Any

import pytest

# 跳过测试的条件标记
try:
    from organs.D_Harvest.integration.cognitive_provider import (
        CognitiveLoopKnowledgeProvider,
    )
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False


pytestmark = pytest.mark.skipif(not HAS_DEPS, reason="D_Harvest dependencies not available")


@pytest.fixture
def temp_db() -> Generator[Path]:
    """创建临时数据库"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        yield db_path


@pytest.fixture
async def knowledge_store(temp_db: Path) -> AsyncGenerator[KnowledgeStore]:
    """创建测试用的 KnowledgeStore"""
    store = KnowledgeStore(db_path=temp_db)
    yield store
    store.close()


@pytest.fixture
async def provider(
    knowledge_store: KnowledgeStore,
) -> AsyncGenerator[CognitiveLoopKnowledgeProvider]:
    """创建测试用的 KnowledgeProvider（使用 LIKE 查询避免 BM25 缓存问题）"""
    # 使用自定义 provider，禁用 BM25 以简化测试
    provider = CognitiveLoopKnowledgeProvider(knowledge_store=knowledge_store)
    # 覆盖搜索方法，使用简单 LIKE 查询

    async def simple_search(
        query: str,
        limit: int = 20,
        min_quality: float = 0.0,
        use_bm25: bool = False,
    ) -> list[dict[str, Any]]:
        """使用简单 LIKE 查询"""
        conn = knowledge_store._get_connection()
        cursor = conn.cursor()
        search_pattern = f"%{query}%"
        cursor.execute(
            """
            SELECT * FROM knowledge_items
            WHERE quality_score >= ?
            AND (title LIKE ? OR body LIKE ?)
            ORDER BY quality_score DESC, harvested_at DESC
            LIMIT ?
        """,
            (min_quality, search_pattern, search_pattern, limit),
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    knowledge_store.search_knowledge = simple_search
    yield provider


@pytest.mark.asyncio
async def test_query_for_thinking_basic(
    provider: CognitiveLoopKnowledgeProvider, knowledge_store: KnowledgeStore
) -> None:
    """测试基本的知识查询功能"""
    from datetime import UTC, datetime

    # 插入测试数据（确保包含查询关键词）
    await knowledge_store.store_knowledge(
        uri="https://example.com/test1",
        title="Python Programming Best Practices",
        body="This article covers Python programming best practices and patterns.",
        quality_score=0.85,
        harvested_at=datetime.now(UTC).isoformat(),
    )

    await knowledge_store.store_knowledge(
        uri="https://example.com/test2",
        title="Async Programming Guide",
        body="Guide to async/await programming in Python with examples.",
        quality_score=0.90,
        harvested_at=datetime.now(UTC).isoformat(),
    )

    # 查询知识（使用简单查询词确保匹配多条）
    context = await provider.query_for_thinking(
        context={"topic": "Python"},  # 使用简单查询词
        max_results=5,
    )

    # 验证结果
    assert context.query == "Python"
    assert len(context.items) == 2
    assert context.total_available == 2

    # 验证评分
    for item in context.items:
        assert item.quality_score >= 0.6
        assert 0 <= item.freshness_score <= 1
        assert item.relevance_score > 0


@pytest.mark.asyncio
async def test_empty_results(provider: CognitiveLoopKnowledgeProvider) -> None:
    """测试空结果处理"""
    context = await provider.query_for_thinking(
        context={"topic": "nonexistent topic xyz123"},
        max_results=5,
    )

    assert len(context.items) == 0
    assert "No relevant knowledge" in context.context_summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
