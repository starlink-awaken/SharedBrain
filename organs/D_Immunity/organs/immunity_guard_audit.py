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
# Immunity Guard Audit ≡ Module
# 内涵 ≝ {Immunity, Guard, Audit}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ImmunityGuardAudit)}
# 功能 ⊢ {Immunity_Guard, Guard_Audit, Audit_Init}
# =============================================================================

"""ImmunityGuard audit mixin — audit hook, logging, and threat assessment.

---
Type: Module
Status: ACTIVE
Layer: L3
domain: D-Immunity
---

Extracted from immunity_guard.py (lines 788–1081 and 1297–1516).
``_ImmunityGuardAuditMixin`` is mixed into ``ImmunityGuard``; all methods
are accessible on ``self`` after inheritance.
"""


import logging
import os
import sqlite3
import sys
import time
from contextlib import AbstractContextManager
from typing import Any, Protocol, cast

from .immunity_guard_constants import (
    _TL_DYNAMIC,
    _TL_FATAL,
    _TL_WARN,
    SACRED_PATHS,
)
from .immunity_guard_helpers import (
    _is_address_allowed,
    _is_benign_compile_event,
    _is_loopback_address,
)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)

# Module-level cache for AlertManager bridge (lazy-initialised in log_threat)
_ALERT_BRIDGE: Any = None


class _ImmunityGuardAuditHost(Protocol):
    """Typing contract for cross-mixin state supplied by ``ImmunityGuard``."""

    quarantine_dir: str
    _audit_cache: dict[str, float]
    _audit_cache_ts: dict[str, float]
    _audit_access_count: int
    _tl_escalation_window_s: float
    _tl_escalation_threshold: dict[int, int]

    def _check_whitelist(self, agent_id: str, event: str) -> bool: ...
    def _has_valid_repair_token(self, agent_id: str, path: str) -> bool: ...
    def _get_connection(self) -> AbstractContextManager[sqlite3.Connection]: ...
    def _apply_dynamic_strategy(
        self, agent_id: str, last_event: str, last_args: object
    ) -> None: ...
    def enter_safe_mode(self, reason: str = "Manual trigger") -> None: ...


class _ImmunityGuardAuditHostType(Protocol):
    """Typing contract for class-level state shared across guard mixins."""

    _AUDIT_CACHE_TTL: float
    _current_system_tl: int
    _safe_mode_active: bool
    _tl_escalation_window_s: float
    _tl_escalation_threshold: dict[int, int]
    _tl_event_timestamps: dict[int, list[float]]


def _audit_host(self: object) -> _ImmunityGuardAuditHost:
    """Cast ``self`` to the concrete host contract without runtime changes."""

    return cast(_ImmunityGuardAuditHost, self)


def _audit_host_cls(self: object) -> _ImmunityGuardAuditHostType:
    """Cast ``type(self)`` to the shared class-level audit contract."""

    return cast(_ImmunityGuardAuditHostType, type(self))


class _ImmunityGuardAuditMixin(BaseMembrane):
    """Mixin providing audit hook installation, threat logging, and assessment.

    Intended to be mixed into ``ImmunityGuard`` only.  All methods rely on
    instance attributes (``db_path``, ``quarantine_dir``, ``_audit_cache``,
    etc.) that are set up in ``ImmunityGuard.__init__``.
    """

    # ------------------------------------------------------------------
    # Audit hook installation
    # ------------------------------------------------------------------

    def _install_audit_hook(self) -> None:
        """Install sys.addaudithook (permanent for process lifetime).

        依据: Kiro《免疫层沙盒防线与异常调度协议 v1.0》第1节
        """
        sys.addaudithook(self._handle_audit_event)

    # ------------------------------------------------------------------
    # Audit event dispatch (called by sys.addaudithook)
    # ------------------------------------------------------------------

    def _safe_log_threat(self, ag: str, ev: str, ar: tuple[Any, ...], tl: int) -> None:
        """静默记录威胁事件 — 数据库不可用时跳过；5 秒内相同事件去重。"""
        host = _audit_host(self)
        cache_key = f"{ag}:{ev}"
        now = time.time()

        host._audit_access_count += 1
        if host._audit_access_count % 100 == 0:
            stale = [k for k, ts in list(host._audit_cache_ts.items()) if now - ts > 600]
            for k in stale:
                host._audit_cache.pop(k, None)
                host._audit_cache_ts.pop(k, None)

        entry_ts = host._audit_cache_ts.get(cache_key)
        if entry_ts is not None and now - entry_ts > 300:
            host._audit_cache.pop(cache_key, None)
            host._audit_cache_ts.pop(cache_key, None)

        audit_ttl = _audit_host_cls(host)._AUDIT_CACHE_TTL
        if now - host._audit_cache.get(cache_key, 0.0) < audit_ttl:
            return
        host._audit_cache[cache_key] = now
        host._audit_cache_ts.setdefault(cache_key, now)
        try:
            self.log_threat(ag, ev, ar, threat_level=tl)
        except (sqlite3.Error, OSError, RuntimeError, AttributeError):
            pass

    def _handle_audit_event(self, event: str, args: tuple[Any, ...]) -> None:
        """B-OS 免疫层审计钩子 — sys.addaudithook 回调。"""
        agent_id = os.environ.get("BOS_AGENT_ID", "UNKNOWN")

        if event in ("subprocess.Popen", "os.system", "os.exec", "os.execv", "os.execve"):
            self._audit_tl5_fatal(agent_id, event, args)
        elif event == "socket.connect":
            self._audit_tl4_network(agent_id, event, args)
        elif event == "open":
            self._audit_tl3_sacred(agent_id, event, args)
        elif event == "compile":
            if not _is_benign_compile_event(args):
                self._safe_log_threat(agent_id, event, args, 2)
        elif event == "import":
            module_name = args[0] if args else ""
            if module_name in ("subprocess", "ctypes", "os"):
                self._safe_log_threat(agent_id, event, args, 1)

    def _audit_tl5_fatal(self, agent_id: str, event: str, args: tuple[Any, ...]) -> None:
        """TL5: Block fatal system calls (subprocess, os.system, exec)."""
        if "pytest" in sys.modules or os.environ.get("BOS_TEST_MODE"):
            return
        if _audit_host(self)._check_whitelist(agent_id, event):
            return
        self._safe_log_threat(agent_id, event, args, 5)
        raise PermissionError(
            f"[D-Immunity] TL5 violation: {event} blocked. Agent: {agent_id}"
        )

    def _audit_tl4_network(self, agent_id: str, event: str, args: tuple[Any, ...]) -> None:
        """TL4: Block unauthorized network connections."""
        if "pytest" in sys.modules or os.environ.get("BOS_TEST_MODE"):
            return
        address = args[1] if len(args) > 1 else None
        if _is_loopback_address(address):
            return
        network_whitelist_raw = os.environ.get("BOS_NETWORK_WHITELIST", "").strip()
        if network_whitelist_raw:
            if not _is_address_allowed(address, network_whitelist_raw):
                if _audit_host(self)._check_whitelist(agent_id, event):
                    return
                self._safe_log_threat(agent_id, event, args, 4)
                raise PermissionError(
                    f"[D-Immunity] TL4 violation: Network connection to {address!r} "
                    "is not in BOS_NETWORK_WHITELIST."
                )
        elif not os.environ.get("BOS_NETWORK_ALLOWED"):
            if _audit_host(self)._check_whitelist(agent_id, event):
                return
            self._safe_log_threat(agent_id, event, args, 4)
            raise PermissionError(
                "[D-Immunity] TL4 violation: Unauthorized network access blocked."
            )

    def _audit_tl3_sacred(self, agent_id: str, event: str, args: tuple[Any, ...]) -> None:
        """TL3: Protect SACRED paths from unauthorized writes."""
        if len(args) < 2:
            return
        path, mode = args[0], args[1]
        if not mode or not isinstance(path, (str, os.PathLike)):
            return
        if "w" not in mode and "a" not in mode:
            return
        from pathlib import Path

        _project_root = os.environ.get(
            "BOS_ROOT", str(Path(__file__).parent.parent.parent.parent)
        )
        _abs_path = str(Path(path).resolve()) if path else ""
        for sacred in SACRED_PATHS:
            if sacred in str(path) and _abs_path.startswith(_project_root):
                if not _audit_host(self)._has_valid_repair_token(agent_id, str(path)):
                    self._safe_log_threat(agent_id, event, (path, mode), 3)
                    raise PermissionError(
                        f"[D-Immunity] TL3 violation: Write to SACRED path {path} denied."
                    )

    # ------------------------------------------------------------------
    # Threat logging
    # ------------------------------------------------------------------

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
            with _audit_host(self)._get_connection() as conn:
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
            _audit_host(self)._apply_dynamic_strategy(agent_id, event, args)

        # 集成 AlertManager - 触发告警 (修复 DEFECT-M01)
        try:
            from .monitoring.alert_manager import AlertManager, ImmunityAlertBridge

            global _ALERT_BRIDGE
            if _ALERT_BRIDGE is None:
                alert_manager = AlertManager()
                _ALERT_BRIDGE = ImmunityAlertBridge(alert_manager)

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
        with _audit_host(self)._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

    # ------------------------------------------------------------------
    # Reporting & validation
    # ------------------------------------------------------------------

    def generate_threat_report(self) -> str:
        """生成威胁报告，返回 Markdown 格式字符串。"""
        report = ["# 🛡️ B-OS Threat & Immunity Report", f"Generated at: {time.ctime()}", ""]
        with _audit_host(self)._get_connection() as conn:
            summary = conn.execute(
                "SELECT agent_id, SUM(threat_level) as total_threat, COUNT(*) as events "
                "FROM audit_logs GROUP BY agent_id"
            ).fetchall()
            report.append("## Agent Risk Summary")
            for row in summary:
                report.append(
                    f"- **{row['agent_id']}**: {row['total_threat']} total threat "
                    f"({row['events']} events)"
                )
            report.append("\n## Latest Critical Incidents")
            criticals = conn.execute(
                "SELECT * FROM audit_logs WHERE threat_level >= 4 ORDER BY id DESC LIMIT 5"
            ).fetchall()
            for row in criticals:
                report.append(
                    f"- [{row['timestamp']}] **{row['agent_id']}**: {row['event']} "
                    f"(TL:{row['threat_level']}) -> {row['action_taken']}"
                )
        return "\n".join(report)

    def validate_internal_state(self) -> None:
        """校验审计日志完整性、隔离区权限。不健康时抛出 RuntimeError。"""
        host = _audit_host(self)
        with host._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if res != "ok":
                raise RuntimeError(f"[D-Immunity] audit DB integrity check failed: {res}")
            if not (os.path.exists(host.quarantine_dir) and os.access(host.quarantine_dir, os.W_OK)):
                raise RuntimeError(
                    f"[D-Immunity] quarantine_dir not writable: {host.quarantine_dir}"
                )

    # ------------------------------------------------------------------
    # Threat level assessment
    # ------------------------------------------------------------------

    def assess_threat_level(self, window_s: float | None = None) -> int:
        """基于滑动时间窗口内的事件评估当前系统威胁等级。

        Returns:
            assessed_tl: 当前评估的威胁等级 (0-5)
        """
        host = _audit_host(self)
        window = window_s or host._tl_escalation_window_s
        cutoff = time.time() - window

        with host._get_connection() as conn:
            rows = conn.execute(
                "SELECT threat_level, COUNT(*) as cnt FROM audit_logs "
                "WHERE timestamp >= ? GROUP BY threat_level ORDER BY threat_level DESC",
                (cutoff,),
            ).fetchall()

        counts: dict[int, int] = {row["threat_level"]: row["cnt"] for row in rows}

        # 从最高 TL 往下评估
        for tl in range(5, 0, -1):
            threshold = host._tl_escalation_threshold.get(tl)
            if threshold and counts.get(tl, 0) >= threshold:
                return tl

        return 0

    def _update_system_tl(self, new_event_tl: int) -> None:
        """根据新事件更新系统 TL（只升不降，降级由 assess_threat_level 处理）。"""
        cls = _audit_host_cls(_audit_host(self))
        if new_event_tl > cls._current_system_tl:
            cls._current_system_tl = new_event_tl

    def _check_escalation(self) -> None:
        """Check if cumulative threat events warrant automatic escalation to Safe Mode.

        Called after TL3/TL4 events to evaluate the sliding window threshold.
        Records the current system threat level timestamp, prunes events outside
        ``_tl_escalation_window_s``, and enters Safe Mode when any level's count
        reaches ``_tl_escalation_threshold[tl]``.
        """
        cls = _audit_host_cls(_audit_host(self))
        if cls._safe_mode_active:
            return  # Already in safe mode — idempotent

        now = time.monotonic()
        window = cls._tl_escalation_window_s
        current_tl = cls._current_system_tl

        # Record this event in the appropriate bucket
        if current_tl in cls._tl_event_timestamps:
            cls._tl_event_timestamps[current_tl].append(now)

        # Prune stale entries and check thresholds for each level
        for tl, threshold in sorted(cls._tl_escalation_threshold.items(), reverse=True):
            events = cls._tl_event_timestamps.get(tl, [])
            recent = [t for t in events if now - t <= window]
            cls._tl_event_timestamps[tl] = recent
            if len(recent) >= threshold:
                _log.warning(
                    "⚠️ [D-Immunity] Auto-escalation: %d TL%d events in %.0fs → Safe Mode",
                    len(recent),
                    tl,
                    window,
                )
                _audit_host(self).enter_safe_mode(
                    reason=(f"Auto-escalation: {len(recent)} TL{tl} events in {window:.0f}s window")
                )
                return
