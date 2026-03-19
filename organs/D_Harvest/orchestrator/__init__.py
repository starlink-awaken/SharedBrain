# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
知识收割编排器 - 支持故障恢复与生产级增强
"""
import json
import logging
import os
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..extractors.base import IContentExtractor
    from ..quality.gate import QualityGate
    from ..sources.registry import SourceRegistry
    from ..utils.deduplicator import ContentDeduplicator
    from ..utils.error_classifier import ErrorClassifier
    from ..utils.rate_limiter import RateLimiter
    from ..utils.retry import RetryExecutor
    from ..utils.versioning import ContentVersionTracker

utc = datetime.now(UTC)
_log = logging.getLogger(__name__)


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
            "recoverable": self.recoverable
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

    def __init__(self,
                 source_registry: SourceRegistry,
                 content_extractor: IContentExtractor,
                 quality_gate: QualityGate,
                 knowledge_store: KnowledgeStore | None = None,
                 checkpoint_dir: Path | None = None,
                 retry_executor: RetryExecutor | None = None,
                 rate_limiter: RateLimiter | None = None,
                 deduplicator: ContentDeduplicator | None = None,
                 error_classifier: ErrorClassifier | None = None,
                 version_tracker: ContentVersionTracker | None = None):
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
        """
        self.sources = source_registry
        self.extractor = content_extractor
        self.quality = quality_gate
        self.knowledge_store = knowledge_store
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

    def _get_connector(self, source: DataSource):
        """
        获取数据源的connector实例

        Args:
            source: DataSource配置

        Returns:
            Connector实例
        """
        from ..sources.connectors.api import ApiSourceConnector
        from ..sources.connectors.web import WebSourceConfig, WebSourceConnector

        connector_map = {
            'web': WebSourceConnector,
            'api': ApiSourceConnector
        }

        connector_class = connector_map.get(source.type)
        if not connector_class:
            raise ValueError(f"Unsupported source type: {source.type}")

        # 将字典配置转换为配置对象
        if source.type == 'web' and isinstance(source.config, dict):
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
                    error_type="temporary"
                )

            # 2. 获取数据
            source = self.sources.get_source(source_id)
            if not source:
                return HarvestResult(
                    success=False,
                    error=f"Source not found: {source_id}",
                    error_type="permanent"
                )

            # 3. 提取知识（简化版，实际实现会调用connector）
            # ISC-11: Wrap connector call in retry executor
            async def _fetch_with_retry(sid: str):
                # raw_content = await connector.fetch()
                # structured = await self.extractor.extract(raw_content)
                return {"content": "placeholder", "source": sid}  # 占位符

            try:
                harvested = await self.retry_executor.execute_with_retry(
                    _fetch_with_retry,
                    source_id
                )
            except Exception as retry_error:  # noqa: BLE001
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
                    error_type="temporary" if should_retry else "permanent"
                )

            # 4. Content deduplication check (ISC-13)
            content_str = str(harvested.get("content", ""))
            if await self.deduplicator.is_duplicate(content_str, source_id):
                _log.info(f"Duplicate content skipped for {source_id}")
                return HarvestResult(
                    success=True,
                    items_count=0  # No new items harvested
                )

            # 5. Record version for audit trail (ISC-14)
            await self.version_tracker.record_version(
                source_id=source_id,
                content=content_str,
                metadata={"harvested_at": datetime.now(UTC).isoformat()}
            )

            # 6. 质量验证
            # validated = await self.quality.validate(structured)

            # TODO: 实际实现需要集成所有组件
            return HarvestResult(
                success=True,
                items_count=1  # 占位符
            )

        except TemporaryError as e:
            return HarvestResult(
                success=False,
                error=str(e),
                error_type="temporary"
            )

        except PermanentError as e:
            return HarvestResult(
                success=False,
                error=str(e),
                error_type="permanent"
            )

        except Exception as e:  # noqa: BLE001
            return HarvestResult(
                success=False,
                error=f"Unexpected error: {e}",
                error_type="unknown"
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
            step=step,
            timestamp=datetime.now(UTC).isoformat(),
            data=data,
            recoverable=True
        )

        checkpoint_path = self._get_checkpoint_path(source_id)
        temp_path = None  # Initialize to avoid UnboundLocalError

        try:
            # Write to temporary file first (atomic write)
            temp_path = checkpoint_path.with_suffix('.tmp')
            with open(temp_path, 'w') as f:
                json.dump(checkpoint.to_dict(), f, indent=2)
                f.flush()
                os.fsync(f.fileno())

            # Verify written data can be read back
            with open(temp_path) as f:
                loaded = json.load(f)
                # Verify structure
                assert loaded['step'] == step
                assert loaded['timestamp'] == checkpoint.timestamp
                assert loaded['data'] == data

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
            required_fields = ['step', 'timestamp', 'data', 'recoverable']
            if not all(field in data for field in required_fields):
                _log.error(f"Checkpoint for {source_id} missing required fields")
                return False

            # Verify recoverable flag
            if not data.get('recoverable', True):
                _log.warning(f"Checkpoint for {source_id} marked as non-recoverable")
                return False

            # Verify timestamp format
            datetime.fromisoformat(data['timestamp'])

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
