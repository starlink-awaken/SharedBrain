from __future__ import annotations

"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Session manager tracking soul sessions with in-memory and SQLite-backed persistence
Owner: bos-core
Version: 1.0.0
module: session_manager
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Session Manager ≡ Manager
# 内涵 ≝ {Session, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SessionManager)}
# 功能 ⊢ {Session_Manager, Init_Session, Validate_Manager}
# =============================================================================
import json
import logging
import sqlite3
import time
import uuid
from typing import Any

_log = logging.getLogger(__name__)


class RoleSnapshot:
    """Lightweight snapshot of a session's current role/soul state."""

    def __init__(self, role_id: str, soul: _SoulData) -> None:
        self.role_id = role_id
        self.soul = soul


class _SoulData:
    """Internal holder for soul characteristics."""

    def __init__(self, raw: dict[str, Any]) -> None:
        self._raw = raw
        self.characteristics: dict[str, Any] = dict(raw.get("characteristics", {}))

    def set_dynamic_trait(self, key: str, value: Any) -> None:
        traits = self.characteristics.setdefault("dynamic_traits", {})
        traits[key] = value

    def to_dict(self) -> dict[str, Any]:
        return dict(self._raw, characteristics=self.characteristics)


class SessionManager:
    """Session lifecycle manager for soul-based role sessions.

    Supports in-memory operation and optional SQLite persistence for
    cross-process session sharing and restart resilience.

    Usage::

        manager = SessionManager()
        session_id = manager.create_session({"identity": {"role_id": "arch"}})
        role = manager.get_current_role(session_id)
        manager.update_session_trait(session_id, "focus", 0.9)
    """

    _CREATE_TABLE = """
    CREATE TABLE IF NOT EXISTS sessions (
        session_id              TEXT PRIMARY KEY,
        role_id                 TEXT NOT NULL,
        soul_json               TEXT NOT NULL,
        expiration_timestamp    REAL     DEFAULT NULL
    )
    """

    DEFAULT_TTL_SECONDS = 86400  # 24 hours

    def __init__(
        self,
        storage_path: str | None = None,
        cleanup_interval_seconds: int = 3600,
        auto_cleanup: bool = True,
    ) -> None:
        self._storage_path = storage_path
        self._sessions: dict[str, tuple[str, _SoulData]] = {}  # session_id -> (role_id, soul)
        self._session_expirations: dict[str, float] = {}  # session_id -> expiration epoch
        self._cleanup_interval = cleanup_interval_seconds
        self._cleanup_running = False
        self._cleanup_thread: Any = None  # threading.Thread, type stub may not exist

        if storage_path:
            self._init_db()
            self._load_from_db()

        if auto_cleanup:
            self._start_cleanup_thread()

    # ------------------------------------------------------------------
    # Auto-cleanup daemon thread
    # ------------------------------------------------------------------

    def _start_cleanup_thread(self) -> None:
        """Start a daemon thread that periodically purges expired sessions."""
        if self._cleanup_running:
            return
        import threading

        def _loop() -> None:
            while self._cleanup_running:
                self.delete_expired_sessions()
                # Sleep in short intervals so we can stop promptly
                for _ in range(self._cleanup_interval):
                    if not self._cleanup_running:
                        break
                    time.sleep(1)

        self._cleanup_running = True
        self._cleanup_thread = threading.Thread(target=_loop, daemon=True, name="SessionManagerCleanup")
        self._cleanup_thread.start()
        _log.debug("[SessionManager] cleanup thread started (interval=%ds)", self._cleanup_interval)

    def stop_cleanup_thread(self) -> None:
        """Stop the background cleanup thread. Idempotent."""
        self._cleanup_running = False
        if self._cleanup_thread is not None:
            self._cleanup_thread.join(timeout=2.0)
            self._cleanup_thread = None
            _log.debug("[SessionManager] cleanup thread stopped")

    # ------------------------------------------------------------------
    # DB helpers
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            conn.execute(self._CREATE_TABLE)
            conn.commit()

    def _load_from_db(self) -> None:
        now = time.time()
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            for row in conn.execute("SELECT session_id, role_id, soul_json, expiration_timestamp FROM sessions"):
                sid, role_id, soul_json, expiration_ts = row
                # Skip expired sessions on load
                if expiration_ts is not None and expiration_ts < now:
                    with sqlite3.connect(self._storage_path) as c2:  # type: ignore[arg-type]
                        c2.execute("DELETE FROM sessions WHERE session_id = ?", (sid,))
                        c2.commit()
                    _log.debug("[SessionManager] purged expired session=%s", sid)
                    continue
                raw = json.loads(soul_json)
                self._sessions[sid] = (role_id, _SoulData(raw))
                if expiration_ts is not None:
                    self._session_expirations[sid] = expiration_ts

    def _persist_session(self, session_id: str, role_id: str, soul: _SoulData) -> None:
        if not self._storage_path:
            return
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            expiration_ts = self._session_expirations.get(session_id)
            conn.execute(
                "INSERT OR REPLACE INTO sessions (session_id, role_id, soul_json, expiration_timestamp) VALUES (?, ?, ?, ?)",
                (session_id, role_id, json.dumps(soul.to_dict()), expiration_ts),
            )
            conn.commit()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def create_session(self, soul_data: dict[str, Any], ttl_seconds: int | None = None) -> str:
        """Create a new session from *soul_data* and return the session_id.

        *ttl_seconds* controls how long the session lives before being
        auto-purged.  Defaults to :attr:`DEFAULT_TTL_SECONDS` (24 h).
        """
        if ttl_seconds is None:
            ttl_seconds = self.DEFAULT_TTL_SECONDS
        session_id = str(uuid.uuid4())
        expiration_ts = time.time() + ttl_seconds
        identity = soul_data.get("identity", {})
        role_id = identity.get("role_id", "unknown")
        soul = _SoulData(soul_data)
        self._sessions[session_id] = (role_id, soul)
        self._session_expirations[session_id] = expiration_ts
        self._persist_session(session_id, role_id, soul)
        _log.debug("[SessionManager] created session=%s role_id=%s ttl=%ds", session_id, role_id, ttl_seconds)
        return session_id

    def get_current_role(self, session_id: str) -> RoleSnapshot:
        """Return a :class:`RoleSnapshot` for *session_id*.

        Raises :class:`KeyError` if the session does not exist or has expired.
        """
        expiration_ts = self._session_expirations.get(session_id)
        if expiration_ts is not None and expiration_ts < time.time():
            self.delete_session(session_id)
            raise KeyError(session_id)
        role_id, soul = self._sessions[session_id]
        return RoleSnapshot(role_id=role_id, soul=soul)

    def update_session_trait(self, session_id: str, key: str, value: Any) -> None:
        """Update a dynamic trait on *session_id*'s soul and persist."""
        role_id, soul = self._sessions[session_id]
        soul.set_dynamic_trait(key, value)
        self._persist_session(session_id, role_id, soul)
        _log.debug("[SessionManager] updated session=%s trait=%s value=%s", session_id, key, value)

    def delete_session(self, session_id: str) -> bool:
        """Remove *session_id*. Returns ``True`` if it existed."""
        existed = session_id in self._sessions
        self._sessions.pop(session_id, None)
        self._session_expirations.pop(session_id, None)
        if existed and self._storage_path:
            with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
                conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
                conn.commit()
        return existed

    def delete_expired_sessions(self) -> int:
        """Delete all sessions whose TTL has elapsed.

        Returns the number of sessions purged.
        """
        now = time.time()
        expired_ids = [
            sid for sid, ts in list(self._session_expirations.items())
            if ts < now
        ]
        count = 0
        for sid in expired_ids:
            if self.delete_session(sid):
                count += 1
        if count:
            _log.info("[SessionManager] purged %d expired session(s)", count)
        return count
