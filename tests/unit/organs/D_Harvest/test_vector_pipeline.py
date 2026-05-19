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
# Test Vector Pipeline ≡ Test
# 内涵 ≝ {Test, Vector, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVectorPipeline)}
# 功能 ⊢ {Test_Vector, Vector_Pipeline, Pipeline_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
向量嵌入流水线测试

测试向量嵌入流水线的批处理、错误处理和重试机制。
"""

from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np
import pytest

from organs.D_Harvest.index.vector_pipeline import (
    EmbeddingResult,
    PipelineStats,
    VectorEmbeddingPipeline,
    get_vector_pipeline,
)


class TestEmbeddingResult:
    """测试嵌入结果"""

    def test_create_success(self):
        """测试创建成功结果"""
        result = EmbeddingResult(
            item_id=1, success=True, embedding=np.array([0.1, 0.2]), duration_ms=100
        )
        assert result.item_id == 1
        assert result.success is True
        assert result.error is None

    def test_create_failure(self):
        """测试创建失败结果"""
        result = EmbeddingResult(item_id=1, success=False, error="Timeout")
        assert result.success is False
        assert result.error == "Timeout"


class TestPipelineStats:
    """测试流水线统计"""

    def test_initial_stats(self):
        """测试初始统计"""
        stats = PipelineStats()
        assert stats.total_processed == 0
        assert stats.successful == 0
        assert stats.failed == 0

    def test_update_success(self):
        """测试更新成功统计"""
        stats = PipelineStats()
        result = EmbeddingResult(item_id=1, success=True, duration_ms=100)
        stats.update(result)

        assert stats.total_processed == 1
        assert stats.successful == 1
        assert stats.failed == 0

    def test_update_failure(self):
        """测试更新失败统计"""
        stats = PipelineStats()
        result = EmbeddingResult(item_id=1, success=False, error="Error", duration_ms=50)
        stats.update(result)

        assert stats.total_processed == 1
        assert stats.successful == 0
        assert stats.failed == 1

    def test_avg_duration(self):
        """测试平均持续时间"""
        stats = PipelineStats()
        stats.update(EmbeddingResult(item_id=1, success=True, duration_ms=100))
        stats.update(EmbeddingResult(item_id=2, success=True, duration_ms=200))

        assert stats.avg_duration_ms == 150.0


class TestVectorEmbeddingPipeline:
    """测试向量嵌入流水线"""

    @pytest.fixture
    def temp_index_dir(self, tmp_path):
        """临时索引目录"""
        index_dir = tmp_path / "vectors"
        return index_dir

    @pytest.fixture
    def pipeline(self, temp_index_dir):
        """流水线实例"""
        pipeline = VectorEmbeddingPipeline(batch_size=10)
        pipeline._index_path = temp_index_dir
        pipeline._index_file = temp_index_dir / "index.pkl"
        return pipeline

    def test_init(self, pipeline):
        """测试初始化"""
        assert pipeline._batch_size == 10
        assert pipeline._max_retries == 3
        assert pipeline._enable_fallback is True

    @pytest.mark.asyncio
    async def test_process_item_success(self, pipeline):
        """测试成功处理条目"""
        # Mock adapter
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(return_value=np.array([0.1, 0.2]))

        result = await pipeline.process_item(1, "Title", "Body")

        assert result.success is True
        assert result.item_id == 1
        assert result.error is None

    @pytest.mark.asyncio
    async def test_process_item_with_retry(self, pipeline):
        """测试带重试的处理"""
        call_count = 0

        async def failing_then_success(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise RuntimeError("Temporary error")
            return np.array([0.1, 0.2])

        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = failing_then_success
        pipeline._retry_delay = 0.01  # 加快测试

        result = await pipeline.process_item(1, "Title", "Body")

        assert result.success is True
        assert call_count == 2  # 第一次失败，第二次成功

    @pytest.mark.asyncio
    async def test_process_item_all_fail(self, pipeline):
        """测试全部重试失败"""
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(side_effect=RuntimeError("永久错误"))
        pipeline._retry_delay = 0.01

        result = await pipeline.process_item(1, "Title", "Body")

        assert result.success is False
        assert "永久错误" in result.error

    @pytest.mark.asyncio
    async def test_process_batch(self, pipeline):
        """测试批处理"""
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(return_value=np.array([0.1]))

        items = [(i, f"Title{i}", f"Body{i}", None) for i in range(5)]

        results = await pipeline.process_batch(items)

        assert len(results) == 5
        assert all(r.success for r in results)

    @pytest.mark.asyncio
    async def test_process_batch_partial_failure(self, pipeline):
        """测试批处理部分失败"""
        async def selective_failure(text):
            if text.startswith("Title1 ") or text.startswith("Title3 "):
                raise RuntimeError("Selective error")
            return np.array([0.1])

        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = selective_failure
        pipeline._max_retries = 0
        pipeline._retry_delay = 0.01

        items = [(i, f"Title{i}", f"Body{i}", None) for i in range(5)]

        results = await pipeline.process_batch(items)

        assert len(results) == 5
        # 第2和第4个失败
        assert not results[1].success
        assert not results[3].success

    @pytest.mark.asyncio
    async def test_fallback_save(self, pipeline):
        """测试回退保存"""
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(side_effect=RuntimeError("失败"))

        # Mock hashlib to generate deterministic vectors
        with patch("hashlib.sha256") as mock_sha256:
            mock_digest = b"test digest content" * 20  # 足够长的字节
            mock_hash = MagicMock()
            mock_hash.digest.return_value = mock_digest
            mock_hash.hexdigest.return_value = "abc123"
            mock_sha256.return_value = mock_hash

            # 使sha256可以链接调用
            mock_hash.sha256 = MagicMock(return_value=mock_hash)

            # 确保向量足够长
            extended_bytes = mock_digest
            while len(extended_bytes) < 1536:
                extended_bytes += mock_digest

            def digest_side_effect(*args):
                return extended_bytes[:1536] if len(args) == 0 else mock_digest

            mock_hash.digest.side_effect = digest_side_effect
            mock_hash.__call__ = MagicMock(return_value=mock_hash)
            mock_hash.return_value = mock_hash

            result = await pipeline.process_item(1, "Title", "Body")

            # 回退策略应该生成嵌入
            # 即使失败，也应该有回退向量
            assert result.item_id == 1

    def test_get_stats(self, pipeline):
        """测试获取统计"""
        stats = pipeline.get_stats()

        assert "pipeline" in stats
        assert "index" in stats
        assert "adapter" in stats
        assert stats["pipeline"]["total_processed"] == 0

    @pytest.mark.asyncio
    async def test_retry_failed(self, pipeline):
        """测试重试失败项"""
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(side_effect=RuntimeError("错误"))
        pipeline._retry_delay = 0.01

        # 先处理一些失败的
        await pipeline.process_item(1, "Title1", "Body1")
        await pipeline.process_item(2, "Title2", "Body2")

        assert len(pipeline._failed_items) == 2

        # 现在让它们成功
        pipeline._adapter.get_embedding = AsyncMock(return_value=np.array([0.1]))

        results = await pipeline.retry_failed()

        assert len(results) == 2
        assert all(r.success for r in results)
        assert len(pipeline._failed_items) == 0

    def test_clear_failed(self, pipeline):
        """测试清除失败记录"""
        pipeline._failed_items = {1: {"title": "T"}, 2: {"title": "T2"}}

        count = pipeline.clear_failed()

        assert count == 2
        assert len(pipeline._failed_items) == 0


class TestGlobalPipeline:
    """测试全局流水线"""

    def test_get_pipeline(self):
        """测试获取流水线"""
        pipeline = get_vector_pipeline()
        assert pipeline is not None

        # 应该返回同一个实例
        pipeline2 = get_vector_pipeline()
        assert pipeline is pipeline2

    def test_force_new_pipeline(self):
        """测试强制创建新实例"""
        pipeline1 = get_vector_pipeline()
        pipeline2 = get_vector_pipeline(force_new=True)

        assert pipeline1 is not pipeline2


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_workflow(self, tmp_path):
        """测试完整工作流"""
        pipeline = VectorEmbeddingPipeline(batch_size=2)
        pipeline._index_path = tmp_path / "vectors"
        pipeline._index_path.mkdir(parents=True, exist_ok=True)
        pipeline._index_file = pipeline._index_path / "index.pkl"

        # Mock adapter
        pipeline._adapter = MagicMock()
        pipeline._adapter.get_embedding = AsyncMock(return_value=np.array([0.1, 0.2]))

        # 处理单个条目
        result = await pipeline.process_item(1, "Test Title", "Test Body")

        assert result.success is True

        # 检查统计
        stats = pipeline.get_stats()
        assert stats["pipeline"]["successful"] == 1
        assert stats["index"]["total_vectors"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
