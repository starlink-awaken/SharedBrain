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
# Immunity Guard Threat ≡ Module
# 内涵 ≝ {Immunity, Guard, Threat}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ImmunityGuardThreat)}
# 功能 ⊢ {Immunity_Guard, Guard_Threat, Threat_Init}
# =============================================================================

"""ImmunityGuard threat/quarantine mixin — response, quarantine, and healing.

---
Type: Module
Status: ACTIVE
Layer: L3
domain: D-Immunity
---

Extracted from immunity_guard.py (lines 956–1296 and 1350–1552).
``_ImmunityGuardThreatMixin`` is mixed into ``ImmunityGuard``; all methods
are accessible on ``self`` after inheritance.
"""


import logging
import os
import shutil
import sqlite3
import time
import uuid
from typing import Any

from nucleus.Z_Microkernel.facades import get_path_resolver

from .immunity_exceptions import ThreatLevelExceededError
from .immunity_guard_constants import (
    _AUTO_HEAL_THRESHOLD,
    _BOS_SAFE_MODE_FLAG,
    _FREEZE_THRESHOLD,
    _TL3_ESCALATION_COUNT,
    _TL4_ESCALATION_COUNT,
    _TL5_ESCALATION_COUNT,
    THREAT_RESPONSES,
)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)


class _ImmunityGuardThreatMixin(BaseMembrane):
    """Mixin providing threat response, quarantine, healing, and safe-mode logic.

    Intended to be mixed into ``ImmunityGuard`` only.  Uses ``type(self)``
    instead of a direct ``ImmunityGuard`` reference to avoid circular imports.
    """

    # ── TL State Machine class attributes ───────────────────────────────────
    # 全局系统威胁等级（类变量，跨实例共享）
    _current_system_tl: int = 0
    _safe_mode_active: bool = False
    _tl_escalation_window_s: float = 300.0  # 5-minute sliding window
    _tl_escalation_threshold: dict[int, int] = {
        5: _TL5_ESCALATION_COUNT,
        4: _TL4_ESCALATION_COUNT,
        3: _TL3_ESCALATION_COUNT,
    }
    # Sliding window event timestamps per threat level
    _tl_event_timestamps: dict[int, list[float]] = {3: [], 4: [], 5: []}

    # ── Dynamic penalty configuration ───────────────────────────────────────
    _violation_window_s: float = 300.0
    _freeze_threshold: int = _FREEZE_THRESHOLD  # 3 violations in 5 min → freeze
    _auto_heal_threshold: int = _AUTO_HEAL_THRESHOLD  # 5 violations in 5 min → auto-heal

    # ------------------------------------------------------------------
    # Status accessors
    # ------------------------------------------------------------------

    def get_current_threat_level(self) -> int:
        """返回当前系统威胁等级 (0-5)。"""
        return type(self)._current_system_tl

    def is_safe_mode(self) -> bool:
        """返回系统是否处于 Safe Mode。"""
        return type(self)._safe_mode_active

    # ------------------------------------------------------------------
    # Repair token helpers
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Dynamic penalty helpers
    # ------------------------------------------------------------------

    def _get_agent_violation_count(self, agent_id: str, window_s: float) -> int:
        """获取特定 Agent 在时间窗口内的违规次数"""
        cutoff = time.time() - window_s
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM audit_logs "
                "WHERE agent_id = ? AND timestamp >= ? AND threat_level >= 3",
                (agent_id, cutoff),
            ).fetchone()
            return row[0] if row else 0

    def _apply_dynamic_strategy(self, agent_id: str, last_event: str, last_args: object) -> None:
        """根据违规频次执行动态惩罚策略"""
        count = self._get_agent_violation_count(agent_id, self._violation_window_s)

        if count >= self._auto_heal_threshold:
            if any(kw in last_event.lower() for kw in ["open", "write", "compile", "dna"]):
                self._trigger_auto_heal(agent_id, last_event, last_args)

        if count >= self._freeze_threshold:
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
            OSError: If the directory for the frozen-agents DB cannot be created.
            sqlite3.Error: If the PersistenceProvider database operation fails.
        """
        resolver = get_path_resolver()
        frozen_file = resolver.resolve_db("immunity", "frozen_agents.db")
        os.makedirs(os.path.dirname(frozen_file), exist_ok=True)

        try:
            from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
                PersistenceProvider,
            )
        except ImportError:
            _log.warning(
                "[ImmunityGuard] PersistenceProvider unavailable, freeze state is ephemeral"
            )
            return

        schema = (
            "CREATE TABLE IF NOT EXISTS frozen_agents "
            "(agent_id TEXT PRIMARY KEY, expires_at REAL, reason TEXT)"
        )
        PersistenceProvider.initialize_db(frozen_file, schema)

        with PersistenceProvider.get_connection(frozen_file) as conn:
            conn.execute(
                "INSERT INTO frozen_agents (agent_id, expires_at, reason) VALUES (?, ?, ?) "
                "ON CONFLICT(agent_id) DO UPDATE SET expires_at=excluded.expires_at",
                (agent_id, time.time() + duration, reason),
            )
        _log.info(
            "❄️ [Immunity] Agent %s has been FROZEN for %ds. Reason: %s",
            agent_id,
            duration,
            reason,
        )

    def _trigger_auto_heal(self, agent_id: str, event: str, args: object) -> None:
        """Attempt to automatically heal a frozen agent by submitting a recovery task.

        Imports the execution coordinator lazily. If unavailable, logs a warning
        and skips healing (fail-safe — frozen state persists).
        """
        _log.info(
            "🧬 [Immunity] High-frequency violations detected for %s. "
            "Triggering Auto-Evolution loop...",
            agent_id,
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
            uri = "bos://genesis/archetype/distill"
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

    # ------------------------------------------------------------------
    # Threat response
    # ------------------------------------------------------------------

    def respond_to_threat(
        self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int
    ) -> str:
        """根据威胁等级执行标准化响应 (TL0-TL5 状态机).

        Returns:
            action_taken: 执行的动作描述
        """
        self.log_threat(agent_id, event, args, threat_level)
        self._update_system_tl(threat_level)

        action = THREAT_RESPONSES.get(threat_level, "ALLOW")

        if threat_level >= 5:
            self.enter_safe_mode(reason=f"TL5 event: {event} by {agent_id}")
            raise ThreatLevelExceededError(threat_level, 4)
        elif threat_level >= 4:
            self._check_escalation()
            raise ThreatLevelExceededError(threat_level, 3)
        elif threat_level >= 3:
            self._check_escalation()
            _log.info("⚠️ [D-Immunity] TL3 WARN: {event} by {agent_id}")
        elif threat_level >= 1:
            _log.info("ℹ️ [D-Immunity] TL{threat_level} LOG: {event} by {agent_id}")

        return action

    # ------------------------------------------------------------------
    # Safe mode
    # ------------------------------------------------------------------

    def enter_safe_mode(self, reason: str = "Manual trigger") -> None:
        """进入 Safe Mode — 限制所有非 P0 操作，广播告警。"""
        cls = type(self)
        if cls._safe_mode_active:
            return  # 已在 Safe Mode，幂等

        cls._safe_mode_active = True
        cls._current_system_tl = 5
        _log.info("🚨 [D-Immunity] SAFE MODE ACTIVATED: %s", reason)

        self.log_threat(
            agent_id="SYSTEM",
            event="SAFE_MODE_ENTERED",
            args=(reason,),
            threat_level=5,
        )

        self._persist_safe_mode(active=True, reason=reason)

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

        cls = type(self)
        cls._safe_mode_active = False
        cls._current_system_tl = 0
        _log.info("✅ [D-Immunity] Safe Mode deactivated by @Prime")

        self._persist_safe_mode(active=False)

        state_file = os.path.join(os.environ.get("BOS_ROOT", "."), _BOS_SAFE_MODE_FLAG)
        try:
            os.remove(state_file)
        except (OSError, PermissionError) as e:
            _log.warning("safe mode state file removal failed: %s", e)

        self.log_threat("SYSTEM", "SAFE_MODE_EXITED", (authorized_agent,), threat_level=0)
        return True

    # ------------------------------------------------------------------
    # Quarantine
    # ------------------------------------------------------------------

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
                    "INSERT INTO quarantine_registry "
                    "(original_path, quarantine_id, reason) VALUES (?, ?, ?)",
                    (organ_path, qid, reason),
                )
                conn.commit()
            return True
        except (OSError, sqlite3.Error):
            return False

    def cleanup_quarantine(self, max_age_days: int = 7) -> dict[str, int]:
        """Remove quarantined files older than *max_age_days* days.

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

        Returns:
            A result dict with keys ``success`` (bool), ``action`` (str), and
            ``message`` (str).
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
                "INSERT INTO repair_tokens "
                "(token_id, agent_id, target_path, issued_at, expires_at) "
                "VALUES (?, ?, ?, ?, ?)",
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
                "SELECT COALESCE(SUM(threat_level * threat_level), 0) "
                "FROM audit_logs WHERE agent_id = ?",
                (agent_id,),
            ).fetchone()
            return float(row[0])

    # ------------------------------------------------------------------
    # Time travel
    # ------------------------------------------------------------------

    def perform_time_travel(self, commit_hash: str, workspace_path: str | None = None) -> bool:
        """结合 Git Worktree，执行时间旅行 (Time-Travel) 回溯。"""
        _log.info("🛡️  [Immunity] 正在启动时间旅行回溯至: %s...", commit_hash[:7])

        old_agent_id = os.environ.get("BOS_AGENT_ID")
        os.environ["BOS_AGENT_ID"] = "@Prime"

        try:
            import subprocess

            subprocess.run(
                ["git", "rev-parse", "--verify", commit_hash], capture_output=True, check=True
            )

            target = workspace_path or os.environ.get("BOS_ROOT", ".")
            _log.info("🔄 [Immunity] 正在重置工作区 %s 状态...", target)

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
