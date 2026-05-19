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
# Federation State Syncer ≡ Module
# 内涵 ≝ {Federation, State, Syncer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FederationStateSyncer)}
# 功能 ⊢ {Federation_State, State_Syncer, Syncer_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: mesh
# status: active
# ---

import copy
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class VectorClock:
    clocks: dict[str, int] = field(default_factory=dict)

    def increment(self, node_id: str) -> None:
        """Increment counter for node_id."""
        self.clocks[node_id] = self.clocks.get(node_id, 0) + 1

    def merge(self, other: VectorClock) -> None:
        """Merge by taking max of each counter."""
        for node_id, counter in other.clocks.items():
            self.clocks[node_id] = max(self.clocks.get(node_id, 0), counter)

    def happens_before(self, other: VectorClock) -> bool:
        """True if self happens-before other (self <= other, and at least one strict <)."""
        all_keys = set(self.clocks) | set(other.clocks)
        at_least_one_less = False
        for k in all_keys:
            s = self.clocks.get(k, 0)
            o = other.clocks.get(k, 0)
            if s > o:
                return False
            if s < o:
                at_least_one_less = True
        return at_least_one_less

    def is_concurrent(self, other: VectorClock) -> bool:
        """True if neither happens-before the other."""
        return not self.happens_before(other) and not other.happens_before(self)


@dataclass
class CRDTState:
    node_id: str
    data: dict
    clock: VectorClock = field(default_factory=VectorClock)
    version: int = 0
    last_sync: float | None = None


class FederationStateSyncer:
    """CRDT-based cross-node state synchroniser.

    Supports G-Counter, LWW-Register, OR-Set with vector-clock
    causal ordering and an anti-entropy sync protocol.
    """

    def __init__(self, node_id: str, config: dict | None = None) -> None:
        self._node_id = node_id
        self._config = config or {}
        self._lock = threading.Lock()

        # CRDT stores – separated by type
        self._lww_registers: dict[str, tuple[Any, float, str]] = {}
        self._g_counters: dict[str, dict[str, int]] = {}
        self._or_sets: dict[str, dict[str, tuple[str, str]]] = {}

        self._clock = VectorClock()
        self._clock.increment(node_id)
        self._version = 0
        self._last_sync: float | None = None

        self._stats: dict[str, int] = {
            "sets": 0,
            "gets": 0,
            "increments": 0,
            "set_adds": 0,
            "set_removes": 0,
            "syncs_sent": 0,
            "syncs_received": 0,
            "conflicts_resolved": 0,
        }

    # ------------------------------------------------------------------
    # LWW-Register
    # ------------------------------------------------------------------

    def set(self, key: str, value: Any) -> None:
        """LWW-Register write."""
        with self._lock:
            self._lww_registers[key] = (value, time.time(), self._node_id)
            self._clock.increment(self._node_id)
            self._version += 1
            self._stats["sets"] += 1
            _log.debug("LWW set key=%s node=%s v=%d", key, self._node_id, self._version)

    def get(self, key: str) -> Any:
        """Resolve a key across all CRDT stores (LWW → G-Counter → OR-Set)."""
        with self._lock:
            self._stats["gets"] += 1

            if key in self._lww_registers:
                return self._lww_registers[key][0]

            if key in self._g_counters:
                return sum(self._g_counters[key].values())

            if key in self._or_sets:
                return self._resolve_or_set(self._or_sets[key])

            return None

    # ------------------------------------------------------------------
    # G-Counter
    # ------------------------------------------------------------------

    def increment(self, key: str, amount: int = 1) -> int:
        """Increment a grow-only counter and return the global total."""
        with self._lock:
            if key not in self._g_counters:
                self._g_counters[key] = {}
            self._g_counters[key][self._node_id] = (
                self._g_counters[key].get(self._node_id, 0) + amount
            )
            self._clock.increment(self._node_id)
            self._version += 1
            self._stats["increments"] += 1
            total = sum(self._g_counters[key].values())
            _log.debug("G-counter increment key=%s total=%d", key, total)
            return total

    # ------------------------------------------------------------------
    # OR-Set
    # ------------------------------------------------------------------

    def add_to_set(self, key: str, item: str) -> None:
        """Add *item* to an observed-remove set under *key*."""
        with self._lock:
            if key not in self._or_sets:
                self._or_sets[key] = {}
            tag = f"{self._node_id}:{uuid.uuid4().hex[:8]}"
            self._or_sets[key][tag] = (item, "add")
            self._clock.increment(self._node_id)
            self._version += 1
            self._stats["set_adds"] += 1
            _log.debug("OR-set add key=%s item=%s tag=%s", key, item, tag)

    def remove_from_set(self, key: str, item: str) -> None:
        """Tombstone all current "add" entries for *item* in the OR-set."""
        with self._lock:
            entries = self._or_sets.get(key, {})
            for tag, (existing_item, state) in list(entries.items()):
                if existing_item == item and state == "add":
                    entries[tag] = (item, "remove")
            self._clock.increment(self._node_id)
            self._version += 1
            self._stats["set_removes"] += 1
            _log.debug("OR-set remove key=%s item=%s", key, item)

    # ------------------------------------------------------------------
    # Sync protocol
    # ------------------------------------------------------------------

    def get_sync_state(self) -> CRDTState:
        """Snapshot the local state for transmission to a peer."""
        with self._lock:
            data = {
                "lww": copy.deepcopy(self._lww_registers),
                "g_counters": copy.deepcopy(self._g_counters),
                "or_sets": copy.deepcopy(self._or_sets),
            }
            state = CRDTState(
                node_id=self._node_id,
                data=data,
                clock=copy.deepcopy(self._clock),
                version=self._version,
            )
            self._stats["syncs_sent"] += 1
            _log.debug("get_sync_state node=%s v=%d", self._node_id, self._version)
            return state

    def receive_sync(self, remote_state: CRDTState) -> dict:
        """Merge a remote CRDT state into the local stores."""
        with self._lock:
            conflicts = 0
            merged_keys: set[str] = set()

            remote_data = remote_state.data

            # --- LWW registers ---
            for key, remote_entry in remote_data.get("lww", {}).items():
                merged_keys.add(key)
                r_value, r_ts, r_node = remote_entry
                if key in self._lww_registers:
                    _l_value, l_ts, _l_node = self._lww_registers[key]
                    if r_ts > l_ts:
                        self._lww_registers[key] = remote_entry
                        conflicts += 1
                    elif r_ts == l_ts and r_node != _l_node:
                        conflicts += 1
                        if r_node > _l_node:
                            self._lww_registers[key] = remote_entry
                else:
                    self._lww_registers[key] = remote_entry

            # --- G-Counters ---
            for key, remote_counters in remote_data.get("g_counters", {}).items():
                merged_keys.add(key)
                if key not in self._g_counters:
                    self._g_counters[key] = {}
                for nid, count in remote_counters.items():
                    self._g_counters[key][nid] = max(self._g_counters[key].get(nid, 0), count)

            # --- OR-Sets ---
            for key, remote_tags in remote_data.get("or_sets", {}).items():
                merged_keys.add(key)
                if key not in self._or_sets:
                    self._or_sets[key] = {}
                for tag, entry in remote_tags.items():
                    self._or_sets[key][tag] = entry

            # --- Vector clock & bookkeeping ---
            self._clock.merge(remote_state.clock)
            self._clock.increment(self._node_id)
            self._version += 1
            self._last_sync = time.time()
            self._stats["syncs_received"] += 1
            self._stats["conflicts_resolved"] += conflicts

            result = {"merged_keys": len(merged_keys), "conflicts": conflicts}
            _log.debug(
                "receive_sync from=%s merged=%d conflicts=%d",
                remote_state.node_id,
                result["merged_keys"],
                result["conflicts"],
            )
            return result

    def anti_entropy(self, peer_state: CRDTState) -> tuple[CRDTState, CRDTState]:
        """Run a full anti-entropy round: send local state, merge peer state."""
        state_to_send = self.get_sync_state()
        self.receive_sync(peer_state)
        merged_local = self.get_sync_state()
        return state_to_send, merged_local

    # ------------------------------------------------------------------
    # Read helpers
    # ------------------------------------------------------------------

    def get_clock(self) -> VectorClock:
        """Return a copy of the current vector clock."""
        with self._lock:
            return copy.deepcopy(self._clock)

    def get_all(self) -> dict:
        """Return every key with its resolved value."""
        with self._lock:
            result: dict[str, Any] = {}
            for key, (value, _ts, _node) in self._lww_registers.items():
                result[key] = value
            for key, counters in self._g_counters.items():
                result[key] = sum(counters.values())
            for key, tags in self._or_sets.items():
                result[key] = self._resolve_or_set(tags)
            return result

    def get_stats(self) -> dict:
        """Return a copy of the operation statistics."""
        with self._lock:
            return dict(self._stats)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _resolve_or_set(
        tags: dict[str, tuple[str, str]],
    ) -> set[str]:
        """Compute the live members of an OR-set from its tag map."""
        added: dict[str, set[str]] = {}
        removed: dict[str, set[str]] = {}
        for tag, (item, state) in tags.items():
            if state == "add":
                added.setdefault(item, set()).add(tag)
            else:
                removed.setdefault(item, set()).add(tag)

        result: set[str] = set()
        for item, add_tags in added.items():
            if add_tags - removed.get(item, set()):
                result.add(item)
        return result
