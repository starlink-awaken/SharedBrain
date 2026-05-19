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
# Integration ≡ Module
# 内涵 ≝ {Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Integration)}
# 功能 ⊢ {Init_Integration, Execute_Integration, Validate_Integration}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
Scheduler integration with deduplication

Integrates with MemoryHarvestScheduler to trigger harvest cycles
while preventing duplicate processing through source-level locking.
"""
import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from ..orchestrator import HarvestOrchestrator, HarvestResult
from ..sources.lock import SourceLock
from ..sources.priority import HarvestPriorityQueue, Priority

_log = logging.getLogger(__name__)


@dataclass
class ScheduledHarvest:
    """Scheduled harvest task"""

    source_id: str
    scheduled_at: str
    priority: Priority = Priority.NORMAL
    metadata: dict[str, Any] = None

    def __post_init__(self) -> None:
        if self.metadata is None:
            self.metadata = {}


class HarvestScheduler:
    """
    Scheduler integration for automated harvests

    Integrates with MemoryHarvestScheduler to trigger harvest cycles
    with deduplication and priority queue support.
    """

    def __init__(
        self,
        orchestrator: HarvestOrchestrator,
        source_lock: SourceLock,
        priority_queue: HarvestPriorityQueue,
        holder_id: str,
    ) -> None:
        """
        Initialize harvest scheduler

        Args:
            orchestrator: HarvestOrchestrator instance
            source_lock: SourceLock instance for deduplication
            priority_queue: PriorityQueue instance
            holder_id: Identifier for this scheduler instance
        """
        self.orchestrator = orchestrator
        self.source_lock = source_lock
        self.priority_queue = priority_queue
        self.holder_id = holder_id
        self._running = False

    async def schedule_harvest(
        self,
        source_id: str,
        priority: Priority = Priority.NORMAL,
        metadata: dict[str, Any] | None = None,
    ) -> bool:
        """
        Schedule a harvest for a source

        Args:
            source_id: Source identifier
            priority: Harvest priority
            metadata: Optional metadata

        Returns:
            True if harvest scheduled successfully
        """
        # Check if already queued
        if await self.priority_queue.is_queued(source_id):
            _log.warning(f"Source {source_id} already queued")
            return False

        # Add to priority queue
        success = await self.priority_queue.enqueue(
            source_id=source_id, priority=priority, data=metadata or {}
        )

        if success:
            _log.info(f"Scheduled harvest for {source_id} with priority {priority.name}")

        return success

    async def process_queue(self) -> list[HarvestResult]:
        """
        Process all queued harvest jobs

        Returns:
            List of harvest results
        """
        results = []

        while True:
            # Get next job from queue
            job = await self.priority_queue.dequeue()
            if not job:
                break

            # Process job
            result = await self._process_job(job)
            results.append(result)

        return results

    async def _process_job(self, job: ScheduledHarvest) -> HarvestResult:
        """
        Process a single harvest job

        Args:
            job: Scheduled harvest job

        Returns:
            HarvestResult
        """
        source_id = job.source_id

        # Try to acquire lock
        lock_result = await self.source_lock.acquire(source_id, self.holder_id)

        if not lock_result.acquired:
            _log.warning(f"Could not acquire lock for {source_id}: {lock_result.error}")
            return HarvestResult(
                success=False, error=f"Source locked: {lock_result.error}", error_type="temporary"
            )

        try:
            # Execute harvest
            _log.info(f"Processing harvest for {source_id}")
            result = await self.orchestrator.harvest_cycle(source_id)

            return result

        finally:
            # Always release lock
            await self.source_lock.release(source_id, self.holder_id)

    async def start(self, interval_seconds: int = 60) -> None:
        """
        Start scheduler loop

        Args:
            interval_seconds: Interval between queue processing runs
        """
        self._running = True
        _log.info(f"Scheduler started, processing every {interval_seconds}s")

        while self._running:
            try:
                # Process queued jobs
                results = await self.process_queue()

                if results:
                    success_count = sum(1 for r in results if r.success)
                    _log.info(f"Processed {len(results)} jobs, {success_count} successful")

            except Exception as e:  # noqa: BLE001
                _log.error(f"Error processing queue: {e}", exc_info=True)

            # Wait before next iteration
            await asyncio.sleep(interval_seconds)

    async def stop(self) -> None:
        """Stop scheduler loop"""
        self._running = False
        _log.info("Scheduler stopped")

    async def trigger_urgent_harvest(self, source_id: str) -> HarvestResult:
        """
        Trigger urgent harvest immediately (bypasses queue)

        Args:
            source_id: Source identifier

        Returns:
            HarvestResult
        """
        _log.info(f"Triggering urgent harvest for {source_id}")

        # Create urgent job
        job = ScheduledHarvest(
            source_id=source_id,
            scheduled_at=datetime.now(UTC).isoformat(),
            priority=Priority.URGENT,
        )

        # Process immediately
        return await self._process_job(job)

    async def get_queue_status(self) -> dict[str, Any]:
        """
        Get current queue status

        Returns:
            Queue status dictionary
        """
        sizes = await self.priority_queue.get_queue_size()

        return {
            "queue_sizes": {
                "urgent": sizes[Priority.URGENT],
                "high": sizes[Priority.HIGH],
                "normal": sizes[Priority.NORMAL],
                "low": sizes[Priority.LOW],
            },
            "total_queued": sum(sizes.values()),
            "is_running": self._running,
        }
