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
# Hatcher Events ≡ Module
# 内涵 ≝ {Hatcher, Events}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HatcherEvents)}
# 功能 ⊢ {Hatcher_Events, Init_Hatcher, Validate_Events}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
from collections.abc import Callable
from typing import Any

EventEmitter = Callable[[str, dict[str, Any]], None]


def emit_worker_hatched(
    *,
    worker_id: str,
    handler: str,
    logger: logging.Logger,
    emit_event: EventEmitter,
    pid: int | None = None,
    eu_budget: float | None = None,
    context_file: str = "",
    thread_ident: int | None = None,
) -> None:
    """Emit the standard hatched success log + event for a worker."""
    payload: dict[str, Any] = {"worker_id": worker_id, "handler": handler}
    if pid is not None and handler != "internal_thread":
        payload["pid"] = pid

    if handler == "agent_cli":
        logger.info(
            f"[Hatcher] ✅ agent_cli worker '{worker_id}' hatched "
            f"(pid={pid}, eu_budget={eu_budget}, context_file='{context_file}')"
        )
    elif handler == "internal_thread":
        logger.info(
            f"[Hatcher] ✅ Internal thread worker '{worker_id}' hatched "
            f"(thread_ident={thread_ident}, eu_budget={eu_budget})"
        )
    else:
        logger.info(
            f"[Hatcher] ✅ Worker '{worker_id}' hatched successfully "
            f"(pid={pid}, eu_budget={eu_budget})"
        )

    emit_event("hatcher.worker.hatched", payload)


def emit_worker_terminated(
    *,
    worker_id: str,
    reason: str,
    handler: str,
    emit_event: EventEmitter,
    logger: logging.Logger | None = None,
    log_message: str | None = None,
) -> None:
    """Emit the standard terminated event and optional log message."""
    if logger is not None and log_message is not None:
        logger.info(log_message)
    emit_event(
        "hatcher.worker.terminated",
        {"worker_id": worker_id, "reason": reason, "handler": handler},
    )
