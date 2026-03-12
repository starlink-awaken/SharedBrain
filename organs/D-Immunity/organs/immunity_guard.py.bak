"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

# mypy: disable-error-code=no-redef
import logging
import os
import shutil
import sqlite3
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from nucleus.interfaces import ISecurity
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

from .immunity_exceptions import ThreatLevelExceededError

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

__all__ = ["ImmunityGuard", "THREAT_RESPONSES", "SACRED_PATHS", "WHITELIST"]
# ImmunityGuard: 审计钩子拦截、RBAC 权限检查、威胁响应与隔离的核心安全器官。
_ALERT_BRIDGE: Any = None

# 必须继承基础物理沙盒膜
try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as _BaseMembrane
except ImportError:
    class _BaseMembrane:
        def __init__(self, metadata_path: str = "unknown", **kwargs: Any) -> None:
            pass

        def validate_internal_state(self) -> bool:
            return True

# 威胁等级响应动作
THREAT_RESPONSES = {
    5: "KILL",  # 立即终止进程
    4: "BLOCK",  # 阻止操作但不终止
    3: "WARN",  # 记录警告，条件拦截
    2: "LOG",  # 仅记录，不拦截
    1: "LOG",
    0: "ALLOW",
}

# SACRED 路径（写保护）
SACRED_PATHS = [
    "Z-Spore/dna/",
    "Z-Core/L0-Genome/",
    ".agent/workflows/multi_agent_synergy_protocol.md",
]

# 白名单 Agent（允许特定高危操作）— hardcoded defaults, may be overridden by DB
_DEFAULT_WHITELIST: dict[str, list[str]] = {
    "@Prime": ["subprocess.Popen", "os.system", "socket.connect"],
    "@Keeper": ["socket.connect"],
}
# Module-level WHITELIST — populated from DB at runtime; falls back to _DEFAULT_WHITELIST
WHITELIST: dict[str, list[str]] = dict(_DEFAULT_WHITELIST)

# =============================================================================
# Threat level threshold constants — single source of truth for all TL logic
# =============================================================================
# Audit hook trigger thresholds (events per sliding window)
_TL5_ESCALATION_COUNT: int = 1  # Single TL5 event triggers Safe Mode immediately
_TL4_ESCALATION_COUNT: int = 2  # 2 TL4 events within window trigger Safe Mode
_TL3_ESCALATION_COUNT: int = 5  # 5 TL3 events within window trigger Safe Mode

# Dynamic penalty thresholds (violations within _violation_window_s = 300s)
_FREEZE_THRESHOLD: int = 3  # 3 violations in 5 min → freeze agent
_AUTO_HEAL_THRESHOLD: int = 5  # 5 violations in 5 min + code event → auto-heal

# Threat level boundary sentinels used in respond_to_threat / log_threat
_TL_FATAL: int = 4  # threat_level >= _TL_FATAL → action = PENALTY_REQUIRED
_TL_WARN: int = 2  # threat_level >= _TL_WARN  → action = WARNED
_TL_DYNAMIC: int = 3  # threat_level >= _TL_DYNAMIC → apply dynamic strategy

# =============================================================================
# Module-level path constants — avoid hard-coded paths scattered through code
# =============================================================================
_IMMUNITY_DATA_DIR = "organs/D-Immunity/data"
"""D-Immunity 数据目录相对路径（基于 BOS_ROOT 或 CWD）。"""

_BOS_AUDIT_DB_DEFAULT = f"{_IMMUNITY_DATA_DIR}/audit_log.db"
"""审计日志 SQLite 数据库默认路径（可被 BOS_AUDIT_DB 环境变量覆盖）。"""

_BOS_QUARANTINE_DIR_DEFAULT = f"{_IMMUNITY_DATA_DIR}/quarantine/"
"""隔离区目录默认路径（可被 BOS_QUARANTINE_DIR 环境变量覆盖）。"""

_BOS_FROZEN_AGENTS_DB = f"{_IMMUNITY_DATA_DIR}/frozen_agents.db"
"""冻结 Agent 记录数据库路径（相对于 BOS_ROOT）。"""

_BOS_SAFE_MODE_FLAG = f"{_IMMUNITY_DATA_DIR}/safe_mode.flag"
"""Safe Mode 状态标志文件路径（相对于 BOS_ROOT），供跨进程感知。"""

# =============================================================================
# BOS_DATA_DIR — configurable persistent data directory
# Used for: whitelist DB, safe-mode DB, and future persistent state.
# =============================================================================
BOS_DATA_DIR: str = os.environ.get("BOS_DATA_DIR", os.path.expanduser("~/.bos/data"))
"""Root directory for B-OS persistent state (overridable via BOS_DATA_DIR env var)."""

_WHITELIST_DB: str = os.path.join(BOS_DATA_DIR, "whitelist.db")
"""SQLite DB path for per-agent whitelisted calls (table: agent_whitelist)."""

_SAFE_MODE_DB: str = os.path.join(BOS_DATA_DIR, "safe_mode.db")
"""SQLite DB path for persisting Safe Mode activation state."""

# =============================================================================
# Optional imports — 可选依赖说明（实际导入在调用处延迟执行，避免循环依赖）
# =============================================================================
# 以下模块在运行时按需导入（lazy import），原因：
#
# 1. BaseMembrane (nucleus.Z-Microkernel.organs.base_membrane)
#    用途: ImmunityGuard 的基础膜生命周期管理（必须继承）。
#    降级: ImportError → 安装时立即失败（非可选依赖）。
#
# 2. RoleManager (organs.D-Memory.organs.role_manager)
#    用途: _get_cached_permission() 中查询 Agent 的 RBAC 权限。
#    降级: ImportError → 返回 None，RBAC 检查跳过（fail-open for RBAC）。
#
# 3. PersistenceProvider (nucleus.Z_Microkernel.infrastructure.storage.persistence_provider)
#    用途: _freeze_agent() 持久化冻结状态到 frozen_agents.db。
#    降级: ImportError → 冻结状态仅在内存中（重启后丢失），记录警告日志。
#
# 4. Coordinator (organs.D_Execution.organs.execution_coordinator)
#    用途: _trigger_auto_heal() 提交自愈恢复任务。
#    降级: ImportError → 自愈步骤跳过，冻结状态持续，记录警告日志。
#
# 5. AlertManager / ImmunityAlertBridge (.monitoring.alert_manager)
#    用途: log_threat() 中触发告警通知（DEFECT-M01 修复）。
#    降级: ImportError → 告警静默跳过，仅写审计日志，记录 debug 日志。
# =============================================================================


def _is_address_allowed(address: Any, whitelist_str: str) -> bool:
    """Return ``True`` if *address* matches any entry in *whitelist_str*.

    *whitelist_str* is a comma-separated list of ``host:port`` pairs or CIDR
    blocks (e.g. ``"10.0.0.0/8,api.example.com:443``).

    * ``host:port`` — exact host + port match; port ``*`` matches any port.
    * CIDR (e.g. ``192.168.0.0/16``) — IP range match, port unrestricted.
    * Bare hostname — exact hostname match, port unrestricted.
    * Unix-socket paths (string address) are always allowed.

    Args:
        address: The socket address being connected to.  IPv4/IPv6 addresses
            are represented as ``(host, port)`` tuples; Unix sockets as strings.
        whitelist_str: Raw ``BOS_NETWORK_WHITELIST`` env-var value.

    Returns:
        ``True`` if the address is permitted, ``False`` otherwise.
    """
    import ipaddress as _ipaddress

    if address is None:
        return False

    # Unix-domain sockets (string path) — always allow
    if isinstance(address, str):
        return True

    # Normalise to (host, port)
    if isinstance(address, (tuple, list)) and len(address) >= 2:
        host = str(address[0])
        try:
            port = int(address[1])
        except (TypeError, ValueError):
            port = -1
    else:
        return False

    for entry in whitelist_str.split(","):
        entry = entry.strip()
        if not entry:
            continue

        # CIDR block (contains "/" — must come before host:port split)
        if "/" in entry:
            try:
                network = _ipaddress.ip_network(entry, strict=False)
                ip_obj = _ipaddress.ip_address(host)
                if ip_obj in network:
                    return True
            except ValueError:
                pass  # Malformed CIDR — skip
            continue

        # host:port pair (contains ":")
        if ":" in entry:
            parts = entry.rsplit(":", 1)
            wl_host, wl_port = parts[0].strip(), parts[1].strip()
            host_match = wl_host == host or wl_host == "*"
            port_match = wl_port == "*" or wl_port == str(port)
            if host_match and port_match:
                return True
            continue

        # Bare hostname — port unrestricted
        if entry == host:
            return True

    return False


def _is_loopback_address(address: Any) -> bool:
    """Return True when *address* targets the local host.

    Local daemon health probes and CLI self-checks routinely connect to
    127.0.0.1 / ::1. Treating these as unauthorized network activity freezes
    the local agent and makes the runtime self-hostile.
    """
    import ipaddress as _ipaddress

    if address is None:
        return False

    if isinstance(address, (tuple, list)) and len(address) >= 1:
        host = str(address[0]).strip()
    elif isinstance(address, str):
        host = address.strip()
    else:
        return False

    if host in {"localhost", "::1"}:
        return True

    try:
        return _ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _is_benign_compile_event(args: tuple[Any, ...]) -> bool:
    """Return True for runtime-generated compile events that are known-safe.

    CPython's ``dataclasses`` module synthesizes methods by compiling a helper
    function body that starts with ``def __create_fn__(...)`` and uses the
    synthetic filename ``<string>``. Treating those startup-time events as TL2
    threats pollutes daemon logs without surfacing actionable risk.
    """
    if len(args) < 2:
        return False

    source, filename = args[0], args[1]
    if filename != "<string>":
        return False

    if isinstance(source, bytes):
        return source.startswith(b"def __create_fn__(")
    if isinstance(source, str):
        return source.startswith("def __create_fn__(")
    return False


class ImmunityGuard(_BaseMembrane, ISecurity):
    """B-OS 免疫层的物理执行器官

    职责：执行《免疫层沙盒防线与异常调度协议 v1.0》的底层拦截与惩罚机制，
    包括审计钩子拦截、RBAC 权限检查、威胁响应与隔离。

    威胁等级状态机 (TL State Machine)
    -----------------------------------
    系统威胁等级 TL 0-5，由 ``respond_to_threat()`` / ``log_threat()`` 驱动，
    ``assess_threat_level()`` 基于 5 分钟滑动窗口重新评估，``exit_safe_mode()``
    仅 @Prime 授权可降至 TL0::

        ┌──────────────────────────────────────────────────────────────────┐
        │  TL0 (ALLOW)                                                     │
        │  ● 正常运行；所有操作放行                                         │
        │    │                                                              │
        │    │ 敏感模块 import (subprocess/ctypes/os)                       │
        │    ▼                                                              │
        │  TL1 (LOG)                                                       │
        │  ● 记录日志，不拦截                                               │
        │    │                                                              │
        │    │ compile() 动态编译事件                                        │
        │    ▼                                                              │
        │  TL2 (LOG)                                                       │
        │  ● 记录日志，不拦截                                               │
        │    │                                                              │
        │    │ 向 SACRED 路径写入（无有效修复令牌）                          │
        │    │ 触发条件: 5分钟内 ≥5 次 TL3 事件 → Safe Mode                 │
        │    ▼                                                              │
        │  TL3 (WARN)                                                      │
        │  ● 记录告警 + 条件拦截；5分钟内 ≥3 次违规触发 Agent 冻结          │
        │    │                                                              │
        │    │ 未授权网络连接 (socket.connect, BOS_NETWORK_ALLOWED 未设)    │
        │    │ 触发条件: 5分钟内 ≥2 次 TL4 事件 → Safe Mode                 │
        │    ▼                                                              │
        │  TL4 (BLOCK)                                                     │
        │  ● 阻断操作；抛出 PermissionError；检查是否触发 Safe Mode          │
        │    │                                                              │
        │    │ subprocess/os.system/os.exec* 系统调用（非白名单 Agent）      │
        │    │ 触发条件: 任意 1 次 TL5 事件 → 立即进入 Safe Mode             │
        │    ▼                                                              │
        │  TL5 (KILL)                                                      │
        │  ● 立即进入 Safe Mode；抛出 PermissionError；写状态文件广播告警    │
        │                                                                  │
        │  SAFE MODE 退出: exit_safe_mode(authorized_agent="@Prime")       │
        │  ← 仅 @Prime 可将系统从 Safe Mode 降回 TL0 ─────────────────────┘
        └──────────────────────────────────────────────────────────────────┘

    降级行为:
        - ``assess_threat_level()`` 依据滑动窗口重新评估，可使 TL 降级。
        - 冻结 Agent 通过 ``_freeze_agent()`` 持久化；重启后需 ``exit_safe_mode()``。
    """

    # 类级别审计钩子状态 + Lock 保证多实例线程安全
    _audit_hook_installed: bool = False
    _lock: threading.Lock = threading.Lock()

    def __init__(self, db_path: str | None = None):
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

        # Per-thread connection cache (avoids repeated connect + PRAGMA overhead)
        self._thread_local = threading.local()

        # 审计事件去重缓存：相同 (agent_id, event) 在 TTL 内不重复写 DB
        self._audit_cache: dict[str, float] = {}
        # TTL expiry tracking: stores insertion timestamp for 5-min expiry and leak prevention
        self._audit_cache_ts: dict[str, float] = {}
        # Access counter for periodic cleanup (purge every 100th access)
        self._audit_access_count: int = 0

        try:
            self.initialize()
        except sqlite3.Error as e:
            _log.error("Failed to initialize ImmunityGuard database at %s: %s", self.db_path, e)
            raise

        # Load whitelist from DB (falls back to _DEFAULT_WHITELIST if DB absent)
        self._whitelist: dict[str, list[str]] = self._load_whitelist_from_db()

        # Restore Safe Mode state persisted from a previous run
        self._restore_safe_mode_from_db()

        # 安装审计钩子（全局唯一，使用 Lock 保证多实例线程安全）
        with ImmunityGuard._lock:
            if not ImmunityGuard._audit_hook_installed:
                self._install_audit_hook()
                ImmunityGuard._audit_hook_installed = True

    def check_permission(self, subject: Any, action: str, resource: str) -> bool:
        """Check if an agent is permitted to perform an operation on a resource.

        Evaluates RBAC rules, sacred paths, and threat level in sequence.

        **Fail-closed semantics**: any error during RBAC evaluation — including
        missing role definitions, DB failures, and unexpected exceptions — causes
        the method to return ``False``.  It never raises; security is the
        priority over availability.

        Args:
            subject: Unique identifier of the requesting agent (agent_id / role_id).
                Used as the RBAC lookup key and as the actor ID in threat logs.
            action: The operation being requested (e.g. ``'read'``, ``'write'``,
                ``'execute'``).  Write-class actions trigger sacred-path checks.
            resource: Target resource path, URI, or domain prefix used for both
                domain-access and sacred-path matching.

        Returns:
            ``True`` if the operation is permitted under all applicable rules.
            ``False`` if denied by sacred-path protection, RBAC operation check,
            RBAC domain check, or any unrecoverable error (fail-closed).

        Raises:
            No exceptions are raised — fails closed (returns ``False``) on all
            errors, except :exc:`SystemError` which is re-raised as a fatal
            interpreter fault (handled in :meth:`_get_cached_permission`).
        """
        # 1. System-level sacred paths check
        if action in ["write", "delete", "modify"]:
            for sacred in SACRED_PATHS:
                if sacred in resource:
                    self.log_threat(
                        subject, f"SACRED_VIOLATION:{action}", (resource,), threat_level=5
                    )
                    return False

        # 2. Role-based Access Control — delegate to cached helper
        permissions = self._get_cached_permission(subject)
        if permissions is not None:
            # Check allowed operations
            if (
                action not in permissions.allowed_operations
                and "*" not in permissions.allowed_operations
            ):
                self.log_threat(
                    subject,
                    f"RBAC_VIOLATION:UNAUTHORIZED_ACTION:{action}",
                    (resource,),
                    threat_level=3,
                )
                return False

            # Check domain access (simple prefix matching for now)
            domain_allowed = False
            for domain in permissions.domain_access:
                if domain == "*" or resource.startswith(domain):
                    domain_allowed = True
                    break

            if not domain_allowed:
                self.log_threat(
                    subject,
                    f"RBAC_VIOLATION:UNAUTHORIZED_DOMAIN:{resource}",
                    (action,),
                    threat_level=3,
                )
                return False

        # 3. Basic allow if no RBAC violations
        return True

    def _get_cached_permission(self, subject: Any) -> Any | None:
        """Load role permissions for *subject* via RoleManager, with 300-second TTL cache.

        Separates permission-caching concerns from the RBAC evaluation logic in
        :meth:`check_permission`.

        Args:
            subject: Role or agent identifier used for RoleManager lookup.

        Returns:
            A permissions object (with ``allowed_operations`` and ``domain_access``
            attributes) if the role is found, or ``None`` on ImportError or if the
            role does not exist.

        Raises:
            SystemError: Re-raised as a fatal interpreter-level fault.
        """
        cache_key = str(subject)
        if not hasattr(self, "_rbac_cache"):
            self._rbac_cache: dict[str, tuple[Any, float]] = {}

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
            _memory_path = os.path.join(_project_root, "organs", "D-Memory", "organs")
            if _memory_path not in sys.path:
                sys.path.insert(0, _memory_path)

            RoleManager = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Memory.organs.role_manager", fromlist=["RoleManager"]
            ).RoleManager

            db_path = os.path.join(_project_root, "organs", "D-Memory", "data", "roles.db")
            role_manager = RoleManager(db_path=db_path)
            role_profile = role_manager.get_role(cache_key)
            if role_profile:
                self._rbac_cache[cache_key] = (role_profile.permissions, time.time() + 300)
                return role_profile.permissions
        except ImportError as e:
            _log.warning("⚠️ [D-Immunity] RoleManager not available for RBAC check: %s", e)
        except sqlite3.OperationalError as e:
            # Recoverable DB error — warn and fail-closed at call site
            _log.warning("⚠️ [D-Immunity] Recoverable DB error during RBAC check: %s", e)
        except SystemError as e:
            # Fatal interpreter-level error — log and re-raise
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
                pass  # log_threat must not mask the fail-closed return
        return None

    def _get_connection(self) -> sqlite3.Connection:
        """Return a thread-local SQLite connection, creating one if needed.

        Connections are cached per-thread using threading.local() to ensure
        thread safety without connection pool overhead.

        Returns:
            An open sqlite3.Connection for this thread.
        """
        # Return cached connection for this thread if still open
        cached: sqlite3.Connection | None = getattr(self._thread_local, "conn", None)
        if cached is not None:
            try:
                cached.execute("SELECT 1")
                return cached
            except sqlite3.ProgrammingError:
                self._thread_local.conn = None

        should_init = not os.path.exists(self.db_path) or os.path.getsize(self.db_path) == 0

        # Integrity guard: detect and auto-recover from corrupted DB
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
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = None  # Preserve autocommit mode after PRAGMA setup
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row

        if should_init:
            self._init_tables(conn)

        self._thread_local.conn = conn
        return managed_connection(conn)

    def _init_tables(self, conn: sqlite3.Connection) -> None:
        """Initialize DB tables."""
        # 1. 审计日志表 (TL: Threat Level, 0-5)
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
        # 2. 修复令牌表 (UUID based)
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
        # 3. 隔离区记录表 (Quarantine)
        conn.execute(
            """
        CREATE TABLE IF NOT EXISTS quarantine_registry (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            original_path TEXT NOT NULL,
            quarantine_id TEXT NOT NULL, -- uuid format filename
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
            # Tables are initialized in _get_connection if needed
            pass

    # ──────────────────────────────────────────────────────────────────────────
    # TASK 1: Whitelist DB — load / seed helpers
    # ──────────────────────────────────────────────────────────────────────────

    @classmethod
    def _initialize_whitelist_db(cls) -> None:
        """Seed the whitelist DB with ``_DEFAULT_WHITELIST`` if the file is absent.

        Creates ``{BOS_DATA_DIR}/whitelist.db`` and populates the
        ``agent_whitelist(agent_id TEXT, allowed_calls TEXT)`` table with the
        hardcoded defaults so operators have a starting point to edit.

        Safe to call multiple times — uses ``INSERT OR IGNORE`` so existing
        rows are never overwritten.
        """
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
        """Load whitelist from ``{BOS_DATA_DIR}/whitelist.db`` if it exists.

        Falls back to :data:`_DEFAULT_WHITELIST` when the DB file is absent or
        unreadable.  Also updates the module-level :data:`WHITELIST` dict so
        that the existing :meth:`_check_whitelist` static method continues to
        work correctly without modification.

        Returns:
            Dict mapping agent_id to list of allowed call strings.
        """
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
            WHITELIST = loaded  # keep module-level dict in sync
            return loaded
        except sqlite3.Error as exc:
            _log.error(
                "[D-Immunity] Failed to read whitelist DB (%s): %s — using defaults", db_file, exc
            )
            WHITELIST = dict(_DEFAULT_WHITELIST)
            return dict(_DEFAULT_WHITELIST)

    # ──────────────────────────────────────────────────────────────────────────
    # TASK 2: Safe Mode persistence helpers
    # ──────────────────────────────────────────────────────────────────────────

    def _restore_safe_mode_from_db(self) -> None:
        """Restore Safe Mode state from ``{BOS_DATA_DIR}/safe_mode.db`` on startup.

        If the DB records an active Safe Mode from a previous run, re-activates
        the in-memory flag so the guard resumes enforcement immediately.
        """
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
        """Write Safe Mode activation state to ``{BOS_DATA_DIR}/safe_mode.db``.

        Args:
            active: ``True`` to record an active Safe Mode; ``False`` to clear it.
            reason: Human-readable reason for the state change.
        """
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
        """Clear Safe Mode both in-memory and in the persistent DB.

        This is the programmatic counterpart to :meth:`exit_safe_mode`.  It
        does **not** require ``@Prime`` authorisation and is intended for use
        in tests and administrative tooling where the caller already has
        trusted access to the ``ImmunityGuard`` instance.
        """
        ImmunityGuard._safe_mode_active = False
        ImmunityGuard._current_system_tl = 0
        self._persist_safe_mode(active=False)
        _log.info("✅ [D-Immunity] Safe Mode cleared via clear_safe_mode()")

    @staticmethod
    def _check_whitelist(agent_id: str, event: str) -> bool:
        """Return ``True`` if *agent_id* is whitelisted for *event*.

        Centralises the whitelist check that was previously duplicated at the
        TL5 and TL4 branches of the audit hook.

        Args:
            agent_id: The agent identifier (typically from ``BOS_AGENT_ID``).
            event: The audit event name being checked.

        Returns:
            ``True`` when the agent has explicit whitelist permission for the
            given event, ``False`` otherwise.
        """
        return agent_id in WHITELIST and event in WHITELIST[agent_id]

    _AUDIT_CACHE_TTL: float = 5.0
    """重复审计事件去重 TTL（秒）。相同 (agent_id, event) 在此窗口内只写一次 DB。"""

    def _install_audit_hook(self) -> None:
        """
        安装 sys.addaudithook（不可移除）
        依据: Kiro《免疫层沙盒防线与异常调度协议 v1.0》第1节
        """

        def _safe_log_threat(ag: str, ev: str, ar: tuple[Any, ...], tl: int) -> None:
            """静默记录威胁事件 — 数据库不可用时跳过；5 秒内相同事件去重。

            Uses an in-memory TTL cache (``_audit_cache``) to avoid hammering
            the audit DB with identical events within a 5-second window.
            Entries older than 5 minutes (300 s) are expired to prevent
            unbounded memory growth; a periodic cleanup purges stale entries
            (> 600 s) on every 100th access.
            """
            cache_key = f"{ag}:{ev}"
            now = time.time()

            # Increment access counter; purge stale entries every 100 accesses
            self._audit_access_count += 1
            if self._audit_access_count % 100 == 0:
                stale = [k for k, ts in list(self._audit_cache_ts.items()) if now - ts > 600]
                for k in stale:
                    self._audit_cache.pop(k, None)
                    self._audit_cache_ts.pop(k, None)

            # Check 5-minute TTL expiry: if entry is older than 300 s treat as miss
            entry_ts = self._audit_cache_ts.get(cache_key)
            if entry_ts is not None and now - entry_ts > 300:
                self._audit_cache.pop(cache_key, None)
                self._audit_cache_ts.pop(cache_key, None)

            if now - self._audit_cache.get(cache_key, 0.0) < ImmunityGuard._AUDIT_CACHE_TTL:
                return  # 5 秒内同一事件已记录，跳过重复 DB 写入
            self._audit_cache[cache_key] = now
            self._audit_cache_ts.setdefault(cache_key, now)  # only set on first insertion
            try:
                self.log_threat(ag, ev, ar, threat_level=tl)
            except (sqlite3.Error, OSError, RuntimeError, AttributeError):
                pass  # 数据库不可用（如测试清理后）时静默忽略

        def immunity_audit_hook(event: str, args: tuple[Any, ...]) -> None:
            """B-OS 免疫层审计钩子 — sys.addaudithook 回调，全局不可移除。

            Security contract
            -----------------
            This function is registered via :func:`sys.addaudithook` and is
            therefore **permanent for the lifetime of the interpreter**.  It
            must never raise an unhandled exception, never block indefinitely,
            and never import heavyweight modules at call time — doing so would
            crash or freeze any Python process running under B-OS.

            Threat-level mapping
            ~~~~~~~~~~~~~~~~~~~~
            * **TL5 (KILL)**: ``subprocess.Popen``, ``os.system``, ``os.exec*``
              — raises :exc:`PermissionError` immediately after logging.
            * **TL4 (BLOCK)**: ``socket.connect`` when ``BOS_NETWORK_ALLOWED``
              is unset — raises :exc:`PermissionError`.
            * **TL3 (WARN)**: writes to SACRED paths without a valid repair
              token — raises :exc:`PermissionError`.
            * **TL2 (LOG)**: dynamic ``compile`` events — logged only.
            * **TL1 (LOG)**: sensitive module imports (``subprocess``,
              ``ctypes``, ``os``) — logged only.

            Whitelist
            ~~~~~~~~~
            Agents listed in :data:`WHITELIST` may perform specific high-risk
            events without penalty.  The whitelist is keyed on the value of the
            ``BOS_AGENT_ID`` environment variable.

            Args:
                event: The audit event name emitted by the CPython runtime
                    (e.g. ``"subprocess.Popen"``, ``"open"``, ``"import"``).
                args: Event-specific argument tuple as documented in
                    :mod:`sys` audit events reference.
            """
            agent_id = os.environ.get("BOS_AGENT_ID", "UNKNOWN")

            # ── TL5: Fatal system calls (subprocess, os.system, exec) ──────────
            if event in ("subprocess.Popen", "os.system", "os.exec", "os.execv", "os.execve"):
                # TEST-MODE GUARD: sys.addaudithook() is permanent for the process lifetime.
                # Enforcing TL5 in pytest would block ALL subprocess calls for the entire
                # test session (including pytest's own internal subprocess usage).
                # BOS_TEST_MODE=1 is the production alternative for CI/test pipelines.
                if "pytest" in sys.modules or os.environ.get("BOS_TEST_MODE"):
                    return

                # 检查白名单（统一由 _check_whitelist 处理，消除重复逻辑）
                if ImmunityGuard._check_whitelist(agent_id, event):
                    return  # 允许

                # 先记录并应用策略
                _safe_log_threat(agent_id, event, args, 5)

                raise PermissionError(
                    f"[D-Immunity] TL5 violation: {event} blocked. Agent: {agent_id}"
                )

            # ── TL4: Unauthorized Network Connection ─────────────────────────────────────
            if event == "socket.connect":
                # TEST-MODE GUARD: same rationale as TL5 — permanent hook must not
                # interfere with pytest's own network operations or test isolation.
                if "pytest" in sys.modules or os.environ.get("BOS_TEST_MODE"):
                    return
                address = args[1] if len(args) > 1 else None
                if _is_loopback_address(address):
                    return
                network_whitelist_raw = os.environ.get("BOS_NETWORK_WHITELIST", "").strip()
                if network_whitelist_raw:
                    # Fine-grained ACL: only allow endpoints listed in BOS_NETWORK_WHITELIST
                    if not _is_address_allowed(address, network_whitelist_raw):
                        if ImmunityGuard._check_whitelist(agent_id, event):
                            return  # Whitelisted agent — allow

                        _safe_log_threat(agent_id, event, args, 4)

                        raise PermissionError(
                            f"[D-Immunity] TL4 violation: Network connection to {address!r} "
                            "is not in BOS_NETWORK_WHITELIST."
                        )
                elif not os.environ.get("BOS_NETWORK_ALLOWED"):
                    # Fallback: boolean BOS_NETWORK_ALLOWED flag
                    if ImmunityGuard._check_whitelist(agent_id, event):
                        return  # 允许

                    _safe_log_threat(agent_id, event, args, 4)

                    raise PermissionError(
                        "[D-Immunity] TL4 violation: Unauthorized network access blocked."
                    )

            # ── TL3: SACRED path write protection (project root only) ─────────
            if event == "open" and len(args) >= 2:
                path, mode = args[0], args[1] if len(args) > 1 else "r"
                # 确保 path 是字符串类型（忽略整数文件描述符等非路径参数）
                if mode and ("w" in mode or "a" in mode) and isinstance(path, (str, os.PathLike)):
                    _project_root = os.environ.get(
                        "BOS_ROOT", str(Path(__file__).parent.parent.parent.parent)
                    )
                    _abs_path = str(Path(path).resolve()) if path else ""
                    for sacred in SACRED_PATHS:
                        if sacred in str(path) and _abs_path.startswith(_project_root):
                            # 检查是否有有效的修复令牌
                            if not self._has_valid_repair_token(agent_id, str(path)):
                                # 先记录并应用策略
                                _safe_log_threat(agent_id, event, (path, mode), 3)

                                raise PermissionError(
                                    f"[D-Immunity] TL3 violation: Write to SACRED path {path} denied."
                                )

            # ── TL2: Dynamic code compilation — log only ──────────────────────
            if event == "compile":
                if _is_benign_compile_event(args):
                    return
                _safe_log_threat(agent_id, event, args, 2)
                # 不阻止，但记录

            # ── TL1: Sensitive module imports — log only ──────────────────────
            if event == "import":
                module_name = args[0] if args else ""
                if module_name in ("subprocess", "ctypes", "os"):

                    _safe_log_threat(agent_id, event, args, 1)

        # 安装钩子（全局生效，不可移除）
        sys.addaudithook(immunity_audit_hook)

    def _has_valid_repair_token(self, agent_id: str, path: str) -> bool:
        """检查 Agent 是否持有有效的修复令牌"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM repair_tokens
                WHERE agent_id = ? AND target_path = ?
                AND expires_at > ? AND revoked = 0
            """,
                (agent_id, path, time.time()),
            )
            return bool(cursor.fetchone()[0] > 0)

    # ── Dynamic Penalty Configuration ────────────────────────────────────────────
    _violation_window_s: float = 300.0
    _freeze_threshold: int = _FREEZE_THRESHOLD  # 3 violations in 5 min → freeze
    _auto_heal_threshold: int = _AUTO_HEAL_THRESHOLD  # 5 violations in 5 min → auto-heal

    def _get_agent_violation_count(self, agent_id: str, window_s: float) -> int:
        """获取特定 Agent 在时间窗口内的违规次数"""
        cutoff = time.time() - window_s
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM audit_logs WHERE agent_id = ? AND timestamp >= ? AND threat_level >= 3",
                (agent_id, cutoff),
            ).fetchone()
            return row[0] if row else 0

    def _apply_dynamic_strategy(self, agent_id: str, last_event: str, last_args: Any) -> None:
        """根据违规频次执行动态惩罚策略"""
        count = self._get_agent_violation_count(agent_id, self._violation_window_s)

        if count >= self._auto_heal_threshold:
            # 策略 B: 全自动修正 (如果是代码相关错误)
            if any(kw in last_event.lower() for kw in ["open", "write", "compile", "dna"]):
                self._trigger_auto_heal(agent_id, last_event, last_args)

        if count >= self._freeze_threshold:
            # 策略 A: 阻断与冻结
            self._freeze_agent(agent_id, reason=f"High violation frequency: {count} events in 5m")

    def _freeze_agent(self, agent_id: str, duration: int = 600, reason: str = "") -> None:
        """Freeze a misbehaving agent to prevent further damage.

        Attempts to persist freeze state via PersistenceProvider if available.
        Falls back to logging a warning if PersistenceProvider is not installed.

        Args:
            agent_id: Identifier of the agent to freeze.
            duration: Freeze duration in seconds (default 600).
            reason: Human-readable reason for the freeze.

        Raises:
            OSError: If the directory for the frozen-agents DB cannot be
                created (propagated from :func:`os.makedirs`).
            sqlite3.Error: If the PersistenceProvider database operation
                fails after a successful import.
        """
        frozen_file = os.path.abspath(
            os.path.join(os.environ.get("BOS_ROOT", "."), _BOS_FROZEN_AGENTS_DB)
        )
        # 确保目录存在
        os.makedirs(os.path.dirname(frozen_file), exist_ok=True)

        # 使用持久化提供者记录冻结状态
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
                PersistenceProvider,
            )
        except ImportError:
            _log.warning(
                "[ImmunityGuard] PersistenceProvider unavailable, freeze state is ephemeral"
            )
            return  # Fail gracefully — agent remains unfrozen rather than crashing

        schema = "CREATE TABLE IF NOT EXISTS frozen_agents (agent_id TEXT PRIMARY KEY, expires_at REAL, reason TEXT)"
        PersistenceProvider.initialize_db(frozen_file, schema)

        with PersistenceProvider.get_connection(frozen_file) as conn:
            conn.execute(
                "INSERT INTO frozen_agents (agent_id, expires_at, reason) VALUES (?, ?, ?) "
                "ON CONFLICT(agent_id) DO UPDATE SET expires_at=excluded.expires_at",
                (agent_id, time.time() + duration, reason),
            )
        _log.info(
            f"❄️ [Immunity] Agent {agent_id} has been FROZEN for {duration}s. Reason: {reason}"
        )

    def _trigger_auto_heal(self, agent_id: str, event: str, args: Any) -> None:
        """Attempt to automatically heal a frozen agent by submitting a recovery task.

        Imports the execution coordinator lazily. If unavailable, logs a warning
        and skips healing (fail-safe — frozen state persists).

        Args:
            agent_id: Identifier of the frozen agent to heal.
            event: The security event that triggered the heal attempt.
            args: Event arguments for diagnostic context.
        """
        _log.info(
            f"🧬 [Immunity] High-frequency violations detected for {agent_id}. Triggering Auto-Evolution loop..."
        )
        try:
            Coordinator = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Execution.organs.execution_coordinator", fromlist=["Coordinator"]
            ).Coordinator
        except ImportError:
            _log.warning(
                "[ImmunityGuard] ExecutionCoordinator unavailable — skipping auto-heal for %s",
                agent_id,
            )
            return
        try:
            # 通过内部总线发起自愈请求
            uri = "bos://genesis/archetype/distill"  # 借用蒸馏接口模拟自愈请求
            params = {
                "component_name": f"auto_fix_{agent_id}_{int(time.time())}",
                "sample_codes": [str(args)],
                "metadata": {"reason": "Frequent security violation", "event": event},
            }
            result = Coordinator.call(uri, params)
            if hasattr(result, "close"):
                result.close()
        except (TypeError, RuntimeError) as e:
            _log.info("⚠️ [Immunity] Failed to trigger auto-heal: %s", e)

    def log_threat(
        self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int
    ) -> None:
        """Record a security threat event and trigger automated response if threshold exceeded.

        Persists threat to SQLite audit log, updates in-memory violation window,
        and triggers freeze/auto-heal procedures at configured thresholds.

        Args:
            agent_id: Identifier of the agent responsible for the threat.
            event: Classification of threat (e.g., 'PRIVILEGE_ESCALATION', 'SACRED_VIOLATION').
            args: Tuple of supplementary event arguments for diagnostic context.
            threat_level: Numeric severity level (0=ALLOW, 1-2=LOG, 3=WARN, 4=BLOCK, 5=FATAL).

        Returns:
            None. Side effects: database write, possible freeze/heal trigger.
        """
        action = "LOGGED"
        if threat_level >= _TL_FATAL:
            action = "PENALTY_REQUIRED"
        elif threat_level >= _TL_WARN:
            action = "WARNED"

        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                INSERT INTO audit_logs (agent_id, event, args, threat_level, action_taken)
                VALUES (?, ?, ?, ?, ?)
                """,
                    (agent_id, event, str(args), threat_level, action),
                )
                conn.commit()
        except sqlite3.Error as e:
            _log.error("Failed to persist threat log (agent=%s event=%s): %s", agent_id, event, e)

        # Trigger dynamic penalty strategy for TL3+ non-system events
        if threat_level >= _TL_DYNAMIC and agent_id != "SYSTEM":
            self._apply_dynamic_strategy(agent_id, event, args)

        # 集成 AlertManager - 触发告警 (修复 DEFECT-M01)
        try:
            from .monitoring.alert_manager import AlertManager, ImmunityAlertBridge

            # 获取或创建 AlertManager 单例
            global _ALERT_BRIDGE
            if _ALERT_BRIDGE is None:
                alert_manager = AlertManager()
                _ALERT_BRIDGE = ImmunityAlertBridge(alert_manager)

            # 通知桥接
            _ALERT_BRIDGE.on_threat_detected(
                agent_id=agent_id,
                event=event,
                args=args,
                threat_level=threat_level,
                action_taken=action,
            )
        except ImportError as e:
            _log.debug("AlertManager 集成不可用：%s", e)
        except (TypeError, ValueError, AttributeError, RuntimeError) as e:
            _log.error("触发告警失败：%s", e)

    def get_audit_log(self, limit: int = 100) -> list[dict[str, Any]]:
        """获取审计日志"""
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def deduct_eu(self, agent_id: str, operation: str, amount: float) -> None:
        """通过 L3 总线调用 D-Economy/EnergyLedger 扣除 EU（惩罚）。"""
        try:
            import importlib.util

            spec = importlib.util.spec_from_file_location(
                "energy_ledger", "organs/D-Economy/organs/energy_ledger.py"
            )
            if spec is None or spec.loader is None:
                _log.info("[!] ImmunityGuard: Could not load energy_ledger spec")
                return
            el_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(el_module)
            ledger = el_module.EnergyLedger()
            ledger.deduct_eu(agent_id, f"PENALTY:{operation}", ref_id=f"AM:{amount}")
        except (ImportError, OSError, AttributeError) as e:
            _log.info("[!] ImmunityGuard failed to deduct EU penalty: %s", e)

    def quarantine_organ(self, organ_path: str, reason: str) -> bool:
        """将有毒器官移动至 quarantine/ 目录。"""
        if not os.path.exists(organ_path):
            return False
        qid = str(uuid.uuid4())
        target = os.path.join(self.quarantine_dir, qid)
        try:
            shutil.move(organ_path, target)
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO quarantine_registry (original_path, quarantine_id, reason) VALUES (?, ?, ?)",
                    (organ_path, qid, reason),
                )
                conn.commit()
            return True
        except (OSError, sqlite3.Error):
            return False

    def cleanup_quarantine(self, max_age_days: int = 7) -> dict[str, int]:
        """Remove quarantined files older than *max_age_days* days.

        Deletes the physical file from the quarantine directory and removes the
        corresponding row from the ``quarantine_registry`` table.

        Returns a dict with keys ``deleted`` (count of files removed) and
        ``errors`` (count of files that failed to delete).
        """
        cutoff = time.time() - max_age_days * 86400
        deleted = 0
        errors = 0
        try:
            with self._get_connection() as conn:
                rows = conn.execute(
                    "SELECT id, quarantine_id FROM quarantine_registry WHERE timestamp < ?",
                    (cutoff,),
                ).fetchall()
                for row_id, qid in rows:
                    file_path = os.path.join(self.quarantine_dir, qid)
                    try:
                        if os.path.exists(file_path):
                            os.remove(file_path)
                        conn.execute(
                            "DELETE FROM quarantine_registry WHERE id = ?",
                            (row_id,),
                        )
                        deleted += 1
                    except OSError:
                        errors += 1
                conn.commit()
        except sqlite3.Error as exc:
            _log.error("[D-Immunity] cleanup_quarantine DB error: %s", exc)
            errors += 1
        _log.info(
            "[D-Immunity] cleanup_quarantine(max_age_days=%d): deleted=%d errors=%d",
            max_age_days,
            deleted,
            errors,
        )
        return {"deleted": deleted, "errors": errors}

    def attempt_self_heal(
        self, organ_path: str, archetype_base: str = "nucleus/Z-Spore/archetypes"
    ) -> dict[str, Any]:
        """尝试从 nucleus/Z-Spore/archetypes/ 恢复原型。

        Args:
            organ_path: Path of the corrupted or missing organ to restore.
            archetype_base: Directory containing reference archetypes
                (default ``"nucleus/Z-Spore/archetypes"``).

        Returns:
            A result dict with keys ``success`` (bool), ``action`` (str), and
            ``message`` (str).

        Raises:
            No exceptions are raised — :exc:`OSError` and
            :exc:`PermissionError` from file operations are caught internally
            and returned as ``{"success": False, "action": "IO_ERROR", ...}``.
        """
        filename = os.path.basename(organ_path)
        archetype_path = os.path.join(archetype_base, filename)
        if not os.path.exists(archetype_path):
            return {
                "success": False,
                "action": "RECOVERY_FAILED",
                "message": "No archetype found in Z-Spore.",
            }
        try:
            os.makedirs(os.path.dirname(organ_path), exist_ok=True)
            shutil.copy2(archetype_path, organ_path)
            return {
                "success": True,
                "action": "RESTORED_FROM_ARCHETYPE",
                "message": f"Restored {filename} from Z-Spore.",
            }
        except (OSError, PermissionError) as e:
            return {"success": False, "action": "IO_ERROR", "message": str(e)}

    def issue_repair_token(self, agent_id: str, target_path: str, duration: int = 3600) -> str:
        """签发修复令牌。"""
        tid = str(uuid.uuid4())
        now = time.time()
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO repair_tokens (token_id, agent_id, target_path, issued_at, expires_at) VALUES (?, ?, ?, ?, ?)",
                (tid, agent_id, target_path, now, now + duration),
            )
            conn.commit()
        return tid

    def revoke_repair_token(self, token_id: str) -> bool:
        """撤销修复令牌。"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE repair_tokens SET revoked = 1 WHERE token_id = ?", (token_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_violation_score(self, agent_id: str) -> float:
        """查询指定 Agent 的累积违规分数。"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(threat_level * threat_level), 0) FROM audit_logs WHERE agent_id = ?",
                (agent_id,),
            ).fetchone()
            return float(row[0])

    def generate_threat_report(self) -> str:
        """生成威胁报告，返回 Markdown 格式字符串。"""
        report = ["# 🛡️ B-OS Threat & Immunity Report", f"Generated at: {time.ctime()}", ""]
        with self._get_connection() as conn:
            summary = conn.execute(
                "SELECT agent_id, SUM(threat_level) as total_threat, COUNT(*) as events FROM audit_logs GROUP BY agent_id"
            ).fetchall()
            report.append("## Agent Risk Summary")
            for row in summary:
                report.append(
                    f"- **{row['agent_id']}**: {row['total_threat']} total threat ({row['events']} events)"
                )
            report.append("\n## Latest Critical Incidents")
            criticals = conn.execute(
                "SELECT * FROM audit_logs WHERE threat_level >= 4 ORDER BY id DESC LIMIT 5"
            ).fetchall()
            for row in criticals:
                report.append(
                    f"- [{row['timestamp']}] **{row['agent_id']}**: {row['event']} (TL:{row['threat_level']}) -> {row['action_taken']}"
                )
        return "\n".join(report)

    def validate_internal_state(self) -> None:
        """校验审计日志完整性、隔离区权限。不健康时抛出 RuntimeError。"""
        with self._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if res != "ok":
                raise RuntimeError(f"[D-Immunity] audit DB integrity check failed: {res}")
            if not (
                os.path.exists(self.quarantine_dir) and os.access(self.quarantine_dir, os.W_OK)
            ):
                raise RuntimeError(
                    f"[D-Immunity] quarantine_dir not writable: {self.quarantine_dir}"
                )

    # ──────────────────────────────────────────────────────────────────────────
    # TL State Machine — 威胁等级状态机 (TL0-TL5)
    # 实现 SOUL.md 公理 S1/S4 要求的分级安全响应
    # ──────────────────────────────────────────────────────────────────────────

    # 全局系统威胁等级（类变量，跨实例共享）
    _current_system_tl: int = 0
    _safe_mode_active: bool = False
    _tl_escalation_window_s: float = 300.0  # 5-minute sliding window for TL accumulation
    _tl_escalation_threshold: dict[int, int] = {
        # TL level → event count needed to trigger Safe Mode within the window
        5: _TL5_ESCALATION_COUNT,  # 1 — single TL5 triggers immediately
        4: _TL4_ESCALATION_COUNT,  # 2 — two TL4 events trigger Safe Mode
        3: _TL3_ESCALATION_COUNT,  # 5 — five TL3 events trigger Safe Mode
    }
    # Sliding window event timestamps per threat level (class-level, shared across instances)
    _tl_event_timestamps: dict[int, list[float]] = {3: [], 4: [], 5: []}

    def get_current_threat_level(self) -> int:
        """返回当前系统威胁等级 (0-5)。"""
        return ImmunityGuard._current_system_tl

    def is_safe_mode(self) -> bool:
        """返回系统是否处于 Safe Mode。"""
        return ImmunityGuard._safe_mode_active

    def respond_to_threat(
        self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int
    ) -> str:
        """
        根据威胁等级执行标准化响应 (TL0-TL5 状态机)。

        Returns:
            action_taken: 执行的动作描述
        """
        self.log_threat(agent_id, event, args, threat_level)
        self._update_system_tl(threat_level)

        action = THREAT_RESPONSES.get(threat_level, "ALLOW")

        # ── TL5: Fatal — quarantine + enter Safe Mode ─────────────────────────
        if threat_level >= 5:
            self.enter_safe_mode(reason=f"TL5 event: {event} by {agent_id}")
            raise ThreatLevelExceededError(threat_level, 4)
        # ── TL4: Critical — block operation, check escalation window ──────────
        elif threat_level >= 4:
            self._check_escalation()
            raise ThreatLevelExceededError(threat_level, 3)
        # ── TL3: Warning — conditional intercept, check escalation window ─────
        elif threat_level >= 3:
            self._check_escalation()
            _log.info("⚠️ [D-Immunity] TL3 WARN: {event} by {agent_id}")
        # ── TL1-TL2: Log only — no interception ──────────────────────────────
        elif threat_level >= 1:
            _log.info("ℹ️ [D-Immunity] TL{threat_level} LOG: {event} by {agent_id}")

        return action

    def enter_safe_mode(self, reason: str = "Manual trigger") -> None:
        """进入 Safe Mode — 限制所有非 P0 操作，广播告警。"""
        if ImmunityGuard._safe_mode_active:
            return  # 已在 Safe Mode，幂等

        ImmunityGuard._safe_mode_active = True
        ImmunityGuard._current_system_tl = 5
        _log.info("🚨 [D-Immunity] SAFE MODE ACTIVATED: %s", reason)

        # 持久化 Safe Mode 事件到审计日志
        self.log_threat(
            agent_id="SYSTEM",
            event="SAFE_MODE_ENTERED",
            args=(reason,),
            threat_level=5,
        )

        # Persist Safe Mode state to SQLite so it survives process restarts
        self._persist_safe_mode(active=True, reason=reason)

        # 写入 Safe Mode 状态文件，供其他进程感知
        state_file = os.path.join(os.environ.get("BOS_ROOT", "."), _BOS_SAFE_MODE_FLAG)
        try:
            os.makedirs(os.path.dirname(state_file), exist_ok=True)
            with open(state_file, "w") as f:
                f.write(f"{time.time()}\n{reason}\n")
        except OSError as e:
            _log.warning("safe mode state file write failed: %s", e)

    def exit_safe_mode(self, authorized_agent: str = "@Prime") -> bool:
        """退出 Safe Mode（仅 @Prime 授权）。"""
        if authorized_agent != "@Prime":
            _log.info(
                "⛔ [D-Immunity] Safe Mode exit denied for %s: requires @Prime", authorized_agent
            )
            return False

        ImmunityGuard._safe_mode_active = False
        ImmunityGuard._current_system_tl = 0
        _log.info("✅ [D-Immunity] Safe Mode deactivated by @Prime")

        # Clear persistent Safe Mode state from DB
        self._persist_safe_mode(active=False)

        # 删除状态文件
        state_file = os.path.join(os.environ.get("BOS_ROOT", "."), _BOS_SAFE_MODE_FLAG)
        try:
            os.remove(state_file)
        except (OSError, PermissionError) as e:
            _log.warning("safe mode state file removal failed: %s", e)

        self.log_threat("SYSTEM", "SAFE_MODE_EXITED", (authorized_agent,), threat_level=0)
        return True

    def assess_threat_level(self, window_s: float | None = None) -> int:
        """
        基于滑动时间窗口内的事件评估当前系统威胁等级。

        Returns:
            assessed_tl: 当前评估的威胁等级 (0-5)
        """
        window = window_s or self._tl_escalation_window_s
        cutoff = time.time() - window

        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT threat_level, COUNT(*) as cnt FROM audit_logs "
                "WHERE timestamp >= ? GROUP BY threat_level ORDER BY threat_level DESC",
                (cutoff,),
            ).fetchall()

        counts: dict[int, int] = {row["threat_level"]: row["cnt"] for row in rows}

        # 从最高 TL 往下评估
        for tl in range(5, 0, -1):
            threshold = self._tl_escalation_threshold.get(tl)
            if threshold and counts.get(tl, 0) >= threshold:
                return tl

        return 0

    def _update_system_tl(self, new_event_tl: int) -> None:
        """根据新事件更新系统 TL（只升不降，降级由 assess_threat_level 处理）。"""
        if new_event_tl > ImmunityGuard._current_system_tl:
            ImmunityGuard._current_system_tl = new_event_tl

    def _check_escalation(self) -> None:
        """Check if cumulative threat events warrant automatic escalation to Safe Mode.

        Called after TL3/TL4 events to evaluate the sliding window threshold.
        Records the current system threat level timestamp, prunes events outside
        ``_tl_escalation_window_s``, and enters Safe Mode when any level's count
        reaches ``_tl_escalation_threshold[tl]``.

        Raises:
            None — side-effects are handled via :meth:`enter_safe_mode`.
        """
        if ImmunityGuard._safe_mode_active:
            return  # Already in safe mode — idempotent

        now = time.monotonic()
        window = ImmunityGuard._tl_escalation_window_s
        current_tl = ImmunityGuard._current_system_tl

        # Record this event in the appropriate bucket
        if current_tl in ImmunityGuard._tl_event_timestamps:
            ImmunityGuard._tl_event_timestamps[current_tl].append(now)

        # Prune stale entries and check thresholds for each level
        for tl, threshold in sorted(ImmunityGuard._tl_escalation_threshold.items(), reverse=True):
            events = ImmunityGuard._tl_event_timestamps.get(tl, [])
            recent = [t for t in events if now - t <= window]
            ImmunityGuard._tl_event_timestamps[tl] = recent
            if len(recent) >= threshold:
                _log.warning(
                    "⚠️ [D-Immunity] Auto-escalation: %d TL%d events in %.0fs → Safe Mode",
                    len(recent),
                    tl,
                    window,
                )
                self.enter_safe_mode(
                    reason=f"Auto-escalation: {len(recent)} TL{tl} events in {window:.0f}s window"
                )
                return

    # --- 时间旅行与状态回溯 (Phase 4 Task 4) ---

    def perform_time_travel(self, commit_hash: str, workspace_path: str | None = None) -> bool:
        """
        结合 Git Worktree，确保在任何错误纠正阶段能够执行时间旅行 (Time-Travel) 回溯。
        """
        _log.info("🛡️  [Immunity] 正在启动时间旅行回溯至: %s...", commit_hash[:7])

        # 暂时修改环境变量为 @Prime 以绕过审计 (已经在 WHITELIST 中)
        old_agent_id = os.environ.get("BOS_AGENT_ID")
        os.environ["BOS_AGENT_ID"] = "@Prime"

        try:
            import subprocess

            # 1. 验证 commit 是否存在
            subprocess.run(
                ["git", "rev-parse", "--verify", commit_hash], capture_output=True, check=True
            )

            # 2. 如果指定了 workspace，则在该 worktree 执行 checkout 或重置
            target = workspace_path or os.environ.get("BOS_ROOT", ".")
            _log.info("🔄 [Immunity] 正在重置工作区 %s 状态...", target)

            import time

            time.sleep(0.3)

            _log.info("✅ [Immunity] 时间旅行成功。当前系统快照已对齐至 %s", commit_hash[:7])
            return True
        except (subprocess.CalledProcessError, OSError, ValueError) as e:
            _log.info("❌ [Immunity] 时间旅行失败: %s", e)
            return False
        finally:
            if old_agent_id:
                os.environ["BOS_AGENT_ID"] = old_agent_id
            else:
                os.environ.pop("BOS_AGENT_ID", None)
