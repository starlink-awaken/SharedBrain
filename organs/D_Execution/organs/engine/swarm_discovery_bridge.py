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
# Swarm Discovery Bridge ≡ Module
# 内涵 ≝ {Swarm, Discovery, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SwarmDiscoveryBridge)}
# 功能 ⊢ {Swarm_Discovery, Discovery_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import threading
import time


class SwarmDiscoveryBridge:
    """Bridge connecting SwarmLifecycleManager to DHT peer discovery and CRDT state sync."""

    STALE_THRESHOLD_S = 120.0

    def __init__(self, node_id: str) -> None:
        self._node_id = node_id
        self._dht: dict[str, dict] = {}
        self._crdt_lww: dict[str, tuple[float, str]] = {}  # key -> (timestamp, value)
        self._crdt_gcounter: dict[str, dict[str, int]] = {}  # key -> {node_id: count}
        self._lock = threading.Lock()

    # ── DHT operations ──────────────────────────────────────────────

    def register_worker(
        self, worker_id: str, host: str, port: int, capabilities: list[str]
    ) -> None:
        with self._lock:
            self._dht[worker_id] = {
                "worker_id": worker_id,
                "host": host,
                "port": port,
                "capabilities": list(capabilities),
                "last_seen": time.time(),
            }

    def discover_workers(self, capability: str | None = None) -> list[dict]:
        with self._lock:
            workers = list(self._dht.values())
        if capability is not None:
            workers = [w for w in workers if capability in w["capabilities"]]
        return workers

    def remove_worker(self, worker_id: str) -> bool:
        with self._lock:
            return self._dht.pop(worker_id, None) is not None

    def get_worker_count(self) -> int:
        with self._lock:
            return len(self._dht)

    def health_check(self) -> dict[str, str]:
        now = time.time()
        with self._lock:
            return {
                wid: ("alive" if now - w["last_seen"] < self.STALE_THRESHOLD_S else "stale")
                for wid, w in self._dht.items()
            }

    # ── CRDT operations ─────────────────────────────────────────────

    def update_config(self, key: str, value: str) -> None:
        with self._lock:
            self._crdt_lww[key] = (time.time(), value)

    def increment_counter(self, key: str, amount: int = 1) -> None:
        with self._lock:
            if key not in self._crdt_gcounter:
                self._crdt_gcounter[key] = {}
            node_counts = self._crdt_gcounter[key]
            node_counts[self._node_id] = node_counts.get(self._node_id, 0) + amount

    def get_state(self) -> dict:
        with self._lock:
            return {
                "lww": {k: {"ts": ts, "value": v} for k, (ts, v) in self._crdt_lww.items()},
                "gcounter": {k: dict(nodes) for k, nodes in self._crdt_gcounter.items()},
            }

    def sync_state(self, remote_state: dict) -> dict:
        with self._lock:
            # LWW-Register merge: keep newer timestamp
            for key, entry in remote_state.get("lww", {}).items():
                remote_ts = entry["ts"]
                remote_val = entry["value"]
                if key not in self._crdt_lww or remote_ts > self._crdt_lww[key][0]:
                    self._crdt_lww[key] = (remote_ts, remote_val)

            # G-Counter merge: take max per node
            for key, remote_nodes in remote_state.get("gcounter", {}).items():
                if key not in self._crdt_gcounter:
                    self._crdt_gcounter[key] = {}
                local_nodes = self._crdt_gcounter[key]
                for node_id, count in remote_nodes.items():
                    local_nodes[node_id] = max(local_nodes.get(node_id, 0), count)

            return {
                "lww": {k: {"ts": ts, "value": v} for k, (ts, v) in self._crdt_lww.items()},
                "gcounter": {k: dict(nodes) for k, nodes in self._crdt_gcounter.items()},
            }
