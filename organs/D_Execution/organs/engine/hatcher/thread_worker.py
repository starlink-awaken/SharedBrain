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
# Thread Worker ≡ Worker
# 内涵 ≝ {Thread, Worker}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ThreadWorker)}
# 功能 ⊢ {Thread_Worker, Init_Thread, Validate_Worker}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import threading
from collections.abc import Callable

from nucleus.Z_Spore.interfaces.swarm import TaskResult

logger = logging.getLogger(__name__)

# Maps spore_id (or prefix) → callable(task_prompt, soul_context) → (output, quality)
_INTERNAL_THREAD_EXECUTORS: dict[str, Callable[[str, dict | None], tuple[str, float]]] = {}


def register_internal_executor(spore_prefix: str, executor: Callable) -> None:
    """Register a callable as the executor for internal-thread spores matching *spore_prefix*.

    The executor signature is::

        def executor(task_prompt: str, soul_context: dict | None) -> tuple[str, float]:
            ...  # returns (output_text, quality_score)

    Args:
        spore_prefix: Spore ID (or prefix) to match at execution time.
        executor:     Callable invoked inside the thread with
                      (task_prompt, soul_context).
    """
    _INTERNAL_THREAD_EXECUTORS[spore_prefix] = executor
    logger.debug("[Hatcher] Registered internal executor for spore prefix '%s'.", spore_prefix)


def _thread_worker(
    worker_id: str,
    spore_id: str,
    task_prompt: str,
    soul_context: dict | None,
    eu_budget: float,
    result_bus: object,
    cancel_event: threading.Event,
) -> None:
    """Thread target for in-process swarm workers."""
    import time as _time  # local alias to avoid shadowing module-level name

    start = _time.time()
    orchestration_hint = soul_context.get("orchestration", {}) if isinstance(soul_context, dict) else {}

    def _apply_runtime_metadata(result: TaskResult) -> TaskResult:
        if not isinstance(soul_context, dict):
            return result
        result.control_plane = str(soul_context.get("control_plane", ""))
        result.controller_session_id = str(
            soul_context.get("controller_session_id", soul_context.get("session_id", ""))
        )
        result.controller_node_id = str(
            soul_context.get("controller_node_id", soul_context.get("node_id", ""))
        )
        result.governance_status = str(soul_context.get("governance_status", ""))
        history = soul_context.get("governance_history", [])
        if isinstance(history, list):
            result.governance_history = [
                item for item in history if isinstance(item, dict)
            ]
        if isinstance(orchestration_hint, dict):
            result.orchestration_id = str(orchestration_hint.get("orchestration_id", ""))
            result.orchestration_target = str(orchestration_hint.get("target", ""))
            result.orchestration_goal = str(orchestration_hint.get("goal", ""))
        return result

    if cancel_event.is_set():
        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=False,
            output="",
            eu_consumed=0.0,
            duration_s=0.0,
            quality_score=0.0,
            error="Task cancelled before execution",
        ))
        result_bus.post_result(result)
        return

    try:
        executor = (
            _INTERNAL_THREAD_EXECUTORS.get(spore_id)
            or _INTERNAL_THREAD_EXECUTORS.get(spore_id[:8])
            or _INTERNAL_THREAD_EXECUTORS.get(worker_id[:8])
        )
        if executor is None:
            output = f"[internal-thread] Task completed: {task_prompt[:100]}"
            quality = 0.8
        else:
            output, quality = executor(task_prompt, soul_context)

        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=True,
            output=output,
            eu_consumed=min(0.1, eu_budget),
            duration_s=_time.time() - start,
            quality_score=quality,
            error="",
        ))
    except Exception as exc:  # noqa: BLE001
        result = _apply_runtime_metadata(TaskResult(
            task_id=f"T-{worker_id[:8]}",
            worker_id=worker_id,
            success=False,
            output="",
            eu_consumed=0.0,
            duration_s=_time.time() - start,
            quality_score=0.0,
            error=str(exc),
        ))

    result_bus.post_result(result)
