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
# Test Hatcher Events ≡ Test
# 内涵 ≝ {Test, Hatcher, Events}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestHatcherEvents)}
# 功能 ⊢ {Test_Hatcher, Hatcher_Events, Events_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from unittest.mock import MagicMock

from organs.D_Execution.organs.engine.hatcher_events import (
    emit_worker_hatched,
    emit_worker_terminated,
)


def test_emit_worker_hatched_logs_and_emits_agent_cli_payload() -> None:
    logger = MagicMock()
    emitted: list[tuple[str, dict[str, object]]] = []

    emit_worker_hatched(
        worker_id="worker_agent_1234",
        handler="agent_cli",
        pid=32100,
        eu_budget=42.0,
        context_file="/tmp/.bos_worker_worker_agent_1234.json",
        logger=logger,
        emit_event=lambda event_type, payload: emitted.append((event_type, payload)),
    )

    logger.info.assert_called_once()
    assert "worker_agent_1234" in logger.info.call_args.args[0]
    assert "context_file='/tmp/.bos_worker_worker_agent_1234.json'" in logger.info.call_args.args[0]
    assert emitted == [
        (
            "hatcher.worker.hatched",
            {"worker_id": "worker_agent_1234", "pid": 32100, "handler": "agent_cli"},
        )
    ]


def test_emit_worker_hatched_internal_thread_omits_pid_payload() -> None:
    logger = MagicMock()
    emitted: list[tuple[str, dict[str, object]]] = []

    emit_worker_hatched(
        worker_id="worker_thread_1234",
        handler="internal_thread",
        thread_ident=99001,
        eu_budget=7.5,
        logger=logger,
        emit_event=lambda event_type, payload: emitted.append((event_type, payload)),
    )

    logger.info.assert_called_once()
    assert "thread_ident=99001" in logger.info.call_args.args[0]
    assert emitted == [
        (
            "hatcher.worker.hatched",
            {"worker_id": "worker_thread_1234", "handler": "internal_thread"},
        )
    ]


def test_emit_worker_terminated_logs_and_emits_reason() -> None:
    logger = MagicMock()
    emitted: list[tuple[str, dict[str, object]]] = []

    emit_worker_terminated(
        worker_id="worker_dead_1234",
        reason="cancelled",
        handler="internal_thread",
        logger=logger,
        log_message="[Hatcher] Thread worker 'worker_dead_1234' terminated (reason='cancelled').",
        emit_event=lambda event_type, payload: emitted.append((event_type, payload)),
    )

    logger.info.assert_called_once_with(
        "[Hatcher] Thread worker 'worker_dead_1234' terminated (reason='cancelled')."
    )
    assert emitted == [
        (
            "hatcher.worker.terminated",
            {
                "worker_id": "worker_dead_1234",
                "reason": "cancelled",
                "handler": "internal_thread",
            },
        )
    ]
