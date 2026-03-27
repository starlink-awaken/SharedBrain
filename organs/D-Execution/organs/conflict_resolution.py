# ---
# domain: D-Execution
# layer: organ
# status: active
# version: 1.0.0
# owner: @Prime
# authority: P6 Sprint
# ---
"""Multi-device conflict resolution for digital twin state synchronization."""

from __future__ import annotations

import hashlib
import logging
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


class ResolutionStrategy(Enum):
    LAST_WRITE_WINS = "last_write_wins"
    CRDT_MERGE = "crdt_merge"
    HUMAN_ARBITRATION = "human_arbitration"
    VECTOR_CLOCK = "vector_clock"


class ConflictType(Enum):
    FIELD_UPDATE = "field_update"
    CONCURRENT_EDIT = "concurrent_edit"
    DELETED_MODIFIED = "deleted_modified"
    SCHEMA_MISMATCH = "schema_mismatch"


@dataclass
class ConflictRecord:
    conflict_id: str
    entity_id: str
    entity_type: str
    conflict_type: ConflictType
    strategy: ResolutionStrategy
    detected_at: str
    local_value: Any = None
    remote_value: Any = None
    local_timestamp: str = ""
    remote_timestamp: str = ""
    vector_clock: dict | None = None
    resolved: bool = False
    resolved_at: str | None = None
    resolution: str | None = None
    resolved_value: Any = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["conflict_type"] = self.conflict_type.value
        d["strategy"] = self.strategy.value
        return d


@dataclass
class ResolutionResult:
    conflict_id: str
    strategy: ResolutionStrategy
    resolved: bool
    resolved_value: Any = None
    discarded_local: bool = False
    discarded_remote: bool = False
    merged: bool = False
    arbitration_required: bool = False


class CRDTGSet:
    def __init__(self) -> None:
        self._items: set = set()

    def add(self, item: str) -> None:
        self._items.add(item)

    def merge(self, other: "CRDTGSet") -> "CRDTGSet":
        result = CRDTGSet()
        result._items = self._items | other._items
        return result

    def value(self) -> set:
        return set(self._items)


class CRDTLWW:
    def __init__(self, value: Any = None, timestamp: float = 0.0) -> None:
        self._value = value
        self._timestamp = timestamp

    def set(self, value: Any, timestamp: float) -> None:
        if timestamp > self._timestamp:
            self._value = value
            self._timestamp = timestamp

    def merge(self, other: "CRDTLWW") -> "CRDTLWW":
        if other._timestamp > self._timestamp:
            return CRDTLWW(other._value, other._timestamp)
        return self

    def value(self) -> Any:
        return self._value


class CRDTORS:
    def __init__(self) -> None:
        self._adds: dict = {}
        self._removes: set = set()

    def add(self, value: str, timestamp: float) -> str:
        tag = hashlib.sha256(f"{value}:{timestamp}".encode()).hexdigest()[:12]
        self._adds[tag] = (value, timestamp)
        return tag

    def remove(self, tag: str) -> None:
        self._removes.add(tag)

    def merge(self, other: "CRDTORS") -> "CRDTORS":
        result = CRDTORS()
        result._adds = {**self._adds, **other._adds}
        result._removes = self._removes | other._removes
        return result

    def value(self) -> set:
        return {v for tag, (v, _) in self._adds.items() if tag not in self._removes}


@dataclass
class VectorClock:
    clock: dict = field(default_factory=dict)

    def increment(self, node_id: str) -> None:
        self.clock[node_id] = self.clock.get(node_id, 0) + 1

    def merge(self, other: "VectorClock") -> None:
        for node, count in other.clock.items():
            self.clock[node] = max(self.clock.get(node, 0), count)

    def compare(self, other: "VectorClock") -> int:
        dominated = False
        dominates = False
        for node in set(self.clock) | set(other.clock):
            sc = self.clock.get(node, 0)
            oc = other.clock.get(node, 0)
            if sc > oc:
                dominates = True
            elif sc < oc:
                dominated = True
            if dominates and dominated:
                break
        if dominates and dominated:
            return 0
        if dominates:
            return 1
        if dominated:
            return -1
        return 0


class ConflictResolver(BaseMembrane):
    def __init__(
        self,
        strategy: ResolutionStrategy = ResolutionStrategy.LAST_WRITE_WINS,
        arbitration_callback: Any | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/conflict_resolution.py")
        self._strategy = strategy
        self._arbitration_callback = arbitration_callback
        self._conflict_history: list = []
        self._crdt_store: dict = {}

    def set_strategy(self, strategy: ResolutionStrategy) -> None:
        _log.info("Switching strategy: %s -> %s", self._strategy.value, strategy.value)
        self._strategy = strategy

    def detect_conflict(
        self,
        entity_id: str,
        entity_type: str,
        local_value: Any,
        remote_value: Any,
        local_timestamp: str,
        remote_timestamp: str,
        vector_clock: dict | None = None,
    ) -> ConflictRecord:
        if local_value is None and remote_value is not None:
            conflict_type = ConflictType.DELETED_MODIFIED
        elif remote_value is None and local_value is not None:
            conflict_type = ConflictType.DELETED_MODIFIED
        elif isinstance(local_value, dict) and isinstance(remote_value, dict):
            if set(local_value.keys()) != set(remote_value.keys()):
                conflict_type = ConflictType.SCHEMA_MISMATCH
            else:
                conflict_type = ConflictType.CONCURRENT_EDIT
        else:
            conflict_type = ConflictType.CONCURRENT_EDIT

        record = ConflictRecord(
            conflict_id=f"CONF-{uuid.uuid4().hex[:12].upper()}",
            entity_id=entity_id,
            entity_type=entity_type,
            conflict_type=conflict_type,
            strategy=self._strategy,
            detected_at=datetime.now(UTC).isoformat(),
            local_value=local_value,
            remote_value=remote_value,
            local_timestamp=local_timestamp,
            remote_timestamp=remote_timestamp,
            vector_clock=vector_clock,
        )
        self._conflict_history.append(record)
        return record

    def resolve(self, record: ConflictRecord) -> ResolutionResult:
        if self._strategy == ResolutionStrategy.LAST_WRITE_WINS:
            return self._resolve_lww(record)
        elif self._strategy == ResolutionStrategy.CRDT_MERGE:
            return self._resolve_crdt(record)
        elif self._strategy == ResolutionStrategy.VECTOR_CLOCK:
            return self._resolve_vector_clock(record)
        elif self._strategy == ResolutionStrategy.HUMAN_ARBITRATION:
            return self._resolve_human(record)
        return self._resolve_lww(record)

    def _resolve_lww(self, record: ConflictRecord) -> ResolutionResult:
        local_ts = self._parse_timestamp(record.local_timestamp)
        remote_ts = self._parse_timestamp(record.remote_timestamp)
        if remote_ts >= local_ts:
            winner = record.remote_value
            discarded_local, discarded_remote = True, False
        else:
            winner = record.local_value
            discarded_local, discarded_remote = False, True
        self._mark_resolved(record, "last_write_wins", winner)
        return ResolutionResult(
            conflict_id=record.conflict_id,
            strategy=ResolutionStrategy.LAST_WRITE_WINS,
            resolved=True,
            resolved_value=winner,
            discarded_local=discarded_local,
            discarded_remote=discarded_remote,
        )

    def _resolve_crdt(self, record: ConflictRecord) -> ResolutionResult:
        local, remote = record.local_value, record.remote_value
        if isinstance(local, dict) and isinstance(remote, dict):
            merged: dict = {}
            all_keys = set(local.keys()) | set(remote.keys())
            for key in all_keys:
                lv, rv = local.get(key), remote.get(key)
                if lv is None:
                    merged[key] = rv
                elif rv is None:
                    merged[key] = lv
                elif lv == rv:
                    merged[key] = lv
                else:
                    sub = self.detect_conflict(f"{record.entity_id}.{key}", record.entity_type, lv, rv, record.local_timestamp, record.remote_timestamp)
                    merged[key] = self.resolve(sub).resolved_value
            self._mark_resolved(record, "crdt_merge", merged)
            return ResolutionResult(conflict_id=record.conflict_id, strategy=ResolutionStrategy.CRDT_MERGE, resolved=True, resolved_value=merged, merged=True)
        elif isinstance(local, (list, set)) and isinstance(remote, (list, set)):
            crdt = CRDTORS()
            for item in local:
                crdt.add(str(item), self._parse_timestamp(record.local_timestamp))
            for item in remote:
                crdt.add(str(item), self._parse_timestamp(record.remote_timestamp))
            self._mark_resolved(record, "crdt_merge", list(crdt.value()))
            return ResolutionResult(conflict_id=record.conflict_id, strategy=ResolutionStrategy.CRDT_MERGE, resolved=True, resolved_value=list(crdt.value()), merged=True)
        return self._resolve_lww(record)

    def _resolve_vector_clock(self, record: ConflictRecord) -> ResolutionResult:
        vc_local = VectorClock(record.vector_clock or {})
        vc_remote = VectorClock(record.vector_clock or {})
        cmp_ = vc_local.compare(vc_remote)
        if cmp_ == 1:
            winner, discarded_local, discarded_remote = record.local_value, False, True
        elif cmp_ == -1:
            winner, discarded_local, discarded_remote = record.remote_value, True, False
        else:
            return self._resolve_lww(record)
        self._mark_resolved(record, "vector_clock", winner)
        return ResolutionResult(conflict_id=record.conflict_id, strategy=ResolutionStrategy.VECTOR_CLOCK, resolved=True, resolved_value=winner, discarded_local=discarded_local, discarded_remote=discarded_remote)

    def _resolve_human(self, record: ConflictRecord) -> ResolutionResult:
        self._mark_resolved(record, "human_arbitration", None)
        if self._arbitration_callback:
            try:
                self._arbitration_callback(record)
            except Exception as exc:
                _log.warning("[ConflictResolver] Arbitration callback error: %s", exc)
        return ResolutionResult(conflict_id=record.conflict_id, strategy=ResolutionStrategy.HUMAN_ARBITRATION, resolved=False, arbitration_required=True)

    def crdt_get(self, entity_id: str) -> Any:
        return self._crdt_store.get(entity_id)

    def crdt_put(self, entity_id: str, value: Any, timestamp: float) -> Any:
        existing = self._crdt_store.get(entity_id)
        if existing is None:
            self._crdt_store[entity_id] = CRDTLWW(value, timestamp)
            return value
        if isinstance(existing, CRDTLWW):
            existing.set(value, timestamp)
            return existing.value()
        return value

    def get_conflict_history(self, entity_id: str | None = None, resolved_only: bool = False) -> list:
        records = self._conflict_history
        if entity_id is not None:
            records = [r for r in records if r.entity_id == entity_id]
        if resolved_only:
            records = [r for r in records if r.resolved]
        return records

    def get_pending_conflicts(self) -> list:
        return [r for r in self._conflict_history if not r.resolved]

    def resolve_pending(self, conflict_id: str, resolution: str, resolved_value: Any) -> bool:
        for record in self._conflict_history:
            if record.conflict_id == conflict_id:
                record.resolved = True
                record.resolved_at = datetime.now(UTC).isoformat()
                record.resolution = resolution
                record.resolved_value = resolved_value
                return True
        return False

    def resolve_session_conflict(
        self,
        session_id: str,
        local_state: dict,
        remote_state: dict,
        local_timestamp: str,
        remote_timestamp: str,
    ) -> dict:
        result: dict = {}
        all_keys = set(local_state.keys()) | set(remote_state.keys())
        for key in all_keys:
            lv, rv = local_state.get(key), remote_state.get(key)
            if lv is None:
                result[key] = rv
            elif rv is None:
                result[key] = lv
            elif lv == rv:
                result[key] = lv
            else:
                record = self.detect_conflict(f"{session_id}.{key}", "session", lv, rv, local_timestamp, remote_timestamp)
                result[key] = self.resolve(record).resolved_value
        return result

    def _parse_timestamp(self, ts: str) -> float:
        if not ts:
            return 0.0
        try:
            return datetime.fromisoformat(ts).timestamp()
        except (ValueError, TypeError):
            return 0.0

    def _mark_resolved(self, record: ConflictRecord, resolution: str, value: Any) -> None:
        record.resolved = True
        record.resolved_at = datetime.now(UTC).isoformat()
        record.resolution = resolution
        record.resolved_value = value


__all__ = [
    "ConflictRecord", "ConflictResolver", "ConflictType",
    "CRDTGSet", "CRDTLWW", "CRDTORS",
    "ResolutionResult", "ResolutionStrategy", "VectorClock",
]
