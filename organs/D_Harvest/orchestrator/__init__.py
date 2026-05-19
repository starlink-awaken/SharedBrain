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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
知识收割编排器 - 支持故障恢复与生产级增强
"""
import json
import logging
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..extractors.base import IContentExtractor
    from ..quality.gate import QualityGate
    from ..sources.registry import SourceRegistry
    from ..storage.knowledge_store import KnowledgeStore
    from ..storage.markdown_file_adapter import MarkdownFileStorageAdapter
    from ..utils.deduplicator import ContentDeduplicator
    from ..utils.error_classifier import ErrorClassifier
    from ..utils.rate_limiter import RateLimiter
    from ..utils.retry import RetryExecutor
    from ..utils.versioning import ContentVersionTracker

utc = datetime.now(UTC)
_log = logging.getLogger(__name__)

_HARVEST_ORCHESTRATOR_OPERATIONAL_ERRORS = (
    AttributeError,
    ConnectionError,
    KeyError,
    OSError,
    PermissionError,
    RuntimeError,
    TimeoutError,
    TypeError,
    ValueError,
)
_HARVEST_ORCHESTRATOR_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "organs.D_Harvest",
)


def _is_supported_harvest_orchestrator_error(exc: BaseException) -> bool:
    return type(exc).__module__.startswith(_HARVEST_ORCHESTRATOR_SUPPORTED_ERROR_MODULE_PREFIXES)


@dataclass
class HarvestCheckpoint:
    """收割检查点 - 用于故障恢复"""

    step: str
    timestamp: str
    data: dict
    recoverable: bool = True

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "step": self.step,
            "timestamp": self.timestamp,
            "data": self.data,
            "recoverable": self.recoverable,
        }

    @classmethod
    def from_dict(cls, data: dict) -> HarvestCheckpoint:
        """Create from dictionary"""
        return cls(**data)


@dataclass
class HarvestResult:
    """收割结果"""

    success: bool
    items_count: int = 0
    error: str | None = None
    error_type: str | None = None
    checkpoints: list[HarvestCheckpoint] = field(default_factory=list)


class TemporaryError(Exception):
    """临时错误 - 可重试"""

    pass


class PermanentError(Exception):
    """永久错误 - 不可重试"""

    pass


class HarvestOrchestrator:
    """知识收割编排器 - 支持故障恢复与生产级增强"""

    def __init__(
        self,
        source_registry: SourceRegistry,
        content_extractor: IContentExtractor,
        quality_gate: QualityGate,
        knowledge_store: KnowledgeStore | None = None,
        checkpoint_dir: Path | None = None,
        retry_executor: RetryExecutor | None = None,
        rate_limiter: RateLimiter | None = None,
        deduplicator: ContentDeduplicator | None = None,
        error_classifier: ErrorClassifier | None = None,
        version_tracker: ContentVersionTracker | None = None,
        markdown_storage: MarkdownFileStorageAdapter | None = None,
    ) -> None:
        """
        Initialize orchestrator with production enhancements

        Args:
            source_registry: Source registry instance
            content_extractor: Content extractor instance
            quality_gate: Quality gate instance
            knowledge_store: Optional knowledge store for persistence
            checkpoint_dir: Directory for checkpoint files (default: .omc/checkpoints/)
            retry_executor: Optional retry executor for transient failures
            rate_limiter: Optional rate limiter for per-source throttling
            deduplicator: Optional content deduplication for duplicate prevention
            error_classifier: Optional error classifier for intelligent recovery
            version_tracker: Optional version tracker for audit trail
            markdown_storage: Optional MarkdownFileStorageAdapter for Markdown file output
        """
        self.sources = source_registry
        self.extractor = content_extractor
        self.quality = quality_gate
        self.knowledge_store = knowledge_store
        self.markdown_storage = markdown_storage
        self.checkpoint_dir = checkpoint_dir or Path(".omc/checkpoints/harvest")
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        # Import enhancement modules
        from ..utils.deduplicator import ContentDeduplicator
        from ..utils.error_classifier import ErrorClassifier
        from ..utils.rate_limiter import RateLimiter
        from ..utils.retry import RetryExecutor, RetryPolicy
        from ..utils.versioning import ContentVersionTracker

        # Production enhancements (dependency injection pattern)
        self.retry_executor = retry_executor or RetryExecutor(RetryPolicy())
        self.rate_limiter = rate_limiter or RateLimiter()
        self.deduplicator = deduplicator or ContentDeduplicator()
        self.error_classifier = error_classifier or ErrorClassifier()
        self.version_tracker = version_tracker or ContentVersionTracker()

    def _get_connector(self, source: DataSource) -> object:
        """
        获取数据源的connector实例

        Args:
            source: DataSource配置

        Returns:
            Connector实例
        """
        from ..sources.connectors.api import ApiSourceConnector
        from ..sources.connectors.web import WebSourceConfig, WebSourceConnector

        connector_map = {"web": WebSourceConnector, "api": ApiSourceConnector}

        connector_class = connector_map.get(source.type)
        if not connector_class:
            raise ValueError(f"Unsupported source type: {source.type}")

        # 将字典配置转换为配置对象
        if source.type == "web" and isinstance(source.config, dict):
            config = WebSourceConfig(**source.config)
            return connector_class(config)

        return connector_class(source.config)

    async def harvest_cycle(self, source_id: str) -> HarvestResult:
        """执行单次收割周期 - 带生产级增强保护"""
        try:
            # 1. Rate limiting check (ISC-12)
            if not await self.rate_limiter.check_limit(source_id):
                return HarvestResult(
                    success=False,
                    error=f"Rate limit exceeded for {source_id}",
                    error_type="temporary",
                )

            # 2. 获取数据
            source = self.sources.get_source(source_id)
            if not source:
                return HarvestResult(
                    success=False, error=f"Source not found: {source_id}", error_type="permanent"
                )

            # 3. Fetch raw content and extract structured knowledge
            connector = self._get_connector(source)

            async def _fetch_and_extract(sid: str) -> dict[str, object]:
                raw_content = await connector.fetch()
                structured = await self.extractor.extract(raw_content)
                return {"content": raw_content, "structured": structured, "source": sid}

            try:
                harvested = await self.retry_executor.execute_with_retry(
                    _fetch_and_extract, source_id
                )
            except _HARVEST_ORCHESTRATOR_OPERATIONAL_ERRORS as retry_error:
                if not _is_supported_harvest_orchestrator_error(retry_error):
                    raise
                # ISC-15/16/17: Classify error for recovery action
                category = self.error_classifier.classify(retry_error)
                should_retry = self.error_classifier.should_retry(category)
                recovery_action = self.error_classifier.get_recovery_action(category)

                _log.warning(
                    f"Harvest failed for {source_id}: {category.value} - {recovery_action}"
                )

                return HarvestResult(
                    success=False,
                    error=f"{category.value}: {str(retry_error)}",
                    error_type="temporary" if should_retry else "permanent",
                )

            # 4. Content deduplication check (ISC-13)
            content_str = str(harvested.get("content", ""))
            if await self.deduplicator.is_duplicate(content_str, source_id):
                _log.info(f"Duplicate content skipped for {source_id}")
                return HarvestResult(
                    success=True,
                    items_count=0,  # No new items harvested
                )

            # 5. Record version for audit trail (ISC-14)
            await self.version_tracker.record_version(
                source_id=source_id,
                content=content_str,
                metadata={"harvested_at": datetime.now(UTC).isoformat()},
            )

            # 6. Quality gate validation and storage
            structured_items = harvested.get("structured", [])
            if not structured_items:
                return HarvestResult(success=True, items_count=0)

            validated = await self.quality.validate(structured_items)
            passed_items = [v for v in validated if v.passed]

            # 7. Store validated knowledge
            stored_count = 0
            if self.knowledge_store and passed_items:
                for item in passed_items:
                    try:
                        result = await self.knowledge_store.store_knowledge(
                            uri=item.knowledge.uri,
                            title=item.knowledge.title,
                            body=item.knowledge.body,
                            metadata=item.knowledge.metadata,
                            visibility=item.knowledge.visibility,
                            quality_score=item.quality_score,
                        )
                        if result is not None:
                            stored_count += 1
                    except (OSError, ValueError, RuntimeError) as store_err:
                        _log.warning(f"Failed to store item from {source_id}: {store_err}")

            # 7.5. Store to Markdown files (optional)
            if self.markdown_storage and passed_items:
                for item in passed_items:
                    try:
                        # Get category from source metadata
                        metadata = getattr(source, "metadata", {}) or {}
                        category = metadata.get("category", "research")
                        subcategory = metadata.get("subcategory", "general")

                        md_path = await self.markdown_storage.store_knowledge(
                            uri=item.knowledge.uri,
                            title=item.knowledge.title,
                            body=item.knowledge.body,
                            metadata=item.knowledge.metadata,
                            category=category,
                            subcategory=subcategory,
                        )
                        if md_path:
                            _log.info(f"Stored to markdown: {md_path}")
                    except (OSError, ValueError, RuntimeError) as md_err:
                        _log.warning(f"Failed to store markdown from {source_id}: {md_err}")

            # 8. Clear checkpoint on success
            await self.clear_checkpoint(source_id)

            return HarvestResult(
                success=True,
                items_count=stored_count,
            )

        except TemporaryError as e:
            return HarvestResult(success=False, error=str(e), error_type="temporary")

        except PermanentError as e:
            return HarvestResult(success=False, error=str(e), error_type="permanent")

        except _HARVEST_ORCHESTRATOR_OPERATIONAL_ERRORS as e:
            if not _is_supported_harvest_orchestrator_error(e):
                raise
            return HarvestResult(
                success=False, error=f"Unexpected error: {e}", error_type="unknown"
            )

    def _get_checkpoint_path(self, source_id: str) -> Path:
        """Get checkpoint file path for a source"""
        return self.checkpoint_dir / f"{source_id}.checkpoint.json"

    async def save_checkpoint(self, source_id: str, step: str, data: dict) -> bool:
        """
        Save checkpoint with durability verification

        Args:
            source_id: Source identifier
            step: Current step name
            data: Checkpoint data

        Returns:
            True if checkpoint saved and verified, False otherwise
        """
        checkpoint = HarvestCheckpoint(
            step=step, timestamp=datetime.now(UTC).isoformat(), data=data, recoverable=True
        )

        checkpoint_path = self._get_checkpoint_path(source_id)
        temp_path = None  # Initialize to avoid UnboundLocalError

        try:
            # Write to temporary file first (atomic write)
            temp_path = checkpoint_path.with_suffix(".tmp")
            with open(temp_path, "w") as f:
                json.dump(checkpoint.to_dict(), f, indent=2)
                f.flush()
                os.fsync(f.fileno())

            # Verify written data can be read back
            with open(temp_path) as f:
                loaded = json.load(f)
                # Verify structure
                assert loaded["step"] == step
                assert loaded["timestamp"] == checkpoint.timestamp
                assert loaded["data"] == data

            # Atomic rename
            temp_path.replace(checkpoint_path)

            _log.info(f"Checkpoint saved and verified for {source_id} at step {step}")
            return True

        except (OSError, json.JSONDecodeError, AssertionError) as e:
            _log.error(f"Failed to save checkpoint for {source_id}: {e}")
            # Clean up temp file if it exists
            if temp_path and temp_path.exists():
                temp_path.unlink()
            return False

    async def verify_checkpoint(self, source_id: str) -> bool:
        """
        Verify checkpoint integrity and recoverability

        Args:
            source_id: Source identifier

        Returns:
            True if checkpoint exists and is valid, False otherwise
        """
        checkpoint_path = self._get_checkpoint_path(source_id)

        if not checkpoint_path.exists():
            return False

        try:
            with open(checkpoint_path) as f:
                data = json.load(f)

            # Verify required fields
            required_fields = ["step", "timestamp", "data", "recoverable"]
            if not all(field in data for field in required_fields):
                _log.error(f"Checkpoint for {source_id} missing required fields")
                return False

            # Verify recoverable flag
            if not data.get("recoverable", True):
                _log.warning(f"Checkpoint for {source_id} marked as non-recoverable")
                return False

            # Verify timestamp format
            datetime.fromisoformat(data["timestamp"])

            _log.info(f"Checkpoint verified for {source_id} at step {data['step']}")
            return True

        except (OSError, json.JSONDecodeError, ValueError) as e:
            _log.error(f"Checkpoint verification failed for {source_id}: {e}")
            return False

    async def load_checkpoint(self, source_id: str) -> HarvestCheckpoint | None:
        """
        Load checkpoint for recovery

        Args:
            source_id: Source identifier

        Returns:
            HarvestCheckpoint if exists and valid, None otherwise
        """
        if not await self.verify_checkpoint(source_id):
            return None

        checkpoint_path = self._get_checkpoint_path(source_id)

        try:
            with open(checkpoint_path) as f:
                data = json.load(f)

            return HarvestCheckpoint.from_dict(data)

        except (OSError, json.JSONDecodeError) as e:
            _log.error(f"Failed to load checkpoint for {source_id}: {e}")
            return None

    async def clear_checkpoint(self, source_id: str) -> bool:
        """
        Clear checkpoint after successful harvest

        Args:
            source_id: Source identifier

        Returns:
            True if checkpoint cleared, False otherwise
        """
        checkpoint_path = self._get_checkpoint_path(source_id)

        try:
            if checkpoint_path.exists():
                checkpoint_path.unlink()
                _log.info(f"Checkpoint cleared for {source_id}")
            return True

        except OSError as e:
            _log.error(f"Failed to clear checkpoint for {source_id}: {e}")
            return False

    async def harvest_multiple(
        self,
        source_ids: list[str],
        max_concurrent: int = 5,
        per_source_timeout: float | None = None,
        batch_timeout: float | None = None,
        progress_callback: Callable | None = None,
    ) -> dict[str, HarvestResult]:
        """
        并行收割多个数据源

        功能：
        - 同时收割多个数据源
        - 支持并发数限制
        - 每个源独立的错误处理和重试
        - 进度跟踪和报告

        Args:
            source_ids: 数据源标识符列表
            max_concurrent: 最大并发数（默认 5）
            per_source_timeout: 每个源的超时时间（秒）
            batch_timeout: 整体批次超时时间（秒）
            progress_callback: 进度回调函数 (completed, total, source_id, result)

        Returns:
            dict[source_id, HarvestResult] 每个源的收割结果
        """
        from ..utils.concurrent import ConcurrencyManager, ProgressTracker

        if not source_ids:
            return {}

        # 初始化并发管理器和进度跟踪器
        concurrency = ConcurrencyManager(max_concurrent=max_concurrent)
        progress = ProgressTracker(total=len(source_ids))

        _log.info(
            f"Starting parallel harvest for {len(source_ids)} sources "
            f"with max_concurrent={max_concurrent}"
        )

        # 结果存储
        results: dict[str, HarvestResult] = {}

        async def _harvest_with_progress(source_id: str) -> HarvestResult:
            """执行收割并更新进度"""
            result = await self.harvest_cycle(source_id)

            # 更新进度
            if result.success:
                await progress.record_success()
            else:
                await progress.record_failure()

            # 调用进度回调
            if progress_callback:
                try:
                    progress_callback(progress.completed, progress.total, source_id, result)
                except _HARVEST_ORCHESTRATOR_OPERATIONAL_ERRORS as e:
                    if not _is_supported_harvest_orchestrator_error(e):
                        raise
                    _log.warning(f"Progress callback failed for {source_id}: {e}")

            return result

        try:
            # 使用并发管理器批量执行
            batch_result = await concurrency.execute_batch(
                operation=_harvest_with_progress,
                source_ids=source_ids,
                timeout=batch_timeout,
                per_source_timeout=per_source_timeout,
            )

            # 处理批量结果
            for source_id, concurrent_result in batch_result.results.items():
                if concurrent_result.success and concurrent_result.data:
                    results[source_id] = concurrent_result.data
                else:
                    if concurrent_result.error and not _is_supported_harvest_orchestrator_error(
                        concurrent_result.error
                    ):
                        raise concurrent_result.error
                    # 构建错误结果
                    error_msg = (
                        str(concurrent_result.error) if concurrent_result.error else "Unknown error"
                    )
                    results[source_id] = HarvestResult(
                        success=False, error=error_msg, error_type="concurrent_execution_error"
                    )

            # 记录未处理的源（如果有）
            for source_id in source_ids:
                if source_id not in results:
                    results[source_id] = HarvestResult(
                        success=False,
                        error="Source was not processed",
                        error_type="processing_error",
                    )

            _log.info(
                f"Parallel harvest completed: {batch_result.success_count} succeeded, "
                f"{batch_result.failure_count} failed, "
                f"total_time={batch_result.total_time:.2f}s"
            )

            return results

        except TimeoutError as e:
            if not _is_supported_harvest_orchestrator_error(e):
                raise
            _log.error(f"Batch harvest timeout after {batch_timeout}s")
            # 为未完成的源添加超时错误
            for source_id in source_ids:
                if source_id not in results:
                    results[source_id] = HarvestResult(
                        success=False,
                        error=f"Batch timeout after {batch_timeout}s",
                        error_type="timeout",
                    )
            return results

        except _HARVEST_ORCHESTRATOR_OPERATIONAL_ERRORS as e:
            if not _is_supported_harvest_orchestrator_error(e):
                raise
            _log.error(f"Parallel harvest failed: {e}")
            # 为所有源添加错误结果
            for source_id in source_ids:
                if source_id not in results:
                    results[source_id] = HarvestResult(
                        success=False,
                        error=f"Batch execution failed: {str(e)}",
                        error_type="batch_error",
                    )
            return results

    async def harvest_all_enabled(
        self,
        max_concurrent: int = 5,
        per_source_timeout: float | None = None,
        batch_timeout: float | None = None,
        progress_callback: Callable | None = None,
    ) -> dict[str, HarvestResult]:
        """
        并行收割所有启用的数据源

        Args:
            max_concurrent: 最大并发数（默认 5）
            per_source_timeout: 每个源的超时时间（秒）
            batch_timeout: 整体批次超时时间（秒）
            progress_callback: 进度回调函数

        Returns:
            dict[source_id, HarvestResult] 每个源的收割结果
        """
        # 获取所有启用的数据源
        enabled_sources = [
            source_id for source_id, source in self.sources.sources.items() if source.enabled
        ]

        if not enabled_sources:
            _log.warning("No enabled sources found for harvesting")
            return {}

        _log.info(f"Found {len(enabled_sources)} enabled sources")

        return await self.harvest_multiple(
            source_ids=enabled_sources,
            max_concurrent=max_concurrent,
            per_source_timeout=per_source_timeout,
            batch_timeout=batch_timeout,
            progress_callback=progress_callback,
        )

    def get_harvest_statistics(self, results: dict[str, HarvestResult]) -> dict:
        """
        计算收割结果统计信息

        Args:
            results: harvest_multiple 或 harvest_all_enabled 的返回结果

        Returns:
            统计信息字典
        """
        total = len(results)
        succeeded = sum(1 for r in results.values() if r.success)
        failed = total - succeeded

        # 按错误类型分类
        error_types: dict[str, int] = {}
        for result in results.values():
            if not result.success and result.error_type:
                error_types[result.error_type] = error_types.get(result.error_type, 0) + 1

        # 总收割数量
        total_items = sum(r.items_count for r in results.values() if r.success)

        return {
            "total_sources": total,
            "succeeded": succeeded,
            "failed": failed,
            "success_rate": succeeded / total if total > 0 else 0.0,
            "total_items_harvested": total_items,
            "error_breakdown": error_types,
        }
