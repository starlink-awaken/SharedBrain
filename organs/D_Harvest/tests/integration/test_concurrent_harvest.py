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
# Test Concurrent Harvest ≡ Test
# 内涵 ≝ {Test, Concurrent, Harvest}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestConcurrentHarvest)}
# 功能 ⊢ {Test_Concurrent, Concurrent_Harvest, Harvest_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
并行收割集成测试

验证 D-Harvest 并行收割功能：
1. 多源并行收割正常工作
2. 并发数限制生效
3. 错误处理和隔离
4. 进度跟踪和报告
5. 超时控制
"""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# 跳过测试的条件标记
try:
    from organs.D_Harvest.extractors.base import IContentExtractor
    from organs.D_Harvest.orchestrator import HarvestOrchestrator, HarvestResult
    from organs.D_Harvest.quality.gate import QualityGate
    from organs.D_Harvest.sources.registry import DataSource, SourceRegistry
    from organs.D_Harvest.utils.concurrent import (
        ConcurrencyManager,
        ConcurrentBatchResult,
        ProgressTracker,
    )

    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False


pytestmark = pytest.mark.skipif(not HAS_DEPS, reason="D_Harvest dependencies not available")


@pytest.fixture
def mock_source_registry() -> MagicMock:
    """创建模拟的 SourceRegistry"""
    registry = MagicMock(spec=SourceRegistry)
    registry.sources = {}

    def mock_get_source(source_id: str) -> object:
        return registry.sources.get(source_id)

    registry.get_source = mock_get_source
    return registry


@pytest.fixture
def mock_extractor() -> MagicMock:
    """创建模拟的 IContentExtractor"""
    extractor = MagicMock(spec=IContentExtractor)
    return extractor


@pytest.fixture
def mock_quality_gate() -> MagicMock:
    """创建模拟的 QualityGate"""
    gate = MagicMock(spec=QualityGate)
    return gate


@pytest.fixture
def orchestrator(
    mock_source_registry: MagicMock,
    mock_extractor: MagicMock,
    mock_quality_gate: MagicMock,
    tmp_path: Path,
) -> HarvestOrchestrator:
    """创建测试用的 HarvestOrchestrator"""
    orchestrator = HarvestOrchestrator(
        source_registry=mock_source_registry,
        content_extractor=mock_extractor,
        quality_gate=mock_quality_gate,
        checkpoint_dir=tmp_path / "checkpoints",
    )
    return orchestrator


@pytest.mark.asyncio
async def test_concurrency_manager_execute() -> None:
    """测试 ConcurrencyManager 单任务执行"""
    manager = ConcurrencyManager(max_concurrent=2)

    async def mock_operation(source_id: str) -> str:
        await asyncio.sleep(0.01)  # 模拟操作
        return f"result-{source_id}"

    result = await manager.execute(mock_operation, "test-source")

    assert result.success is True
    assert result.data == "result-test-source"
    assert result.source_id == "test-source"
    assert result.execution_time > 0


@pytest.mark.asyncio
async def test_concurrency_manager_execute_with_timeout() -> None:
    """测试 ConcurrencyManager 超时控制"""
    manager = ConcurrencyManager(max_concurrent=2)

    async def slow_operation(source_id: str) -> str:
        await asyncio.sleep(1.0)  # 慢操作
        return f"result-{source_id}"

    result = await manager.execute(slow_operation, "test-source", timeout=0.05)

    assert result.success is False
    assert isinstance(result.error, asyncio.TimeoutError)


@pytest.mark.asyncio
async def test_concurrency_manager_execute_with_error() -> None:
    """测试 ConcurrencyManager 错误处理"""
    manager = ConcurrencyManager(max_concurrent=2)

    async def error_operation(source_id: str) -> str:
        raise ValueError("Test error")

    result = await manager.execute(error_operation, "test-source")

    assert result.success is False
    assert isinstance(result.error, ValueError)


@pytest.mark.asyncio
async def test_concurrency_manager_execute_batch() -> None:
    """测试 ConcurrencyManager 批量执行"""
    manager = ConcurrencyManager(max_concurrent=3)

    async def mock_operation(source_id: str) -> str:
        await asyncio.sleep(0.01)
        return f"result-{source_id}"

    source_ids = ["source-1", "source-2", "source-3", "source-4", "source-5"]
    result = await manager.execute_batch(mock_operation, source_ids)

    assert isinstance(result, ConcurrentBatchResult)
    assert result.success_count == 5
    assert result.failure_count == 0
    assert result.all_succeeded is True
    assert result.success_rate == 1.0
    assert len(result.results) == 5
    assert result.total_time > 0


@pytest.mark.asyncio
async def test_concurrency_manager_concurrency_limit() -> None:
    """测试并发数限制"""
    max_concurrent = 2
    manager = ConcurrencyManager(max_concurrent=max_concurrent)

    active_count = 0
    max_active = 0
    lock = asyncio.Lock()

    async def count_operation(source_id: str) -> str:
        nonlocal active_count, max_active
        async with lock:
            active_count += 1
            max_active = max(max_active, active_count)

        await asyncio.sleep(0.05)  # 足够长的时间观察并发

        async with lock:
            active_count -= 1

        return f"result-{source_id}"

    source_ids = ["source-1", "source-2", "source-3", "source-4"]
    await manager.execute_batch(count_operation, source_ids)

    # 验证最大并发数没有超过限制
    assert max_active <= max_concurrent


@pytest.mark.asyncio
async def test_progress_tracker() -> None:
    """测试进度跟踪器"""
    tracker = ProgressTracker(total=10)

    assert tracker.total == 10
    assert tracker.completed == 0
    assert tracker.progress_percentage == 0.0

    await tracker.record_success()
    assert tracker.completed == 1
    assert tracker.succeeded == 1
    assert tracker.progress_percentage == 10.0

    await tracker.record_failure()
    assert tracker.completed == 2
    assert tracker.failed == 1
    assert tracker.progress_percentage == 20.0

    stats = tracker.to_dict()
    assert stats["total"] == 10
    assert stats["completed"] == 2
    assert stats["succeeded"] == 1
    assert stats["failed"] == 1
    assert stats["remaining"] == 8


@pytest.mark.asyncio
async def test_harvest_multiple_basic(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试并行收割基本功能"""
    # 设置模拟数据源
    for i in range(3):
        source_id = f"test-source-{i}"
        mock_source_registry.sources[source_id] = DataSource(
            source_id=source_id,
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": f"https://example{i}.com"},
        )

    source_ids = ["test-source-0", "test-source-1", "test-source-2"]

    # 模拟 harvest_cycle 返回成功
    with patch.object(orchestrator, "harvest_cycle", new_callable=AsyncMock) as mock_harvest:
        mock_harvest.side_effect = [
            HarvestResult(success=True, items_count=5),
            HarvestResult(success=True, items_count=3),
            HarvestResult(success=True, items_count=7),
        ]

        results = await orchestrator.harvest_multiple(source_ids, max_concurrent=2)

    assert len(results) == 3
    assert all(r.success for r in results.values())
    assert results["test-source-0"].items_count == 5
    assert results["test-source-1"].items_count == 3
    assert results["test-source-2"].items_count == 7


@pytest.mark.asyncio
async def test_harvest_multiple_with_errors(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试并行收割错误处理"""
    # 设置模拟数据源
    for i in range(3):
        source_id = f"test-source-{i}"
        mock_source_registry.sources[source_id] = DataSource(
            source_id=source_id,
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": f"https://example{i}.com"},
        )

    source_ids = ["test-source-0", "test-source-1", "test-source-2"]

    # 模拟 harvest_cycle 部分失败
    with patch.object(orchestrator, "harvest_cycle", new_callable=AsyncMock) as mock_harvest:
        mock_harvest.side_effect = [
            HarvestResult(success=True, items_count=5),
            HarvestResult(success=False, error="Connection error", error_type="temporary"),
            HarvestResult(success=True, items_count=7),
        ]

        results = await orchestrator.harvest_multiple(source_ids, max_concurrent=2)

    assert len(results) == 3
    assert results["test-source-0"].success is True
    assert results["test-source-1"].success is False
    assert results["test-source-1"].error == "Connection error"
    assert results["test-source-2"].success is True


@pytest.mark.asyncio
async def test_harvest_multiple_progress_callback(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试并行收割进度回调"""
    # 设置模拟数据源
    for i in range(3):
        source_id = f"test-source-{i}"
        mock_source_registry.sources[source_id] = DataSource(
            source_id=source_id,
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": f"https://example{i}.com"},
        )

    source_ids = ["test-source-0", "test-source-1", "test-source-2"]

    progress_calls = []

    def progress_callback(
        completed: int, total: int, source_id: str, result: HarvestResult
    ) -> None:
        progress_calls.append(
            {
                "completed": completed,
                "total": total,
                "source_id": source_id,
                "success": result.success,
            }
        )

    with patch.object(orchestrator, "harvest_cycle", new_callable=AsyncMock) as mock_harvest:
        mock_harvest.side_effect = [
            HarvestResult(success=True, items_count=5),
            HarvestResult(success=True, items_count=3),
            HarvestResult(success=True, items_count=7),
        ]

        await orchestrator.harvest_multiple(
            source_ids, max_concurrent=2, progress_callback=progress_callback
        )

    # 验证进度回调被调用
    assert len(progress_calls) == 3
    # 验证回调参数
    for call in progress_calls:
        assert call["total"] == 3
        assert call["success"] is True


@pytest.mark.asyncio
async def test_harvest_all_enabled(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试收割所有启用的数据源"""
    # 设置模拟数据源（部分启用，部分禁用）
    mock_source_registry.sources = {
        "enabled-1": DataSource(
            source_id="enabled-1",
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": "https://example1.com"},
        ),
        "enabled-2": DataSource(
            source_id="enabled-2",
            type="api",
            connector_class="organs.D_Harvest.sources.connectors.api:ApiSourceConnector",
            extractor_class="organs.D_Harvest.extractors.json:JsonContentExtractor",
            schedule="0 */2 * * *",
            enabled=True,
            config={"url": "https://api.example2.com"},
        ),
        "disabled-1": DataSource(
            source_id="disabled-1",
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=False,  # 禁用
            config={"url": "https://example3.com"},
        ),
    }

    with patch.object(orchestrator, "harvest_cycle", new_callable=AsyncMock) as mock_harvest:
        mock_harvest.return_value = HarvestResult(success=True, items_count=5)

        results = await orchestrator.harvest_all_enabled(max_concurrent=2)

    # 只应该收割启用的源
    assert len(results) == 2
    assert "enabled-1" in results
    assert "enabled-2" in results
    assert "disabled-1" not in results


@pytest.mark.asyncio
async def test_harvest_multiple_empty_list(orchestrator: HarvestOrchestrator) -> None:
    """测试空列表处理"""
    results = await orchestrator.harvest_multiple([])
    assert results == {}


@pytest.mark.asyncio
async def test_harvest_statistics(orchestrator: HarvestOrchestrator) -> None:
    """测试收割统计信息"""
    results = {
        "source-1": HarvestResult(success=True, items_count=10),
        "source-2": HarvestResult(success=True, items_count=5),
        "source-3": HarvestResult(success=False, error="Connection error", error_type="temporary"),
        "source-4": HarvestResult(success=False, error="Invalid config", error_type="permanent"),
    }

    stats = orchestrator.get_harvest_statistics(results)

    assert stats["total_sources"] == 4
    assert stats["succeeded"] == 2
    assert stats["failed"] == 2
    assert stats["success_rate"] == 0.5
    assert stats["total_items_harvested"] == 15
    assert stats["error_breakdown"]["temporary"] == 1
    assert stats["error_breakdown"]["permanent"] == 1


@pytest.mark.asyncio
async def test_harvest_multiple_concurrency_safety(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试并发安全性"""
    num_sources = 10

    # 设置模拟数据源
    for i in range(num_sources):
        source_id = f"concurrent-test-{i}"
        mock_source_registry.sources[source_id] = DataSource(
            source_id=source_id,
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": f"https://example{i}.com"},
        )

    source_ids = [f"concurrent-test-{i}" for i in range(num_sources)]

    # 并发调用计数
    active_count = 0
    max_active = 0
    lock = asyncio.Lock()

    async def counting_harvest(source_id: str) -> HarvestResult:
        nonlocal active_count, max_active
        async with lock:
            active_count += 1
            max_active = max(max_active, active_count)

        await asyncio.sleep(0.02)

        async with lock:
            active_count -= 1

        return HarvestResult(success=True, items_count=1)

    with patch.object(orchestrator, "harvest_cycle", side_effect=counting_harvest):
        results = await orchestrator.harvest_multiple(source_ids, max_concurrent=3)

    # 验证并发限制生效
    assert max_active <= 3
    assert len(results) == num_sources
    assert all(r.success for r in results.values())


@pytest.mark.asyncio
async def test_harvest_multiple_error_isolation(
    orchestrator: HarvestOrchestrator, mock_source_registry: MagicMock
) -> None:
    """测试错误隔离 - 一个源失败不影响其他源"""
    for i in range(3):
        source_id = f"isolation-test-{i}"
        mock_source_registry.sources[source_id] = DataSource(
            source_id=source_id,
            type="web",
            connector_class="organs.D_Harvest.sources.connectors.web:WebSourceConnector",
            extractor_class="organs.D_Harvest.extractors.html:HtmlContentExtractor",
            schedule="0 */1 * * *",
            enabled=True,
            config={"url": f"https://example{i}.com"},
        )

    source_ids = ["isolation-test-0", "isolation-test-1", "isolation-test-2"]

    call_order = []

    async def error_in_middle(source_id: str) -> HarvestResult:
        call_order.append(source_id)
        if source_id == "isolation-test-1":
            raise ValueError("Intentional error")
        return HarvestResult(success=True, items_count=1)

    with patch.object(orchestrator, "harvest_cycle", side_effect=error_in_middle):
        results = await orchestrator.harvest_multiple(source_ids, max_concurrent=3)

    # 所有源都应该被处理
    assert len(results) == 3
    assert "isolation-test-0" in results
    assert "isolation-test-1" in results
    assert "isolation-test-2" in results

    # 验证错误不影响其他源
    assert results["isolation-test-0"].success is True
    assert results["isolation-test-1"].success is False
    assert results["isolation-test-2"].success is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
