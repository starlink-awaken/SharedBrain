"""
知识收割编排器 - 支持故障恢复
"""
import asyncio
import json
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..sources.registry import SourceRegistry
    from ..extractors.base import IContentExtractor, StructuredKnowledge
    from ..quality.gate import QualityGate

utc = datetime.now(timezone.utc)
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
    def from_dict(cls, data: dict) -> 'HarvestCheckpoint':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class HarvestResult:
    """收割结果"""
    success: bool
    items_count: int = 0
    error: Optional[str] = None
    error_type: Optional[str] = None
    checkpoints: List[HarvestCheckpoint] = field(default_factory=list)


class TemporaryError(Exception):
    """临时错误 - 可重试"""
    pass


class PermanentError(Exception):
    """永久错误 - 不可重试"""
    pass


class HarvestOrchestrator:
    """知识收割编排器 - 支持故障恢复"""

    def __init__(self,
                 source_registry: 'SourceRegistry',
                 content_extractor: 'IContentExtractor',
                 quality_gate: 'QualityGate',
                 checkpoint_dir: Optional[Path] = None):
        """
        Initialize orchestrator

        Args:
            source_registry: Source registry instance
            content_extractor: Content extractor instance
            quality_gate: Quality gate instance
            checkpoint_dir: Directory for checkpoint files (default: .omc/checkpoints/)
        """
        self.sources = source_registry
        self.extractor = content_extractor
        self.quality = quality_gate
        self.checkpoint_dir = checkpoint_dir or Path(".omc/checkpoints/harvest")
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

    async def harvest_cycle(self, source_id: str) -> HarvestResult:
        """执行单次收割周期 - 带事务保护"""
        try:
            # 1. 获取数据
            source = self.sources.get_source(source_id)
            if not source:
                return HarvestResult(
                    success=False,
                    error=f"Source not found: {source_id}",
                    error_type="permanent"
                )

            # 2. 提取知识（简化版，实际实现会调用connector）
            # raw_content = await connector.fetch()
            # structured = await self.extractor.extract(raw_content)

            # 3. 质量验证
            # validated = await self.quality.validate(structured)

            # TODO: 实际实现需要集成所有组件
            return HarvestResult(
                success=True,
                items_count=0  # 占位符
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

        except Exception as e:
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
            timestamp=datetime.now(timezone.utc).isoformat(),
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
            with open(temp_path, 'r') as f:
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
            with open(checkpoint_path, 'r') as f:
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

    async def load_checkpoint(self, source_id: str) -> Optional[HarvestCheckpoint]:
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
            with open(checkpoint_path, 'r') as f:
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
