from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os
import sqlite3
import threading
import time

# mypy: disable-error-code=no-redef
from contextlib import AbstractContextManager
from typing import Any, Protocol

from nucleus.Z_Microkernel.organs.security_protocol import ISecurity
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

from .immunity_exceptions import ThreatLevelExceededError  # noqa: F401 (re-exported)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: AGENTS.md
Layer: L3
Constraint: "[!!] IMMUNITY_AUDIT_HOOK"
---
"""
# 🛡️ 免疫守卫 (Immunity Guard)
# 职责: 执行《免疫层沙盒防线与异常调度协议 v1.0》的底层拦截与惩罚机制。

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Re-export constants so existing imports remain unchanged
# ---------------------------------------------------------------------------
# Import mixins
from .immunity_guard_audit import _ImmunityGuardAuditMixin  # noqa: E402
from .immunity_guard_constants import (  # noqa: E402, F401
    _AUTO_HEAL_THRESHOLD,
    _BOS_AUDIT_DB_DEFAULT,
    _BOS_FROZEN_AGENTS_DB,
    _BOS_QUARANTINE_DIR_DEFAULT,
    _BOS_SAFE_MODE_FLAG,
    _DEFAULT_WHITELIST,
    _FREEZE_THRESHOLD,
    _IMMUNITY_DATA_DIR,
    _TL3_ESCALATION_COUNT,
    _TL4_ESCALATION_COUNT,
    _TL5_ESCALATION_COUNT,
    _TL_DYNAMIC,
    _TL_FATAL,
    _TL_WARN,
    SACRED_PATHS,
    THREAT_RESPONSES,
)

# Re-export helper functions so test imports remain unchanged
from .immunity_guard_helpers import (  # noqa: E402, F401
    _is_address_allowed,
    _is_benign_compile_event,
    _is_loopback_address,
)
from .immunity_guard_threat import _ImmunityGuardThreatMixin  # noqa: E402

__all__ = ["ImmunityGuard", "THREAT_RESPONSES", "SACRED_PATHS", "WHITELIST"]

# Module-level mutable whitelist — updated at runtime by _load_whitelist_from_db
WHITELIST: dict[str, list[str]] = dict(_DEFAULT_WHITELIST)

# =============================================================================
# BOS_DATA_DIR — configurable persistent data directory
# =============================================================================
BOS_DATA_DIR: str = os.environ.get("BOS_DATA_DIR", os.path.expanduser("~/.bos/data"))
"""Root directory for B-OS persistent state (overridable via BOS_DATA_DIR env var)."""

_WHITELIST_DB: str = os.path.join(BOS_DATA_DIR, "whitelist.db")
"""SQLite DB path for per-agent whitelisted calls."""

_SAFE_MODE_DB: str = os.path.join(BOS_DATA_DIR, "safe_mode.db")
"""SQLite DB path for persisting Safe Mode activation state."""


class _PermissionSetLike(Protocol):
    """Minimal permission surface returned by RoleManager."""

    allowed_operations: list[str]

# 必须继承基础物理沙盒膜
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as _BaseMembrane
except (SyntaxError, ImportError):

    class _BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None:
            pass

        def validate_internal_state(self) -> bool:
            return True


class ImmunityGuard(_ImmunityGuardAuditMixin, _ImmunityGuardThreatMixin, _BaseMembrane, ISecurity):
    """B-OS 免疫层的物理执行器官

    职责：执行《免疫层沙盒防线与异常调度协议 v1.0》的底层拦截与惩罚机制，
    包括审计钩子拦截、RBAC 权限检查、威胁响应与隔离。

    Decomposed into focused sub-modules:
    - immunity_guard_audit.py    — audit hook, log_threat, assess_threat_level
    - immunity_guard_threat.py   — quarantine, healing, safe-mode, repair tokens
    - immunity_guard_constants.py — module-level constants
    - immunity_guard_helpers.py  — standalone helper functions
    """

    # 类级别审计钩子状态 + Lock 保证多实例线程安全
    _audit_hook_installed: bool = False
    _lock: threading.Lock = threading.Lock()

    # Audit event dedup TTL (seconds)
    _AUDIT_CACHE_TTL: float = 5.0
    """重复审计事件去重 TTL（秒）。相同 (agent_id, event) 在此窗口内只写一次 DB。"""

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="D-Immunity/organs/immunity_guard.py")
        self.db_path = db_path or os.environ.get("BOS_AUDIT_DB", _BOS_AUDIT_DB_DEFAULT)
        self.quarantine_dir = os.environ.get("BOS_QUARANTINE_DIR", _BOS_QUARANTINE_DIR_DEFAULT)

        # 确保目录存在
        if self.db_path != ":memory:":
            db_dir = os.path.dirname(self.db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
        if self.quarantine_dir:
            os.makedirs(self.quarantine_dir, exist_ok=True)

        # 审计事件去重缓存
        self._audit_cache: dict[str, float] = {}
        self._audit_cache_ts: dict[str, float] = {}
        self._audit_access_count: int = 0

        try:
            self.initialize()
        except sqlite3.Error as e:
            _log.error("Failed to initialize ImmunityGuard database at %s: %s", self.db_path, e)
            raise

        self._whitelist: dict[str, list[str]] = self._load_whitelist_from_db()
        self._restore_safe_mode_from_db()

        with ImmunityGuard._lock:
            if not ImmunityGuard._audit_hook_installed:
                self._install_audit_hook()
                ImmunityGuard._audit_hook_installed = True

        # [RFC-004] Trace Analysis Integration
        try:
            from organs.D_Immunity.organs.trace_analyzer import analyzer

            self.analyzer = analyzer
        except ImportError:
            self.analyzer = None

    def _handle_check_trace(self, params: dict[str, Any]) -> dict[str, Any]:
        """检查 Trace 健康状态。"""
        trace_id = params.get("trace_id")
        if not trace_id:
            return {
                "status": "error",
                "message": "trace_id is required for immunity trace checks",
                "is_healthy": False,
            }
        if not self.analyzer:
            return {
                "status": "degraded",
                "message": "Trace analyzer unavailable; unable to evaluate trace health",
                "trace_id": trace_id,
                "is_healthy": False,
                "is_quarantined": False,
            }

        is_healthy = self.analyzer.record_call(trace_id)
        return {
            "status": "success",
            "trace_id": trace_id,
            "is_healthy": is_healthy,
            "is_quarantined": self.analyzer.is_quarantined(trace_id),
        }

    def _handle_status(self, params: dict[str, Any]) -> dict[str, Any]:
        """[RFC-004] 获取免疫系统整体状态。"""
        q_count = 0
        if self.analyzer:
            q_count = len(self.analyzer._quarantined)

        return {
            "status": "healthy" if q_count == 0 else "degraded",
            "quarantined_count": q_count,
            "safe_mode": self._safe_mode_active,
        }

    def _handle_quarantine(self, params: dict[str, Any]) -> dict[str, Any]:
        """手动隔离 Trace。"""
        trace_id = params.get("trace_id")
        reason = params.get("reason", "Manual trigger via URI")
        if self.quarantine_trace(trace_id, reason):
            return {"status": "success", "message": f"Trace {trace_id} quarantined."}
        return {
            "status": "error",
            "message": "Failed to quarantine trace (analyzer unavailable or missing ID)",
        }

    def quarantine_trace(self, trace_id: str | None, reason: str = "Anomaly detected") -> bool:
        """[RFC-004] 隔离特定的 Trace ID。"""
        if trace_id and self.analyzer:
            self.analyzer.quarantine(trace_id, reason)
            return True
        return False

    def block_source(self, source_id: str) -> None:
        """[RFC-004] 阻止特定威胁源。"""
        _log.warning("[ImmunityGuard] Blocking threat source: %s", source_id)
        if self.analyzer:
            self.analyzer.quarantine(source_id, reason="Blocked threat source")

    # ------------------------------------------------------------------
    # Permission checking (RBAC + sacred paths)
    # ------------------------------------------------------------------

    def check_permission(
        self, subject: object, action: str, resource: str, *, fast_track: bool = False
    ) -> bool:
        """Check if an agent is permitted to perform an operation on a resource.

        Evaluates RBAC rules, sacred paths, and threat level in sequence.

        Args:
            subject:     Agent identifier (e.g. worker_id, user principal).
            action:     Operation being requested (e.g. "write", "crystallize").
            resource:    Target resource path or URI.
            fast_track:  When True, sacred-path violations are logged but not
                         blocked, and Safe-Mode restrictions are waived. Use
                         this for high-confidence, low-risk operations (e.g.
                         crystallization with Ω ≥ 0.90).

        **Fail-closed semantics**: any error during RBAC evaluation — including
        missing role definitions, DB failures, and unexpected exceptions — causes
        the method to return ``False``.
        """
        # ── Safe-Mode guard: only @Prime may act under TL5 ──────────────────
        if ImmunityGuard._safe_mode_active and subject != "@Prime" and not fast_track:
            _log.warning("⛔ [D-Immunity] Safe Mode: blocking %s %s %s", subject, action, resource)
            return False

        # ── Sacred-path write-protect ─────────────────────────────────────
        if action in ("write", "execute", "delete", "modify", "crystallize"):
            for sacred in SACRED_PATHS:
                if sacred in resource:
                    try:
                        self.log_threat(
                            str(subject),
                            "SACRED_PATH_WRITE",
                            (resource,),
                            threat_level=3,
                        )
                    except (sqlite3.Error, OSError, RuntimeError, AttributeError):
                        pass
                    # Fast-track: log but do not block
                    if not fast_track:
                        return False

        # ── RBAC evaluation ───────────────────────────────────────────────
        try:
            permissions = self._get_cached_permission(subject)
            if permissions is None:
                return False

            if hasattr(permissions, "allowed_operations"):
                return action in permissions.allowed_operations
            return False

        except SystemError:
            raise
        except (AttributeError, KeyError, ValueError):
            return False

    def _get_cached_permission(self, subject: object) -> _PermissionSetLike | None:
        """Load role permissions for *subject* via RoleManager, with 300-second TTL cache."""
        cache_key = str(subject)
        if not hasattr(self, "_rbac_cache"):
            self._rbac_cache: dict[str, tuple[_PermissionSetLike, float]] = {}

        if cache_key in self._rbac_cache:
            cached_perms, expire_at = self._rbac_cache[cache_key]
            if time.time() < expire_at:
                return cached_perms
            del self._rbac_cache[cache_key]

        try:
            _project_root = os.environ.get(
                "BOS_ROOT",
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
            )

            from organs.D_Memory.organs.role_manager import RoleManager

            db_path = os.path.join(_project_root, "organs", "D-Memory", "data", "roles.db")
            role_manager = RoleManager(db_path=db_path)
            role_profile = role_manager.get_role(cache_key)
            if role_profile:
                self._rbac_cache[cache_key] = (role_profile.permissions, time.time() + 300)
                return role_profile.permissions
        except ImportError as e:
            _log.warning("⚠️ [D-Immunity] RoleManager not available for RBAC check: %s", e)
        except sqlite3.OperationalError as e:
            _log.warning("⚠️ [D-Immunity] Recoverable DB error during RBAC check: %s", e)
        except SystemError as e:
            _log.error("⛔ [D-Immunity] Fatal SystemError during RBAC check: %s", e)
            raise
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            _log.error("⛔ [D-Immunity] Error during RBAC check (fail-closed): %s", e)
            try:
                self.log_threat(
                    cache_key,
                    f"RBAC_ERROR:{type(e).__name__}",
                    (str(e),),
                    threat_level=3,
                )
            except (sqlite3.Error, OSError, RuntimeError, AttributeError):
                pass
        return None

    # ------------------------------------------------------------------
    # Database connection & schema
    # ------------------------------------------------------------------

    def _get_connection(self) -> AbstractContextManager[sqlite3.Connection]:
        """Return a managed SQLite connection for a single operation."""
        should_init = not os.path.exists(self.db_path) or os.path.getsize(self.db_path) == 0

        if not should_init and self.db_path != ":memory:":
            try:
                _probe = sqlite3.connect(self.db_path, timeout=5)
                _result = _probe.execute("PRAGMA integrity_check;").fetchone()
                _probe.close()
                if _result is None or _result[0] != "ok":
                    os.replace(self.db_path, self.db_path + ".corrupted.bak")
                    should_init = True
            except sqlite3.DatabaseError:
                try:
                    os.replace(self.db_path, self.db_path + ".corrupted.bak")
                except OSError as e:
                    _log.warning("corrupted db backup failed: %s", e)
                should_init = True

        conn = sqlite3.connect(self.db_path, timeout=30, check_same_thread=False)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass
        conn.isolation_level = None
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row

        if should_init:
            self._init_tables(conn)

        return managed_connection(conn)

    def _init_tables(self, conn: sqlite3.Connection) -> None:
        """Initialize DB tables."""
        conn.execute(
            """
        CREATE TABLE IF NOT EXISTS audit_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   REAL    NOT NULL DEFAULT (unixepoch('now', 'subsec')),
            agent_id    TEXT    NOT NULL,
            event       TEXT    NOT NULL,
            args        TEXT,
            threat_level INTEGER NOT NULL,
            action_taken TEXT
        );"""
        )
        conn.execute(
            """
        CREATE TABLE IF NOT EXISTS repair_tokens (
            token_id    TEXT PRIMARY KEY,
            agent_id    TEXT NOT NULL,
            target_path TEXT NOT NULL,
            issued_at   REAL NOT NULL,
            expires_at  REAL NOT NULL,
            revoked     INTEGER NOT NULL DEFAULT 0
        );"""
        )
        conn.execute(
            """
        CREATE TABLE IF NOT EXISTS quarantine_registry (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            original_path TEXT NOT NULL,
            quarantine_id TEXT NOT NULL,
            reason        TEXT NOT NULL,
            timestamp     REAL NOT NULL DEFAULT (unixepoch('now', 'subsec'))
        );"""
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_agent ON audit_logs(agent_id);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_threat ON audit_logs(threat_level);")
        conn.commit()

    def initialize(self) -> None:
        """初始化审计日志数据库。"""
        with self._get_connection():
            pass

    # ------------------------------------------------------------------
    # Whitelist DB helpers
    # ------------------------------------------------------------------

    @classmethod
    def _initialize_whitelist_db(cls) -> None:
        """Seed the whitelist DB with ``_DEFAULT_WHITELIST`` if the file is absent."""
        db_path = os.environ.get("BOS_DATA_DIR", os.path.expanduser("~/.bos/data"))
        os.makedirs(db_path, exist_ok=True)
        db_file = os.path.join(db_path, "whitelist.db")
        _log.info("[D-Immunity] Seeding whitelist DB at %s", db_file)
        with managed_connection(sqlite3.connect(db_file)) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS agent_whitelist (
                    agent_id      TEXT PRIMARY KEY,
                    allowed_calls TEXT NOT NULL
                )"""
            )
            for agent_id, calls in _DEFAULT_WHITELIST.items():
                conn.execute(
                    "INSERT OR IGNORE INTO agent_whitelist (agent_id, allowed_calls) VALUES (?, ?)",
                    (agent_id, ",".join(calls)),
                )
            conn.commit()
        _log.info("[D-Immunity] Whitelist DB seeded with %d entries", len(_DEFAULT_WHITELIST))

    def _load_whitelist_from_db(self) -> dict[str, list[str]]:
        """Load whitelist from ``{BOS_DATA_DIR}/whitelist.db`` if it exists."""
        global WHITELIST  # noqa: PLW0603
        db_file = _WHITELIST_DB
        if not os.path.exists(db_file):
            _log.debug(
                "[D-Immunity] Whitelist DB not found at %s — using hardcoded defaults", db_file
            )
            WHITELIST = dict(_DEFAULT_WHITELIST)
            return dict(_DEFAULT_WHITELIST)
        try:
            with managed_connection(sqlite3.connect(db_file)) as conn:
                rows = conn.execute(
                    "SELECT agent_id, allowed_calls FROM agent_whitelist"
                ).fetchall()
            loaded: dict[str, list[str]] = {
                row[0]: [c.strip() for c in row[1].split(",") if c.strip()] for row in rows
            }
            if not loaded:
                _log.warning("[D-Immunity] Whitelist DB is empty — falling back to defaults")
                loaded = dict(_DEFAULT_WHITELIST)
            else:
                _log.info("[D-Immunity] Loaded whitelist from DB: %d agents", len(loaded))
            WHITELIST = loaded
            return loaded
        except sqlite3.Error as exc:
            _log.error(
                "[D-Immunity] Failed to read whitelist DB (%s): %s — using defaults", db_file, exc
            )
            WHITELIST = dict(_DEFAULT_WHITELIST)
            return dict(_DEFAULT_WHITELIST)

    # ------------------------------------------------------------------
    # Safe mode persistence helpers
    # ------------------------------------------------------------------

    def _restore_safe_mode_from_db(self) -> None:
        """Restore Safe Mode state from ``{BOS_DATA_DIR}/safe_mode.db`` on startup."""
        if not os.path.exists(_SAFE_MODE_DB):
            return
        try:
            with managed_connection(sqlite3.connect(_SAFE_MODE_DB)) as conn:
                row = conn.execute(
                    "SELECT active, reason FROM safe_mode_state WHERE active = 1 LIMIT 1"
                ).fetchone()
            if row and row[0]:
                reason = row[1] or "restored from persistent state"
                ImmunityGuard._safe_mode_active = True
                ImmunityGuard._current_system_tl = 5
                _log.warning("🚨 [D-Immunity] Safe Mode RESTORED from DB (reason: %s)", reason)
        except sqlite3.Error as exc:
            _log.warning("[D-Immunity] Could not read safe_mode.db: %s", exc)

    def _persist_safe_mode(self, active: bool, reason: str = "") -> None:
        """Write Safe Mode activation state to ``{BOS_DATA_DIR}/safe_mode.db``."""
        try:
            os.makedirs(BOS_DATA_DIR, exist_ok=True)
            with managed_connection(sqlite3.connect(_SAFE_MODE_DB)) as conn:
                conn.execute(
                    """CREATE TABLE IF NOT EXISTS safe_mode_state (
                        active       INTEGER NOT NULL,
                        triggered_at TEXT,
                        reason       TEXT
                    )"""
                )
                conn.execute("DELETE FROM safe_mode_state")
                if active:
                    conn.execute(
                        "INSERT INTO safe_mode_state (active, triggered_at, reason) VALUES (?, ?, ?)",
                        (1, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), reason),
                    )
                conn.commit()
            _log.debug("[D-Immunity] Safe Mode state persisted (active=%s)", active)
        except (sqlite3.Error, OSError) as exc:
            _log.error("[D-Immunity] Failed to persist Safe Mode state: %s", exc)

    def clear_safe_mode(self) -> None:
        """Clear Safe Mode both in-memory and in the persistent DB."""
        ImmunityGuard._safe_mode_active = False
        ImmunityGuard._current_system_tl = 0
        self._persist_safe_mode(active=False)
        _log.info("✅ [D-Immunity] Safe Mode cleared via clear_safe_mode()")

    # ------------------------------------------------------------------
    # Whitelist check
    # ------------------------------------------------------------------

    @staticmethod
    def _check_whitelist(agent_id: str, event: str) -> bool:
        """Return ``True`` if *agent_id* is whitelisted for *event*."""
        return agent_id in WHITELIST and event in WHITELIST[agent_id]
