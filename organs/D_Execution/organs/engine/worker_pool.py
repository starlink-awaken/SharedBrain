"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Constraint: "[!!] MUST RESIDE IN D-Execution/organs/engine/. asyncio-only, no subprocesses."
Summary: 'WorkerPool — asyncio-based, queue-depth-driven auto-scaling worker pool.
  Replaces per-task subprocess spawning with reusable coroutine slots.'
Tags:
- worker-pool
- autoscaling
- asyncio
- execution
- AGENT-02
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Engine_Component ≡ WorkerPool
# 内涵 ≝ {Scale, Queue, Execute, Shrink}
# 外延 ≝ {p | p ∈ D-Execution ∧ manages(p, WorkerSlots)}
# 功能 ⊢ {SubmitTask, GetResult, GetMetrics, AutoScale}
# =============================================================================
from __future__ import annotations

import asyncio
import importlib
import logging
import time
import uuid
from dataclasses import dataclass
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: Any) -> None:
            pass


logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------


@dataclass
class WorkerPoolConfig:
    """Immutable configuration for :class:`WorkerPool`."""

    min_size: int = 2
    max_size: int = 10
    scale_up_threshold: int = 3  # queue depth that triggers scale-up
    scale_up_cooldown: float = 30.0  # seconds between scale-up actions (damping)
    scale_down_delay: float = 30.0  # seconds idle before a slot is reaped
    worker_timeout: float = 120.0  # max seconds allowed per task


# ---------------------------------------------------------------------------
# WorkerPool
# ---------------------------------------------------------------------------


class WorkerPool(BaseMembrane):
    """可伸缩的 Worker 池，根据队列深度自动调整。

    Architecture
    ~~~~~~~~~~~~
    Each "worker slot" is an :func:`asyncio.Task` running
    :meth:`_worker_slot`.  The scaler loop :meth:`_scaler_loop` runs
    concurrently and adds / removes slots based on queue depth and idle time.
    """

    def __init__(self, config: WorkerPoolConfig | None = None) -> None:
        super().__init__()
        self._cfg = config or WorkerPoolConfig()
        self._queue: asyncio.Queue[tuple[str, dict]] = asyncio.Queue()
        self._results: dict[str, dict] = {}
        self._result_events: dict[str, asyncio.Event] = {}

        # slot_id → asyncio.Task
        self._slots: dict[int, asyncio.Task] = {}
        # slot_id → consecutive idle-tick counter (each tick ≈ 5 s)
        self._idle_ticks: dict[int, int] = {}
        self._next_slot_id: int = 0

        self._running: bool = False
        self._processed_total: int = 0
        self._scaler_task: asyncio.Task | None = None
        self._semaphore: asyncio.Semaphore | None = None
        self._last_scale_up_time: float = 0.0  # damping: timestamp of last scale-up

        # Slots that have been asked to stop (set contains slot_id)
        self._stopping_slots: set[int] = set()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self) -> None:
        """Spin up min_size slots and the scaler loop."""
        if self._running:
            return
        self._running = True
        # Semaphore caps concurrent in-flight submissions to 2× max workers
        self._semaphore = asyncio.Semaphore(self._cfg.max_size * 2)
        for _ in range(self._cfg.min_size):
            self._spawn_slot()
        self._scaler_task = asyncio.create_task(self._scaler_loop(), name="worker-pool-scaler")
        logger.info(
            "WorkerPool started: min=%d max=%d",
            self._cfg.min_size,
            self._cfg.max_size,
        )

    async def shutdown(self, timeout: float = 30.0) -> None:
        """Gracefully drain the queue and cancel all slots."""
        self._running = False

        if self._scaler_task and not self._scaler_task.done():
            self._scaler_task.cancel()
            try:
                await asyncio.wait_for(asyncio.shield(self._scaler_task), timeout=2.0)
            except (TimeoutError, asyncio.CancelledError):
                pass

        # Wait for queue to drain (up to timeout)
        deadline = time.monotonic() + timeout
        while not self._queue.empty() and time.monotonic() < deadline:
            await asyncio.sleep(0.1)

        # Cancel all slots
        tasks = list(self._slots.values())
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._slots.clear()
        logger.info("WorkerPool shut down. processed_total=%d", self._processed_total)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def is_running(self) -> bool:
        """True while the pool has been started and not yet shut down."""
        return self._running

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def submit(self, task: dict) -> str:
        """Enqueue *task* and return a unique task_id.

        When the pool is running a :class:`asyncio.Semaphore` caps concurrent
        in-flight submissions to ``max_size * 2``, providing back-pressure.
        """
        if self._semaphore is not None:
            async with self._semaphore:
                return await self._enqueue(task)
        return await self._enqueue(task)

    async def _enqueue(self, task: dict) -> str:
        """Internal: put task onto the queue and register its result event."""
        task_id = str(uuid.uuid4())
        event = asyncio.Event()
        self._result_events[task_id] = event
        await self._queue.put((task_id, task))
        logger.debug("Task %s submitted (queue_depth=%d)", task_id, self._queue.qsize())
        return task_id

    async def get_result(self, task_id: str, timeout: float = 60.0) -> dict:
        """Block until *task_id* completes or *timeout* elapses."""
        event = self._result_events.get(task_id)
        if event is None:
            return {"status": "error", "error": f"Unknown task_id: {task_id}"}
        try:
            await asyncio.wait_for(event.wait(), timeout=timeout)
        except TimeoutError:
            return {"status": "timeout", "error": "Task did not complete in time"}
        result = self._results.get(task_id, {"status": "error", "error": "No result recorded"})
        # Clean up
        self._result_events.pop(task_id, None)
        self._results.pop(task_id, None)
        return result

    def get_metrics(self) -> dict:
        """Return a snapshot of pool health metrics."""
        return {
            "active_workers": len(self._slots),
            "queue_depth": self._queue.qsize(),
            "processed_total": self._processed_total,
            "min_size": self._cfg.min_size,
            "max_size": self._cfg.max_size,
        }

    # ------------------------------------------------------------------
    # Scaling predicates
    # ------------------------------------------------------------------

    def _should_scale_up(self) -> bool:
        """Return True when queue depth exceeds threshold AND we are below max AND cooldown elapsed."""
        if len(self._slots) >= self._cfg.max_size:
            return False
        # Check scale-up cooldown (damping)
        elapsed = time.monotonic() - self._last_scale_up_time
        if elapsed < self._cfg.scale_up_cooldown:
            return False
        return self._queue.qsize() >= self._cfg.scale_up_threshold

    def _should_scale_down(self) -> bool:
        """Return True when a slot has been idle long enough AND we are above min."""
        if len(self._slots) <= self._cfg.min_size:
            return False
        ticks_threshold = int(self._cfg.scale_down_delay / 5.0)  # 5 s per tick
        return any(
            ticks >= ticks_threshold
            for slot_id, ticks in self._idle_ticks.items()
            if slot_id not in self._stopping_slots
        )

    # ------------------------------------------------------------------
    # Scaling actions
    # ------------------------------------------------------------------

    async def _scale_up(self) -> None:
        """Add one worker slot."""
        if len(self._slots) >= self._cfg.max_size:
            return
        self._spawn_slot()
        self._last_scale_up_time = time.monotonic()  # record for damping
        logger.info("Scaled UP → active_workers=%d", len(self._slots))

    async def _scale_down(self) -> None:
        """Remove the most-idle worker slot (above min_size)."""
        if len(self._slots) <= self._cfg.min_size:
            return
        ticks_threshold = int(self._cfg.scale_down_delay / 5.0)
        # Pick the idlest slot not already being stopped
        candidate = max(
            (
                (slot_id, ticks)
                for slot_id, ticks in self._idle_ticks.items()
                if slot_id not in self._stopping_slots and ticks >= ticks_threshold
            ),
            key=lambda x: x[1],
            default=None,
        )
        if candidate is None:
            return
        slot_id, _ = candidate
        self._stopping_slots.add(slot_id)
        task = self._slots.get(slot_id)
        if task and not task.done():
            task.cancel()
        logger.info(
            "Scaled DOWN → slot %d removed, active_workers=%d", slot_id, len(self._slots) - 1
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _spawn_slot(self) -> int:
        slot_id = self._next_slot_id
        self._next_slot_id += 1
        self._idle_ticks[slot_id] = 0
        task = asyncio.create_task(self._worker_slot(slot_id), name=f"worker-slot-{slot_id}")
        task.add_done_callback(lambda _: self._on_slot_done(slot_id))
        self._slots[slot_id] = task
        logger.debug("Spawned slot %d", slot_id)
        return slot_id

    def _on_slot_done(self, slot_id: int) -> None:
        self._slots.pop(slot_id, None)
        self._idle_ticks.pop(slot_id, None)
        self._stopping_slots.discard(slot_id)

    async def _worker_slot(self, slot_id: int) -> None:
        """Worker slot: pull tasks from the shared queue and execute them."""
        logger.debug("Slot %d running", slot_id)
        while self._running:
            if slot_id in self._stopping_slots:
                break
            try:
                task_id, task = await asyncio.wait_for(self._queue.get(), timeout=5.0)
                # Reset idle counter on receiving work
                self._idle_ticks[slot_id] = 0
                try:
                    result = await asyncio.wait_for(
                        self._execute_task(task),
                        timeout=self._cfg.worker_timeout,
                    )
                    self._results[task_id] = {"status": "done", "result": result}
                except TimeoutError:
                    self._results[task_id] = {
                        "status": "error",
                        "error": "Task exceeded worker_timeout",
                    }
                except Exception as exc:  # noqa: BLE001
                    # [REQ-L2] Autonomous Self-Healing Attempt
                    logger.warning("Task %s failed: %s — initiating self-healing...", task_id, exc)
                    try:
                        Healer = importlib.import_module("organs.D_Immunity.organs.healer").Healer
                        healing_result = Healer.heal_task(task_id, task.get("intent", ""), str(exc))

                        if healing_result.get("can_heal"):
                            logger.info("🩹 Task %s healed! Retrying with new intent...", task_id)
                            # Update task intent and retry once
                            task["intent"] = healing_result["new_intent"]
                            result = await self._execute_task(task)
                            self._results[task_id] = {
                                "status": "done",
                                "result": result,
                                "healed": True,
                            }
                        else:
                            self._results[task_id] = {
                                "status": "error",
                                "error": f"Failed and unhealable: {exc} (Reason: {healing_result.get('reason')})",
                            }
                    except (
                        ImportError,
                        AttributeError,
                        OSError,
                        TypeError,
                        ValueError,
                        RuntimeError,
                    ) as healer_exc:
                        logger.error("Self-healing failed for task %s: %s", task_id, healer_exc)
                        self._results[task_id] = {"status": "error", "error": str(exc)}
                finally:
                    self._processed_total += 1
                    self._queue.task_done()
                    event = self._result_events.get(task_id)
                    if event:
                        event.set()
            except TimeoutError:
                # No task arrived within 5 s → increment idle counter
                self._idle_ticks[slot_id] = self._idle_ticks.get(slot_id, 0) + 1
            except asyncio.CancelledError:
                logger.debug("Slot %d cancelled", slot_id)
                break
            except Exception as exc:  # noqa: BLE001
                logger.error("Slot %d unexpected error: %s", slot_id, exc)

    async def _execute_task(self, task: dict) -> dict:
        """执行一个任务 dict，返回原始结果 dict（_worker_loop 负责包装 status）。

        task 格式:
          {"type": "llm_generate", "request": {...}}
          {"type": "tool_call", "tool": "...", "args": {...}}
          {"type": "passthrough", "payload": {...}}  # 直接返回 payload
          {<any>}  # 无 type 键 → 整体作为 payload 返回（向后兼容）

        Subclasses may override for domain-specific dispatch.
        """
        await asyncio.sleep(0)  # yield to event loop
        task_type = task.get("type", "passthrough")

        if task_type == "passthrough":
            # If task carries a "payload" key, return that; otherwise return the whole task dict
            if "payload" in task:
                return task["payload"]
            return task  # backward compat: task IS the payload

        if task_type == "llm_generate":
            # 尝试使用 LLMProviderFactory（如果可用）
            try:
                from organs.D_Execution.organs.llm.provider import LLMRequest  # noqa: PLC0415
                from organs.D_Execution.organs.llm.provider_factory import (
                    LLMProviderFactory,  # noqa: PLC0415
                )

                factory = LLMProviderFactory()
                provider = factory.get_best_available()
                if provider:
                    req_data = task.get("request", {})
                    request = LLMRequest(prompt=req_data.get("prompt", ""))
                    response = provider.generate(request)
                    return {"content": response.content, "model": response.model}
            except (ImportError, OSError, ValueError) as e:
                logger.warning("LLM generate via factory failed: %s", e)
            raise RuntimeError("No LLM provider available")

        if task_type == "async_llm_generate":
            # 真实异步 LLM 调用 — 无需 run_in_executor
            try:
                from organs.D_Execution.organs.llm.provider import LLMRequest  # noqa: PLC0415
                from organs.D_Execution.organs.llm.provider_factory import (
                    LLMProviderFactory,  # noqa: PLC0415
                )

                factory = LLMProviderFactory()
                provider = factory.get_best_available()
                if provider:
                    req_data = task.get("request", {})
                    request = LLMRequest(
                        **{
                            k: v
                            for k, v in req_data.items()
                            if k in LLMRequest.__dataclass_fields__
                        }
                    )
                    response = await provider.async_generate(request)
                    return {
                        "content": response.content,
                        "model": response.model,
                        "provider": response.provider,
                    }
            except (ImportError, OSError, ValueError) as e:
                logger.warning("Async LLM generate via factory failed: %s", e)
            raise RuntimeError("No LLM provider available for async_llm_generate")

        logger.debug("Unknown task type %s, returning task as-is", task_type)
        return task

    # ------------------------------------------------------------------
    # Background scaler
    # ------------------------------------------------------------------

    async def _scaler_loop(self) -> None:
        """Periodically evaluate scale-up / scale-down conditions."""
        while self._running:
            try:
                await asyncio.sleep(5.0)
                if self._should_scale_up():
                    await self._scale_up()
                elif self._should_scale_down():
                    await self._scale_down()
            except asyncio.CancelledError:
                break
            except Exception as exc:  # noqa: BLE001
                logger.warning("Scaler loop error: %s", exc)
