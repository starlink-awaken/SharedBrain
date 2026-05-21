from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# Heartbeat pulse — extracted from health_controller.py
# =============================================================================

import asyncio
import logging
import sqlite3
from typing import Any

import psutil


def _api() -> object:
    """Lazy import to avoid circular import with api.py."""
    import importlib
    return importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")

_log = logging.getLogger(__name__)

# Error-tuple constants (used by heartbeat_loop)
_HEARTBEAT_DISCOVERY_ERRORS = (sqlite3.Error, OSError, RuntimeError, ValueError)
_HEARTBEAT_ROUTER_STATUS_ERRORS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)
_HEARTBEAT_PULSE_SCHEDULING_ERRORS = (OSError, RuntimeError, TypeError)


# ---------------------------------------------------------------------------
# Heartbeat (pulse)
# ---------------------------------------------------------------------------


async def heartbeat_loop() -> None:
    """Periodically register this node with the local Discovery DB and trigger system pulses."""
    ego_pulse_counter = 0
    memory_sync_counter = 0
    spore_distill_counter = 0
    is_standalone = False
    while True:
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            load = (cpu + mem) / 200.0

            caps: dict[str, Any] = {"arch": "mac", "llm_capable": True, "standalone": is_standalone}

            discovery = _api()._get_discovery()
            if discovery is not None:
                try:
                    discovery.register(
                        "bos://test/remote",
                        f"http://localhost:{_api().BOS_API_PORT}",
                        caps,
                        load,
                    )
                except _HEARTBEAT_DISCOVERY_ERRORS as exc:
                    _api()._log.warning(
                        "⚠️ [Heartbeat] Discovery registration failed (%s): %s",
                        type(exc).__name__,
                        exc,
                    )

            router_inst = _api()._get_router()
            if router_inst is not None:
                try:
                    p2p_status = await router_inst.call("bos://gateway/p2p/status")
                    is_standalone = p2p_status.get("node_count", 0) == 0
                except _HEARTBEAT_ROUTER_STATUS_ERRORS as exc:
                    is_standalone = True
                    _api()._log.warning(
                        "⚠️ [Heartbeat] Router status probe failed (%s): %s",
                        type(exc).__name__,
                        exc,
                    )

                if is_standalone:
                    _api()._log.debug("📡 [Heartbeat] Running in STANDALONE mode (No peers detected)")

                ego_pulse_counter += 1
                if ego_pulse_counter >= 20:
                    ego_pulse_counter = 0
                    try:
                        asyncio.create_task(
                            router_inst.call("bos://genesis/ego/spark", {"force": False})
                        )
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api()._log.warning(
                            "⚠️ EgoEngine pulse scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

                memory_sync_counter += 1
                if memory_sync_counter >= 40:
                    memory_sync_counter = 0
                    try:
                        _api()._log.info(
                            "📡 [Heartbeat] Triggering background Federated Memory Sync..."
                        )
                        asyncio.create_task(router_inst.call("bos://memory/fact/sync_trigger"))
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api()._log.warning(
                            "⚠️ Memory Sync pulse scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

                spore_distill_counter += 1
                if spore_distill_counter >= 60:
                    spore_distill_counter = 0
                    try:
                        _api()._log.info("🧬 [Heartbeat] Triggering Autonomous Spore Distillation...")
                        asyncio.create_task(
                            router_inst.call(
                                "bos://genesis/spore/distill", {"eu_threshold": 1000.0}
                            )
                        )
                    except _HEARTBEAT_PULSE_SCHEDULING_ERRORS as exc:
                        _api()._log.warning(
                            "⚠️ Spore Distillation scheduling failed (%s): %s",
                            type(exc).__name__,
                            exc,
                        )

        except (OSError, ValueError) as exc:
            _api()._log.warning("⚠️ [Daemon Heartbeat] %s", exc)
        await asyncio.sleep(15)
