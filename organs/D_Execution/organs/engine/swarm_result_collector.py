from __future__ import annotations

import importlib
import json
import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: Any) -> None:
            pass


"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/interfaces/swarm.py
Layer: L3
Summary: 'SwarmResultCollector — Polls message bus for TaskResult messages from workers and feeds them into SwarmLifecycleManager.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm Result Collector ≡ Module
# 内涵 ≝ {Swarm, Result, Collector}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, SwarmResultCollector)}
# 功能 ⊢ {Swarm_Result, Result_Collector, Collector_Init}
# =============================================================================


_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)

_POLL_INTERVAL_S = 2.0  # mirrors message bus polling cadence


class SwarmResultCollector(BaseMembrane):
    """Polls the 'swarm_result_collector' inbox on the message bus and routes
    inbound TaskResult payloads to a registered callback (typically
    ``SwarmLifecycleManager.record_task_result``).

    The collector runs as a lightweight daemon thread so it adds no
    observable latency to the hot path.

    Message contract expected on the bus:
    ``content`` must be a JSON string with at minimum:
    ``{"type": "TASK_RESULT", "task_id": "...", "worker_id": "...",
       "success": true, "output": "...", "eu_consumed": 0.0,
       "duration_s": 0.0, "quality_score": 0.0, "error": ""}``
    """

    INBOX_TARGET = "swarm_result_collector"

    def __init__(self, result_callback: Callable) -> None:
        """
        super().__init__()
        Args:
            result_callback: Invoked with a fully-constructed :class:`TaskResult`
                             each time a worker sends a result.  Expected to be
                             ``SwarmLifecycleManager.record_task_result`` but any
                             callable accepting a single TaskResult works.
        """
        self._callback = result_callback
        self._running = False
        self._thread: threading.Thread | None = None
        # Lazy-loaded bridge tuple (agent_receive, agent_ack)
        self._bridge: tuple | None = None
        self._bridge_unavailable_logged = False

    # ─── Public API ──────────────────────────────────────────────────────────

    def start(self) -> None:
        """Start the background polling thread.  Idempotent — safe to call
        multiple times; subsequent calls are no-ops."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._poll_loop,
            daemon=True,
            name="SwarmResultCollector",
        )
        self._thread.start()
        logger.info("[SwarmResultCollector] Started — polling inbox '%s'.", self.INBOX_TARGET)

    def stop(self) -> None:
        """Signal the polling thread to exit.  Does not block on join."""
        self._running = False
        logger.info("[SwarmResultCollector] Stop requested.")

    # ─── Internal ────────────────────────────────────────────────────────────

    def _get_bridge(self) -> tuple | None:
        """Lazily import the message-bus bridge.  Returns (agent_receive,
        agent_ack) or ``None`` when the bridge is unavailable."""
        if self._bridge is not None:
            return self._bridge
        for import_path in (
            "nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge",
            "nucleus.Z_Microkernel.organs.bos_agent_router_bridge",
            "Z_Microkernel.organs.bos_agent_router_bridge",
            "bos_agent_router_bridge",
        ):
            try:
                mod = importlib.import_module(import_path)
                self._bridge = (mod.agent_receive, mod.agent_ack)
                self._bridge_unavailable_logged = False
                logger.debug("[SwarmResultCollector] Bridge resolved via '%s'.", import_path)
                return self._bridge
            except ImportError:
                continue
        if not self._bridge_unavailable_logged:
            logger.info(
                "[SwarmResultCollector] Message-bus bridge unavailable; collector is idle until bridge recovers."
            )
            self._bridge_unavailable_logged = True
        return None

    def _poll_loop(self) -> None:
        """Main daemon loop: poll → parse → dispatch → ack."""
        while self._running:
            try:
                bridge = self._get_bridge()
                if bridge is not None:
                    agent_receive, agent_ack = bridge
                    messages = agent_receive(target=self.INBOX_TARGET)
                    for msg in messages:
                        try:
                            self._handle_message(msg)
                        except (TypeError, ValueError, AttributeError) as exc:
                            logger.warning(
                                "[SwarmResultCollector] Error handling message %s: %s",
                                msg.get("id", "?"),
                                exc,
                            )
                        finally:
                            # Always ack so stale messages don't clog the inbox
                            try:
                                agent_ack(msg["id"])
                            except (TypeError, ValueError, AttributeError):
                                pass
            except (TypeError, ValueError, AttributeError) as exc:
                logger.debug("[SwarmResultCollector] Poll error: %s", exc)
            time.sleep(_POLL_INTERVAL_S)

    def _handle_message(self, msg: dict) -> None:
        """Parse an inbound bus message and invoke the result callback.

        Accepts both ``str`` (JSON) and pre-parsed ``dict`` in ``msg["content"]``.
        Silently ignores messages that do not carry a ``"TASK_RESULT"`` type
        so unrelated traffic routed to this inbox is benign.
        """
        # Resolve TaskResult – deferred import to avoid circular dependencies
        from nucleus.Z_Spore.interfaces.swarm import TaskResult

        content = msg.get("content", "")
        payload: dict = {}

        if isinstance(content, dict):
            payload = content
        elif isinstance(content, str) and content.strip().startswith("{"):
            try:
                payload = json.loads(content)
            except json.JSONDecodeError as exc:
                logger.debug("[SwarmResultCollector] JSON parse error: %s", exc)
                return

        if payload.get("type") != "TASK_RESULT":
            # Not a TaskResult message — ignore silently
            return

        result = TaskResult(
            task_id=payload.get("task_id") or msg.get("id", "unknown"),
            worker_id=payload.get("worker_id") or msg.get("source", "unknown"),
            success=bool(payload.get("success", False)),
            output=str(payload.get("output", msg.get("summary", ""))),
            eu_consumed=float(payload.get("eu_consumed", 0.0)),
            duration_s=float(payload.get("duration_s", 0.0)),
            quality_score=float(payload.get("quality_score", 0.0)),
            error=str(payload.get("error", "")),
            orchestration_id=str(payload.get("orchestration_id", "")),
            orchestration_target=str(payload.get("orchestration_target", "")),
            orchestration_goal=str(payload.get("orchestration_goal", "")),
            control_plane=str(payload.get("control_plane", "")),
            controller_session_id=str(payload.get("controller_session_id", "")),
            controller_node_id=str(payload.get("controller_node_id", "")),
            governance_status=str(payload.get("governance_status", "")),
            governance_history=(
                [item for item in payload.get("governance_history", []) if isinstance(item, dict)]
                if isinstance(payload.get("governance_history", []), list)
                else []
            ),
        )

        logger.info(
            "[SwarmResultCollector] TaskResult received — worker='%s' success=%s eu=%.2f",
            result.worker_id,
            result.success,
            result.eu_consumed,
        )

        try:
            self._callback(result)
        except (TypeError, ValueError, AttributeError) as exc:
            # Non-fatal: the callback may raise WorkerNotFoundError for CLI
            # workers that were not hatched through SwarmLifecycleManager.
            logger.warning(
                "[SwarmResultCollector] Callback rejected TaskResult for '%s': %s",
                result.worker_id,
                exc,
            )

        # Also post to ResultBus for in-process routing to possessing agent context.
        # Wrapped in a broad try/except so a missing ResultBus never breaks the collector.
        try:
            try:
                from organs.D_Execution.organs.engine.result_bus import ResultBus
            except ImportError:
                from engine.result_bus import ResultBus  # type: ignore[no-redef]
            ResultBus.get_instance().post_result(result)
        except (sqlite3.Error, OSError, ValueError) as _rb_exc:
            logger.debug(
                "[SwarmResultCollector] ResultBus post skipped for '%s': %s",
                result.worker_id,
                _rb_exc,
            )
