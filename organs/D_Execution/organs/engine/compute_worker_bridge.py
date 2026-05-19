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
# Compute Worker Bridge ≡ Worker
# 内涵 ≝ {Compute, Worker, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ComputeWorkerBridge)}
# 功能 ⊢ {Compute_Worker, Worker_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import threading
import time
from dataclasses import dataclass


@dataclass
class WorkerRecord:
    """Live worker registration record."""

    worker_id: str
    shard_id: str | None
    host: str
    port: int
    capacity: int
    current_load: int
    status: str  # active | idle | draining
    registered_at: float
    last_heartbeat: float


class ComputeWorkerBridge:
    """Bridge connecting ComputePoolSharding to a real worker registry."""

    def __init__(self) -> None:
        self._workers: dict[str, WorkerRecord] = {}
        self._lock = threading.Lock()

    # ── registration ─────────────────────────────────────────────────

    def register_worker(self, worker_id: str, host: str, port: int, capacity: int) -> WorkerRecord:
        now = time.time()
        rec = WorkerRecord(
            worker_id=worker_id,
            shard_id=None,
            host=host,
            port=port,
            capacity=capacity,
            current_load=0,
            status="idle",
            registered_at=now,
            last_heartbeat=now,
        )
        with self._lock:
            self._workers[worker_id] = rec
        return rec

    def unregister_worker(self, worker_id: str) -> bool:
        with self._lock:
            return self._workers.pop(worker_id, None) is not None

    def heartbeat(self, worker_id: str) -> bool:
        with self._lock:
            rec = self._workers.get(worker_id)
            if rec is None:
                return False
            rec.last_heartbeat = time.time()
            return True

    # ── shard assignment ─────────────────────────────────────────────

    def assign_to_shard(self, worker_id: str, shard_id: str) -> bool:
        with self._lock:
            rec = self._workers.get(worker_id)
            if rec is None:
                return False
            rec.shard_id = shard_id
            rec.status = "active"
            return True

    def get_shard_workers(self, shard_id: str) -> list[WorkerRecord]:
        with self._lock:
            return [w for w in self._workers.values() if w.shard_id == shard_id]

    def get_unassigned_workers(self) -> list[WorkerRecord]:
        with self._lock:
            return [w for w in self._workers.values() if w.shard_id is None]

    def auto_assign(self, shard_capacities: dict[str, int]) -> dict[str, list[str]]:
        """Distribute unassigned workers to shards based on capacity needs."""
        with self._lock:
            unassigned = sorted(
                (w for w in self._workers.values() if w.shard_id is None),
                key=lambda w: w.capacity,
                reverse=True,
            )
            result: dict[str, list[str]] = {sid: [] for sid in shard_capacities}
            current: dict[str, int] = dict.fromkeys(shard_capacities, 0)

            for worker in unassigned:
                # Pick shard with largest remaining need
                best_shard: str | None = None
                best_gap = -1
                for sid, need in shard_capacities.items():
                    gap = need - current[sid]
                    if gap > best_gap:
                        best_gap = gap
                        best_shard = sid
                if best_shard is None:
                    continue
                worker.shard_id = best_shard
                worker.status = "active"
                current[best_shard] += worker.capacity
                result[best_shard].append(worker.worker_id)

            return result

    # ── lifecycle ────────────────────────────────────────────────────

    def drain_worker(self, worker_id: str) -> bool:
        with self._lock:
            rec = self._workers.get(worker_id)
            if rec is None:
                return False
            rec.status = "draining"
            return True

    def get_stale_workers(self, timeout_s: float = 60.0) -> list[str]:
        now = time.time()
        with self._lock:
            return [wid for wid, w in self._workers.items() if now - w.last_heartbeat > timeout_s]

    # ── load management ──────────────────────────────────────────────

    def get_load_map(self) -> dict[str, float]:
        """Return {shard_id: average_load_ratio} for shards with workers."""
        with self._lock:
            shard_loads: dict[str, list[float]] = {}
            for w in self._workers.values():
                if w.shard_id is None or w.capacity == 0:
                    continue
                shard_loads.setdefault(w.shard_id, []).append(w.current_load / w.capacity)
            return {sid: sum(ratios) / len(ratios) for sid, ratios in shard_loads.items()}

    def rebalance(self, target_load: float = 0.7) -> list[tuple[str, str, str]]:
        """Move workers from overloaded shards to underloaded ones.

        Returns list of (worker_id, from_shard, to_shard).
        """
        with self._lock:
            shard_workers: dict[str, list[WorkerRecord]] = {}
            for w in self._workers.values():
                if w.shard_id is not None:
                    shard_workers.setdefault(w.shard_id, []).append(w)

            overloaded: list[str] = []
            underloaded: list[str] = []
            for sid, workers in shard_workers.items():
                total_cap = sum(w.capacity for w in workers)
                total_load = sum(w.current_load for w in workers)
                if total_cap == 0:
                    continue
                ratio = total_load / total_cap
                if ratio > target_load:
                    overloaded.append(sid)
                elif ratio < target_load * 0.5:
                    underloaded.append(sid)

            moves: list[tuple[str, str, str]] = []
            for over_sid in overloaded:
                if not underloaded:
                    break
                # Sort by load desc — move least-loaded worker from overloaded shard
                candidates = sorted(
                    shard_workers[over_sid],
                    key=lambda w: w.current_load,
                )
                for worker in candidates:
                    if worker.status == "draining":
                        continue
                    if not underloaded:
                        break
                    dest = underloaded[0]
                    from_shard = worker.shard_id or over_sid
                    worker.shard_id = dest
                    moves.append((worker.worker_id, from_shard, dest))
                    # Re-check if dest is still underloaded
                    dest_workers = shard_workers.setdefault(dest, [])
                    dest_workers.append(worker)
                    shard_workers[over_sid].remove(worker)
                    total_cap = sum(w.capacity for w in dest_workers)
                    total_load = sum(w.current_load for w in dest_workers)
                    if total_cap > 0 and total_load / total_cap >= target_load * 0.5:
                        underloaded.pop(0)
                    break  # one move per overloaded shard

            return moves
