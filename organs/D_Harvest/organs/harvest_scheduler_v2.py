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
# Harvest Scheduler V2 ≡ Module
# 内涵 ≝ {Harvest, Scheduler, V2}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HarvestSchedulerV2)}
# 功能 ⊢ {Harvest_Scheduler, Scheduler_V2, V2_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# version: 2.0.0
# ---
"""Enhanced HarvestScheduler v2 — Parallel knowledge harvesting with asyncio."""


import asyncio
import hashlib
import logging
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class HarvestJob:
    """A scheduled knowledge harvesting job."""
    job_id: str
    source_type: str
    source_path: str
    schedule: str
    interval_seconds: float | None = None
    event_trigger: str | None = None
    priority: int = 5
    last_run: float | None = None
    next_run: float | None = None
    run_count: int = 0
    status: str = "scheduled"
    quality_score: float | None = None
    retry_count: int = 0
    max_retries: int = 3
    created_at: float = field(default_factory=time.time)


@dataclass
class HarvestResult:
    """Result of a single harvest execution."""
    job_id: str
    facts_extracted: int
    duplicates_skipped: int
    errors: list[str]
    quality_score: float
    duration: float
    timestamp: float = field(default_factory=time.time)
    retry_attempt: int = 0


class ParallelHarvestScheduler:
    """Parallel knowledge harvest scheduler — v2.0.

    Improvements over v1:
    1. Async/await based parallelism (not threaded)
    2. Configurable max concurrent jobs
    3. Automatic retry with exponential backoff
    4. Priority-based job queue
    5. Real-time metrics and monitoring
    6. Source adapter registry
    """

    MAX_CONCURRENT = 8  # Increased from 3
    DEFAULT_INTERVAL = 3600.0
    RETRY_DELAYS = [1, 5, 15]  # Exponential backoff

    def __init__(self, config: dict | None = None) -> None:
        self._config = config or {}
        self._jobs: dict[str, HarvestJob] = {}
        self._results: list[HarvestResult] = []
        self._known_facts: set[str] = set()
        self._semaphore = asyncio.Semaphore(self.MAX_CONCURRENT)
        self._executor = ThreadPoolExecutor(max_workers=self.MAX_CONCURRENT)
        self._adapter_registry: dict[str, Callable] = {}
        self._metrics = {
            "total_jobs": 0,
            "completed_jobs": 0,
            "failed_jobs": 0,
            "total_facts": 0,
        }
        logger.info("ParallelHarvestScheduler v2.0 initialized (max_concurrent=%d)",
                   self.MAX_CONCURRENT)

    def register_adapter(self, source_type: str, adapter: Callable) -> None:
        """Register a source adapter for parallel execution."""
        self._adapter_registry[source_type] = adapter
        logger.info("Registered adapter for source_type: %s", source_type)

    async def execute_job_async(self, job: HarvestJob) -> HarvestResult:
        """Execute a harvest job asynchronously with retry logic."""
        async with self._semaphore:
            start_time = time.time()

            for attempt in range(job.max_retries + 1):
                try:
                    job.status = "running"
                    job.last_run = time.time()

                    # Get adapter for source type
                    adapter = self._adapter_registry.get(job.source_type)
                    if adapter is None:
                        raise ValueError(f"No adapter registered for {job.source_type}")

                    # Execute harvest in thread pool (for blocking I/O)
                    loop = asyncio.get_event_loop()
                    facts = await loop.run_in_executor(
                        self._executor,
                        adapter,
                        job.source_path
                    )

                    # Deduplication
                    new_facts = [f for f in facts if self._dedup_key(f) not in self._known_facts]
                    duplicates = len(facts) - len(new_facts)

                    # Update known facts
                    for fact in new_facts:
                        self._known_facts.add(self._dedup_key(fact))

                    duration = time.time() - start_time
                    quality = self._calculate_quality(new_facts)

                    job.status = "completed"
                    job.quality_score = quality
                    job.run_count += 1
                    job.retry_count = 0

                    self._metrics["completed_jobs"] += 1
                    self._metrics["total_facts"] += len(new_facts)

                    return HarvestResult(
                        job_id=job.job_id,
                        facts_extracted=len(new_facts),
                        duplicates_skipped=duplicates,
                        errors=[],
                        quality_score=quality,
                        duration=duration,
                        retry_attempt=attempt
                    )

                except (ValueError, KeyError, TypeError) as e:
                    job.retry_count = attempt + 1
                    logger.warning("Job %s failed (attempt %d): %s",
                                 job.job_id, attempt + 1, str(e))

                    if attempt < job.max_retries:
                        delay = self.RETRY_DELAYS[min(attempt, len(self.RETRY_DELAYS) - 1)]
                        await asyncio.sleep(delay)
                    else:
                        job.status = "failed"
                        self._metrics["failed_jobs"] += 1
                        return HarvestResult(
                            job_id=job.job_id,
                            facts_extracted=0,
                            duplicates_skipped=0,
                            errors=[str(e)],
                            quality_score=0.0,
                            duration=time.time() - start_time,
                            retry_attempt=attempt
                        )

    async def tick_parallel(self) -> list[HarvestResult]:
        """Execute all due jobs in parallel."""
        due_jobs = self.get_due_jobs()

        if not due_jobs:
            return []

        # Sort by priority (lower number = higher priority)
        due_jobs.sort(key=lambda j: j.priority)

        logger.info("Executing %d jobs in parallel", len(due_jobs))

        # Create tasks for all due jobs
        tasks = [self.execute_job_async(job) for job in due_jobs]

        # Execute all in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter out exceptions and valid results
        valid_results = []
        for result in results:
            if isinstance(result, HarvestResult):
                valid_results.append(result)
            else:
                logger.error("Job execution failed with exception: %s", result)

        self._results.extend(valid_results)
        return valid_results

    def get_due_jobs(self) -> list[HarvestJob]:
        """Get jobs that are due for execution."""
        now = time.time()
        due = []
        for job in self._jobs.values():
            if job.status == "scheduled" and job.next_run and job.next_run <= now:
                due.append(job)
        return due

    def _dedup_key(self, fact: dict) -> str:
        """Generate deduplication key for a fact."""
        content = str(fact.get("content", ""))
        return hashlib.md5(content.encode()).hexdigest()[:16]

    def _calculate_quality(self, facts: list[dict]) -> float:
        """Calculate quality score for extracted facts."""
        if not facts:
            return 0.0
        # Simple scoring: presence of key fields
        scores = []
        for fact in facts:
            score = 0.0
            if fact.get("content"):
                score += 0.4
            if fact.get("source"):
                score += 0.3
            if fact.get("timestamp"):
                score += 0.3
            scores.append(score)
        return sum(scores) / len(scores)

    def get_metrics(self) -> dict:
        """Get scheduler performance metrics."""
        return {
            **self._metrics,
            "active_jobs": len([j for j in self._jobs.values() if j.status == "running"]),
            "pending_jobs": len([j for j in self._jobs.values() if j.status == "scheduled"]),
            "known_facts": len(self._known_facts),
        }
