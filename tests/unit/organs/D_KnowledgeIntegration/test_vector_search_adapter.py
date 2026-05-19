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
# Test Vector Search Adapter ≡ Test
# 内涵 ≝ {Test, Vector, Search, Adapter}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVectorSearchAdapter)}
# 功能 ⊢ {Test_Vector, Vector_Search, Search_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: test
# status: active
# ---
"""
向量搜索适配器单元测试

测试 VectorSearchAdapter 的功能，包括:
- 嵌入缓存
- 多种提供商支持
- 降级机制
- 相似度计算
"""


from unittest.mock import MagicMock

import numpy as np
import pytest

# 尝试导入被测试模块
try:
    from organs.D_KnowledgeIntegration.services import (
        vector_search_adapter as vector_search_adapter_module,
    )
    from organs.D_KnowledgeIntegration.services.vector_search_adapter import (
        EmbeddingCache,
        VectorSearchAdapter,
        create_hybrid_search_adapter,
        get_vector_search_adapter,
    )
    HAS_ADAPTER = True
except ImportError:
    HAS_ADAPTER = False

pytestmark = pytest.mark.skipif(not HAS_ADAPTER, reason="VectorSearchAdapter not available")


class TestEmbeddingCache:
    """测试嵌入缓存功能"""

    def test_cache_hit_miss(self):
        """测试缓存命中和未命中"""
        cache = EmbeddingCache(ttl_seconds=60, max_size=10)

        # 第一次访问 - 未命中
        vec1 = cache.get("test text")
        assert vec1 is None
        assert cache.get_stats()["misses"] == 1

        # 设置缓存
        vec = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        cache.set("test text", vec)

        # 第二次访问 - 命中
        vec2 = cache.get("test text")
        assert vec2 is not None
        assert np.array_equal(vec2, vec)
        assert cache.get_stats()["hits"] == 1

    def test_cache_ttl_expiration(self):
        """测试缓存TTL过期"""
        cache = EmbeddingCache(ttl_seconds=0, max_size=10)  # 立即过期

        vec = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        cache.set("test text", vec)

        # 应该过期
        vec2 = cache.get("test text")
        assert vec2 is None

    def test_cache_ttl_expires_at_exact_boundary(self, monkeypatch):
        """TTL 边界命中时也应视为过期。"""
        cache = EmbeddingCache(ttl_seconds=0, max_size=10)
        monkeypatch.setattr(
            vector_search_adapter_module.time,
            "time",
            lambda: 1000.0,
        )

        vec = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        cache.set("boundary text", vec)

        assert cache.get("boundary text") is None

    def test_cache_lru_eviction(self):
        """测试LRU驱逐策略"""
        cache = EmbeddingCache(ttl_seconds=60, max_size=3)

        # 填满缓存
        for i in range(3):
            vec = np.array([float(i)], dtype=np.float32)
            cache.set(f"text{i}", vec)

        assert cache.get_stats()["size"] == 3

        # 添加第4项，应该驱逐最久未使用的
        vec = np.array([99.0], dtype=np.float32)
        cache.set("text3", vec)

        assert cache.get_stats()["size"] == 3
        # text0 应该被驱逐
        assert cache.get("text0") is None

    def test_cache_clear(self):
        """测试清空缓存"""
        cache = EmbeddingCache(max_size=10)

        vec = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        cache.set("test", vec)

        assert cache.get_stats()["size"] == 1

        cache.clear()
        assert cache.get_stats()["size"] == 0


class TestVectorSearchAdapter:
    """测试向量搜索适配器"""

    @pytest.fixture
    def mock_provider(self):
        """创建模拟的嵌入提供商"""
        provider = MagicMock()
        provider.dimension = 128

        async def mock_embed(texts):
            # 返回确定性的模拟向量
            result = []
            for text in texts:
                # 基于文本长度生成简单向量
                vec = np.ones(128, dtype=np.float32) * (len(text) % 10) / 10.0
                result.append(vec.tolist())
            return result

        provider.embed = mock_embed
        return provider

    @pytest.mark.asyncio
    async def test_get_embedding_with_provider(self, mock_provider):
        """测试使用提供商获取嵌入"""
        adapter = VectorSearchAdapter(provider=mock_provider)

        vec = await adapter.get_embedding("test text")

        assert vec is not None
        assert vec.shape == (128,)
        assert isinstance(vec, np.ndarray)

    @pytest.mark.asyncio
    async def test_get_embedding_cache(self):
        """测试嵌入缓存功能"""
        provider = MagicMock()
        provider.dimension = 64

        call_count = [0]

        async def mock_embed(texts):
            call_count[0] += 1
            vecs = [np.ones(64, dtype=np.float32) for _ in texts]
            return [v.tolist() for v in vecs]

        provider.embed = mock_embed

        adapter = VectorSearchAdapter(provider=provider, enable_cache=True)

        # 第一次调用
        await adapter.get_embedding("test")
        assert call_count[0] == 1

        # 第二次调用应该使用缓存
        await adapter.get_embedding("test")
        assert call_count[0] == 1  # 没有增加

    @pytest.mark.asyncio
    async def test_fallback_embedding(self):
        """测试降级到hash embedding"""
        # 不提供提供商
        adapter = VectorSearchAdapter(provider=None)

        vec = await adapter.get_embedding("test text")

        assert vec is not None
        assert isinstance(vec, np.ndarray)
        # 降级embedding应该归一化
        norm = np.linalg.norm(vec)
        assert abs(norm - 1.0) < 0.001

        # 相同文本应该产生相同向量
        vec2 = await adapter.get_embedding("test text")
        assert np.allclose(vec, vec2)

        # 不同文本应该产生不同向量
        vec3 = await adapter.get_embedding("different text")
        assert not np.allclose(vec, vec3)

    @pytest.mark.asyncio
    async def test_get_embeddings_batch(self, mock_provider):
        """测试批量获取嵌入"""
        adapter = VectorSearchAdapter(provider=mock_provider)

        texts = ["text1", "text2", "text3"]
        vecs = await adapter.get_embeddings(texts)

        assert len(vecs) == 3
        for vec in vecs:
            assert vec.shape == (128,)

    @pytest.mark.asyncio
    async def test_cosine_similarity(self, mock_provider):
        """测试余弦相似度计算"""
        adapter = VectorSearchAdapter(provider=mock_provider)

        vec1 = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        vec2 = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        vec3 = np.array([1.0, 0.0, 0.0], dtype=np.float32)

        # 正交向量
        sim1 = adapter.cosine_similarity(vec1, vec2)
        assert abs(sim1) < 0.001

        # 相同向量
        sim2 = adapter.cosine_similarity(vec1, vec3)
        assert abs(sim2 - 1.0) < 0.001

        # 零向量
        vec_zero = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        sim3 = adapter.cosine_similarity(vec1, vec_zero)
        assert sim3 == 0.0

    @pytest.mark.asyncio
    async def test_search_similar(self, mock_provider):
        """测试相似度搜索"""
        adapter = VectorSearchAdapter(provider=mock_provider)

        candidates = [
            "machine learning algorithms",
            "deep neural networks",
            "french cuisine recipes",
            "data science python",
        ]

        results = await adapter.search_similar(
            query="AI and ML",
            candidates=candidates,
            top_k=2,
            min_score=0.0,
        )

        assert len(results) <= 2
        # 每个结果应该是 (文本, 分数) 元组
        for text, score in results:
            assert isinstance(text, str)
            assert isinstance(score, float)
            assert 0.0 <= score <= 1.0

    @pytest.mark.asyncio
    async def test_get_stats(self, mock_provider):
        """测试统计信息"""
        adapter = VectorSearchAdapter(provider=mock_provider)

        await adapter.get_embedding("test")
        await adapter.get_embedding("test")  # 缓存命中

        stats = adapter.get_stats()

        assert "dimension" in stats
        assert "total_embeddings" in stats
        assert stats["total_embeddings"] == 2

    def test_get_vector_search_adapter_singleton(self):
        """测试全局单例"""
        adapter1 = get_vector_search_adapter(force_new=True)
        adapter2 = get_vector_search_adapter()

        # 应该返回同一个实例
        assert adapter1 is adapter2

    def test_create_hybrid_search_adapter(self):
        """测试创建混合搜索适配器"""
        adapter = create_hybrid_search_adapter(
            primary_provider="mock",
            enable_semantic_cache=True,
        )

        assert adapter is not None
        assert adapter._cache is not None


@pytest.mark.skipif(not HAS_ADAPTER, reason="VectorSearchAdapter not available")
class TestVectorSearchIntegration:
    """集成测试 - 验证与 D-Harvest embeddings 的兼容性"""

    def test_harvest_embeddings_import(self):
        """测试能否导入 D-Harvest embeddings"""
        try:
            from organs.D_Harvest.embeddings import (
                create_provider,
            )

            # 创建 mock 提供商
            provider = create_provider(provider_type="mock")
            assert provider is not None
            assert hasattr(provider, "dimension")
            assert hasattr(provider, "embed")

        except ImportError as e:
            pytest.skip(f"D-Harvest embeddings not available: {e}")

    @pytest.mark.asyncio
    async def test_adapter_with_harvest_mock_provider(self):
        """测试适配器使用 D-Harvest mock 提供商"""
        try:
            from organs.D_Harvest.embeddings import create_provider

            provider = create_provider(provider_type="mock")
            adapter = VectorSearchAdapter(provider=provider)

            vec = await adapter.get_embedding("test query")

            assert vec is not None
            assert isinstance(vec, np.ndarray)

        except ImportError:
            pytest.skip("D-Harvest embeddings not available")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
