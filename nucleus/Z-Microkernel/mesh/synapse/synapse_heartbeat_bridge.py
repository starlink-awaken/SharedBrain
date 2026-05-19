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
# Synapse Heartbeat Bridge ≡ Module
# 内涵 ≝ {Synapse, Heartbeat, Bridge}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapseHeartbeatBridge)}
# 功能 ⊢ {Synapse_Heartbeat, Heartbeat_Bridge, Bridge_Init}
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
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HeartbeatConfig:
    interval_s: float = 15.0
    degradation_threshold_ms: float = 500.0
    failure_threshold: int = 3
    recovery_threshold: int = 2


class SynapseHeartbeatBridge:
    def __init__(self, config: HeartbeatConfig | None = None) -> None:
        self._config = config or HeartbeatConfig()
        self._synapses: dict[str, dict] = {}
        self._lock = threading.Lock()
        self._running: bool = False
        self._thread: threading.Thread | None = None

    def register_synapse(self, synapse_id: str, check_fn: Callable[[], bool]) -> None:
        with self._lock:
            self._synapses[synapse_id] = {
                "check_fn": check_fn,
                "status": "unknown",
                "consecutive_failures": 0,
                "consecutive_successes": 0,
                "latency_history": [],
                "last_check": None,
            }

    def unregister_synapse(self, synapse_id: str) -> None:
        with self._lock:
            self._synapses.pop(synapse_id, None)

    def probe_one(self, synapse_id: str) -> dict:
        with self._lock:
            if synapse_id not in self._synapses:
                return {
                    "synapse_id": synapse_id,
                    "status": "unknown",
                    "latency_ms": 0.0,
                    "error": "not registered",
                }
            entry = self._synapses[synapse_id]
            check_fn = entry["check_fn"]

        error: str | None = None
        latency_ms: float = 0.0
        success = False
        try:
            start = time.perf_counter()
            result = check_fn()
            elapsed = time.perf_counter() - start
            latency_ms = elapsed * 1000.0
            success = bool(result)
        except Exception as exc:  # noqa: BLE001
            error = str(exc)
            success = False

        with self._lock:
            if synapse_id not in self._synapses:
                return {
                    "synapse_id": synapse_id,
                    "status": "unknown",
                    "latency_ms": latency_ms,
                    "error": "unregistered during probe",
                }
            entry = self._synapses[synapse_id]
            entry["last_check"] = time.time()
            entry["latency_history"].append(latency_ms)
            # Keep history bounded
            if len(entry["latency_history"]) > 100:
                entry["latency_history"] = entry["latency_history"][-100:]

            if success:
                entry["consecutive_failures"] = 0
                entry["consecutive_successes"] += 1
                # Latency-based degradation check
                if latency_ms > self._config.degradation_threshold_ms:
                    entry["status"] = "degraded"
                elif entry["consecutive_successes"] >= self._config.recovery_threshold:
                    entry["status"] = "healthy"
            else:
                entry["consecutive_successes"] = 0
                entry["consecutive_failures"] += 1
                if entry["consecutive_failures"] >= self._config.failure_threshold:
                    entry["status"] = "degraded"

            status = entry["status"]

        return {
            "synapse_id": synapse_id,
            "status": status,
            "latency_ms": latency_ms,
            "error": error,
        }

    def probe_all(self) -> dict[str, dict]:
        with self._lock:
            ids = list(self._synapses.keys())
        results: dict[str, dict] = {}
        for sid in ids:
            results[sid] = self.probe_one(sid)
        return results

    def _heartbeat_worker(self) -> None:
        while self._running:
            self.probe_all()
            # Sleep in small increments for responsive shutdown
            deadline = time.monotonic() + self._config.interval_s
            while self._running and time.monotonic() < deadline:
                time.sleep(min(0.1, deadline - time.monotonic()))

    def start_heartbeat_loop(self) -> None:
        with self._lock:
            if self._running:
                return
            self._running = True
        self._thread = threading.Thread(target=self._heartbeat_worker, daemon=True)
        self._thread.start()

    def stop_heartbeat_loop(self) -> None:
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=5.0)
            self._thread = None

    def get_status(self, synapse_id: str) -> str:
        with self._lock:
            entry = self._synapses.get(synapse_id)
            if entry is None:
                return "unknown"
            return entry["status"]

    def get_all_statuses(self) -> dict[str, str]:
        with self._lock:
            return {sid: entry["status"] for sid, entry in self._synapses.items()}

    def get_degraded(self) -> list[str]:
        with self._lock:
            return [sid for sid, entry in self._synapses.items() if entry["status"] == "degraded"]

    def get_latency_history(self, synapse_id: str, limit: int = 20) -> list[float]:
        with self._lock:
            entry = self._synapses.get(synapse_id)
            if entry is None:
                return []
            return list(entry["latency_history"][-limit:])

    def get_health_summary(self) -> dict:
        with self._lock:
            total = len(self._synapses)
            healthy = sum(1 for e in self._synapses.values() if e["status"] == "healthy")
            degraded = sum(1 for e in self._synapses.values() if e["status"] == "degraded")
            unhealthy = total - healthy - degraded
            all_latencies: list[float] = []
            for e in self._synapses.values():
                all_latencies.extend(e["latency_history"])
            avg_latency = sum(all_latencies) / len(all_latencies) if all_latencies else 0.0
        return {
            "total": total,
            "healthy": healthy,
            "degraded": degraded,
            "unhealthy": unhealthy,
            "avg_latency": avg_latency,
        }
