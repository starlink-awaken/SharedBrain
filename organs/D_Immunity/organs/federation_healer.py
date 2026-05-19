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
# Federation Healer ≡ Module
# 内涵 ≝ {Federation, Healer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FederationHealer)}
# 功能 ⊢ {Federation_Healer, Init_Federation, Validate_Healer}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

import asyncio
import hashlib
import importlib
import json
import logging
import sqlite3
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Protocol

from .patch_executors import (
    ConfigExecutor,
    ProcessExecutor,
    QuarantineExecutor,
)

_log = logging.getLogger(__name__)


class _NodeEndpointLike(Protocol):
    """Minimal peer shape needed for patch broadcasting."""

    node_id: str


class _BroadcastTransport(Protocol):
    """Transport surface used by broadcast_patch()."""

    def list_nodes(self, status: str | None = None) -> list[_NodeEndpointLike]: ...

    def send(self, receiver: str, msg_type: str, payload: dict[str, object]) -> object: ...


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass
class FailureRecord:
    id: str
    node_id: str
    component: str
    error_type: str
    details: str
    timestamp: float
    healed: bool = False


@dataclass
class HealingPatch:
    id: str
    failure_id: str
    node_id: str
    patch_type: str  # config / parameter / quarantine / restart
    action: dict
    created_at: float = field(default_factory=time.time)


@dataclass
class ImmuneFact:
    id: str
    failure_pattern: str
    patch_id: str
    source_node: str
    learned_at: float
    applied_count: int = 0


@dataclass
class BroadcastResult:
    peers_sent: int
    peers_failed: int
    errors: list[str]


@dataclass
class ApplyResult:
    success: bool
    action_taken: str
    error: str | None = None


# ---------------------------------------------------------------------------
# Patch-type routing helpers
# ---------------------------------------------------------------------------

_ERROR_TYPE_TO_PATCH: list[tuple[list[str], str]] = [
    (["config"], "config"),
    (["threshold", "parameter"], "parameter"),
    (["crash", "unresponsive", "oom"], "quarantine"),
    (["restart", "hang", "timeout"], "restart"),
]


def _infer_patch_type(error_type: str) -> str:
    lower = error_type.lower()
    for keywords, ptype in _ERROR_TYPE_TO_PATCH:
        if any(kw in lower for kw in keywords):
            return ptype
    return "restart"


def _build_action(patch_type: str, component: str, details: str) -> dict[str, Any]:
    if patch_type == "config":
        return {
            "action": "update_config",
            "key": f"{component}.auto_healed",
            "value": "true",
        }
    if patch_type == "parameter":
        return {
            "action": "adjust_threshold",
            "param": f"{component}.threshold",
            "old": 100,
            "new": 150,
        }
    if patch_type == "quarantine":
        return {
            "action": "quarantine_component",
            "component": component,
            "duration_s": 300,
        }
    # restart (default)
    return {"action": "restart_component", "component": component}


def _failure_pattern_hash(component: str, error_type: str) -> str:
    raw = f"{component}:{error_type}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


# ---------------------------------------------------------------------------
# FederationHealer
# ---------------------------------------------------------------------------


class FederationHealer:
    """Cross-node healing broadcast for the D-Immunity domain.

    Detects failures, generates healing patches, broadcasts them to
    federation peers, and maintains a local immune-fact registry so
    that already-seen failure patterns are auto-healed.
    """

    def __init__(self, node_id: str, db_path: Path) -> None:
        self.node_id = node_id
        self.db_path = Path(db_path)
        self._lock = threading.Lock()
        self._applied_patches: dict[str, ApplyResult] = {}
        self._conn = self._init_db()

        # [P0-FIX] 初始化补丁执行器
        self._executors: dict[str, Any] = {
            "config": ConfigExecutor(),
            "parameter": ConfigExecutor(),  # 复用配置执行器
            "restart": ProcessExecutor(),
            "quarantine": QuarantineExecutor(),
        }

    # -- DB setup -----------------------------------------------------------

    def _init_db(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.row_factory = sqlite3.Row
        conn.executescript(
            """\
            CREATE TABLE IF NOT EXISTS failure_records (
                id          TEXT PRIMARY KEY,
                node_id     TEXT NOT NULL,
                component   TEXT NOT NULL,
                error_type  TEXT NOT NULL,
                details     TEXT NOT NULL,
                timestamp   REAL NOT NULL,
                healed      INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS healing_patches (
                id          TEXT PRIMARY KEY,
                failure_id  TEXT NOT NULL,
                node_id     TEXT NOT NULL,
                patch_type  TEXT NOT NULL,
                action      TEXT NOT NULL,
                created_at  REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS immune_facts (
                id               TEXT PRIMARY KEY,
                failure_pattern  TEXT NOT NULL UNIQUE,
                patch_id         TEXT NOT NULL,
                source_node      TEXT NOT NULL,
                learned_at       REAL NOT NULL,
                applied_count    INTEGER NOT NULL DEFAULT 0
            );
            """
        )
        conn.commit()
        return conn

    # -- helpers ------------------------------------------------------------

    def _store_failure(self, rec: FailureRecord) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO failure_records "
                "(id, node_id, component, error_type, details, timestamp, healed) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    rec.id,
                    rec.node_id,
                    rec.component,
                    rec.error_type,
                    rec.details,
                    rec.timestamp,
                    int(rec.healed),
                ),
            )
            self._conn.commit()

    def _mark_healed(self, failure_id: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE failure_records SET healed = 1 WHERE id = ?",
                (failure_id,),
            )
            self._conn.commit()

    def _store_patch(self, patch: HealingPatch) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO healing_patches "
                "(id, failure_id, node_id, patch_type, action, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    patch.id,
                    patch.failure_id,
                    patch.node_id,
                    patch.patch_type,
                    json.dumps(patch.action),
                    patch.created_at,
                ),
            )
            self._conn.commit()

    def _store_immune_fact(self, fact: ImmuneFact) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO immune_facts "
                "(id, failure_pattern, patch_id, source_node, learned_at, applied_count) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    fact.id,
                    fact.failure_pattern,
                    fact.patch_id,
                    fact.source_node,
                    fact.learned_at,
                    fact.applied_count,
                ),
            )
            self._conn.commit()

    def _increment_applied_count(self, failure_pattern: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE immune_facts SET applied_count = applied_count + 1 "
                "WHERE failure_pattern = ?",
                (failure_pattern,),
            )
            self._conn.commit()

    def _lookup_immune_fact(self, failure_pattern: str) -> ImmuneFact | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM immune_facts WHERE failure_pattern = ?",
                (failure_pattern,),
            ).fetchone()
        if row is None:
            return None
        return ImmuneFact(
            id=row["id"],
            failure_pattern=row["failure_pattern"],
            patch_id=row["patch_id"],
            source_node=row["source_node"],
            learned_at=row["learned_at"],
            applied_count=row["applied_count"],
        )

    def _lookup_patch(self, patch_id: str) -> HealingPatch | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM healing_patches WHERE id = ?",
                (patch_id,),
            ).fetchone()
        if row is None:
            return None
        return HealingPatch(
            id=row["id"],
            failure_id=row["failure_id"],
            node_id=row["node_id"],
            patch_type=row["patch_type"],
            action=json.loads(row["action"]),
            created_at=row["created_at"],
        )

    def _get_transport_class(self):  # noqa: ANN202
        mod = importlib.import_module("nucleus.Z_Microkernel.mesh.protocols.federation_transport")
        return mod.FederationTransport

    # -- public API ---------------------------------------------------------

    def detect_failure(
        self,
        component: str,
        error_type: str,
        details: str,
    ) -> FailureRecord:
        """Record a local failure.  Auto-heals if the pattern is already known."""
        rec = FailureRecord(
            id=str(uuid.uuid4()),
            node_id=self.node_id,
            component=component,
            error_type=error_type,
            details=details,
            timestamp=time.time(),
        )
        pattern = _failure_pattern_hash(component, error_type)
        existing = self._lookup_immune_fact(pattern)

        if existing is not None:
            patch = self._lookup_patch(existing.patch_id)
            if patch is not None:
                self.apply_patch_locally(patch)
                rec.healed = True
                self._increment_applied_count(pattern)
                _log.info(
                    "Auto-healed %s:%s via immune fact %s",
                    component,
                    error_type,
                    existing.id,
                )

        self._store_failure(rec)
        return rec

    def generate_patch(self, failure: FailureRecord) -> HealingPatch:
        """Create a healing patch for *failure* based on its error type."""
        ptype = _infer_patch_type(failure.error_type)
        action = _build_action(ptype, failure.component, failure.details)
        patch = HealingPatch(
            id=str(uuid.uuid4()),
            failure_id=failure.id,
            node_id=self.node_id,
            patch_type=ptype,
            action=action,
        )
        self._store_patch(patch)

        # Record an immune fact locally.
        pattern = _failure_pattern_hash(failure.component, failure.error_type)
        fact = ImmuneFact(
            id=str(uuid.uuid4()),
            failure_pattern=pattern,
            patch_id=patch.id,
            source_node=self.node_id,
            learned_at=time.time(),
        )
        self._store_immune_fact(fact)

        self._mark_healed(failure.id)
        return patch

    def broadcast_patch(
        self,
        patch: HealingPatch,
        transport: _BroadcastTransport,
    ) -> BroadcastResult:
        """Broadcast *patch* to all federation peers via *transport*."""
        payload = {
            "type": "healing_patch",
            "source_node": self.node_id,
            "patch": asdict(patch),
        }
        peers = transport.list_nodes()
        sent = 0
        failed = 0
        errors: list[str] = []
        for peer in peers:
            try:
                transport.send(peer.node_id, "broadcast", payload)
                sent += 1
            except Exception as exc:  # noqa: BLE001
                failed += 1
                errors.append(f"{peer.node_id}: {exc}")
                _log.warning("Failed to send patch to %s: %s", peer.node_id, exc)
        return BroadcastResult(peers_sent=sent, peers_failed=failed, errors=errors)

    def receive_patch(self, message: dict) -> ApplyResult:
        """Receive a remote healing patch, store the immune fact, apply locally."""
        try:
            patch_data = message["patch"]
            source_node = message.get("source_node", patch_data.get("node_id", "unknown"))
        except (KeyError, TypeError) as exc:
            return ApplyResult(success=False, action_taken="none", error=str(exc))

        patch = HealingPatch(
            id=patch_data["id"],
            failure_id=patch_data["failure_id"],
            node_id=patch_data["node_id"],
            patch_type=patch_data["patch_type"],
            action=patch_data["action"],
            created_at=patch_data.get("created_at", time.time()),
        )
        self._store_patch(patch)

        # Derive pattern from the action to store an immune fact.
        component = patch.action.get("component", patch.action.get("key", "unknown"))
        pattern = _failure_pattern_hash(component, patch.patch_type)
        fact = ImmuneFact(
            id=str(uuid.uuid4()),
            failure_pattern=pattern,
            patch_id=patch.id,
            source_node=source_node,
            learned_at=time.time(),
        )
        self._store_immune_fact(fact)

        return self.apply_patch_locally(patch)

    def apply_patch_locally(self, patch: HealingPatch) -> ApplyResult:
        """Synchronously apply a healing patch while reusing async executors."""
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self._apply_patch_locally_async(patch))

        result: ApplyResult | None = None
        error: BaseException | None = None

        def _runner() -> None:
            nonlocal result, error
            try:
                result = asyncio.run(self._apply_patch_locally_async(patch))
            except BaseException as exc:  # noqa: BLE001 - defensive bridge for asyncio.run in thread
                error = exc

        thread = threading.Thread(target=_runner, daemon=True)
        thread.start()
        thread.join()

        if error is not None:
            raise error
        if result is None:
            raise RuntimeError("Patch application completed without a result")
        return result

    async def _apply_patch_locally_async(self, patch: HealingPatch) -> ApplyResult:
        """[P0-FIX] Apply a healing patch to local state with actual execution."""
        if patch.patch_type in {"config", "parameter"} and not (
            patch.action.get("file") or patch.action.get("config_file")
        ):
            return self._apply_patch_description_only(patch)

        executor = self._executors.get(patch.patch_type)
        if not executor:
            # 未知类型，回退到描述模式
            return self._apply_patch_description_only(patch)

        try:
            # 执行前备份
            backup = await executor.backup(patch.action)
            if not backup.success:
                return ApplyResult(
                    success=False,
                    action_taken="backup_failed",
                    error=f"Failed to create backup: {backup.error}"
                )

            # 执行补丁
            result = await executor.execute_with_rollback(patch.action)

            if result.success:
                self._applied_patches[patch.id] = result
                _log.info("Applied patch %s: %s", patch.id, result.action_taken)
            else:
                _log.error("Failed to apply patch %s: %s", patch.id, result.error)

            return result

        except (OSError, ValueError, RuntimeError) as exc:
            error_msg = f"Patch application failed: {str(exc)}"
            _log.exception("Exception applying patch %s", patch.id)
            return ApplyResult(success=False, action_taken="exception", error=error_msg)

    def _apply_patch_description_only(self, patch: HealingPatch) -> ApplyResult:
        """回退：仅记录描述（旧行为）"""
        action_name = patch.action.get("action", "unknown")
        if patch.patch_type == "config":
            desc = f"updated config {patch.action.get('key')} = {patch.action.get('value')}"
        elif patch.patch_type == "parameter":
            desc = f"adjusted {patch.action.get('param')} from {patch.action.get('old')} to {patch.action.get('new')}"
        elif patch.patch_type == "quarantine":
            desc = f"quarantined {patch.action.get('component')} for {patch.action.get('duration_s')}s"
        elif patch.patch_type == "restart":
            desc = f"restarted {patch.action.get('component')}"
        else:
            desc = f"applied {action_name}"

        result = ApplyResult(success=True, action_taken=desc)
        self._applied_patches[patch.id] = result
        _log.info("Applied patch %s (description only): %s", patch.id, desc)
        return result

    def get_immune_registry(self) -> list[ImmuneFact]:
        """Return all known immune facts (local + received)."""
        with self._lock:
            rows = self._conn.execute("SELECT * FROM immune_facts").fetchall()
        return [
            ImmuneFact(
                id=r["id"],
                failure_pattern=r["failure_pattern"],
                patch_id=r["patch_id"],
                source_node=r["source_node"],
                learned_at=r["learned_at"],
                applied_count=r["applied_count"],
            )
            for r in rows
        ]

    def close(self) -> None:
        self._conn.close()

    def get_executor_stats(self) -> dict[str, Any]:
        """获取执行器统计信息"""
        return {
            "executors": list(self._executors.keys()),
            "applied_patches_count": len(self._applied_patches),
            "recent_patches": list(self._applied_patches.keys())[-10:]
        }
