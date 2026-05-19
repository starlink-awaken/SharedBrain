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
# 0. 形式化摘要 ≝
# =============================================================================
# Integration Coordinator ≡ Module
# 内涵 ≝ {Integration, Coordinator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IntegrationCoordinator)}
# 功能 ⊢ {Integration_Coordinator, Init_Integration, Validate_Coordinator}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: protocol
# status: active
# ---

import logging
import threading
import time
from collections.abc import Callable

logger = logging.getLogger(__name__)


class IntegrationCoordinator:
    def __init__(self) -> None:
        self._bridges: dict[str, dict] = {}
        self._lock = threading.Lock()

    def register_bridge(
        self, name: str, check_fn: Callable[[], bool], metadata: dict | None = None
    ) -> None:
        with self._lock:
            self._bridges[name] = {
                "status": "unknown",
                "check_fn": check_fn,
                "last_check": None,
                "metadata": metadata or {},
            }

    def unregister_bridge(self, name: str) -> None:
        with self._lock:
            self._bridges.pop(name, None)

    def check_bridge(self, name: str) -> dict:
        with self._lock:
            if name not in self._bridges:
                return {"name": name, "status": "unknown", "latency_ms": 0.0, "last_check": None}
            entry = self._bridges[name]
            check_fn = entry["check_fn"]

        status = "unhealthy"
        latency_ms = 0.0
        try:
            start = time.perf_counter()
            result = check_fn()
            elapsed = time.perf_counter() - start
            latency_ms = elapsed * 1000.0
            if result:
                status = "healthy"
        except Exception:  # noqa: BLE001
            status = "unhealthy"

        now = time.time()
        with self._lock:
            if name in self._bridges:
                self._bridges[name]["status"] = status
                self._bridges[name]["last_check"] = now

        return {"name": name, "status": status, "latency_ms": latency_ms, "last_check": now}

    def check_all(self) -> dict[str, dict]:
        with self._lock:
            names = list(self._bridges.keys())
        results: dict[str, dict] = {}
        for name in names:
            results[name] = self.check_bridge(name)
        return results

    def get_healthy_bridges(self) -> list[str]:
        with self._lock:
            return [name for name, entry in self._bridges.items() if entry["status"] == "healthy"]

    def get_unhealthy_bridges(self) -> list[str]:
        with self._lock:
            return [name for name, entry in self._bridges.items() if entry["status"] == "unhealthy"]

    def get_integration_matrix(self) -> dict:
        with self._lock:
            total = len(self._bridges)
            healthy = sum(1 for e in self._bridges.values() if e["status"] == "healthy")
            unhealthy = total - healthy
            details = {}
            for name, entry in self._bridges.items():
                details[name] = {
                    "status": entry["status"],
                    "last_check": entry["last_check"],
                    "metadata": entry["metadata"],
                }
        return {
            "total": total,
            "healthy": healthy,
            "unhealthy": unhealthy,
            "bridge_details": details,
        }

    def is_fully_integrated(self) -> bool:
        with self._lock:
            if not self._bridges:
                return False
            return all(e["status"] == "healthy" for e in self._bridges.values())
