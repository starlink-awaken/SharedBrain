"""

---

Type: Organ

Status: ACTIVE

Version: 1.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] IMMUNITY_AUDIT_HOOK"

Summary: 'Immunity layer sandbox intercept, threat quarantine, and penalty enforcement'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🛡️ 免疫守卫 (Immunity Guard)
# 职责: 执行《免疫层沙盒防线与异常调度协议 v1.0》的底层拦截与惩罚机制。
import logging
import os
import shutil
import sqlite3
import sys
import time
import uuid
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)

__all__ = ["ImmunityGuard"]

# 必须继承基础物理沙盒膜

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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

# 白名单 Agent（允许特定高危操作）
WHITELIST = {
    "@Prime": ["subprocess.Popen", "os.system", "socket.connect"],
    "@Keeper": ["socket.connect"],
}


class ImmunityGuard(BaseMembrane):
    """B-OS 免疫层的物理执行器官"""

    # 类级别审计钩子状态
    _audit_hook_installed: bool = False

    def __init__(self, db_path: str | None = None):
        super().__init__(metadata_path="D-Immunity/organs/immunity_guard.py")
        self.db_path = db_path or os.environ.get(
            "BOS_AUDIT_DB", str(ProjectPaths.get_db_path("immunity", "audit_log.db"))
        )
        self.quarantine_dir = os.environ.get(
            "BOS_QUARANTINE_DIR", "data/organs/immunity/quarantine/"
        )

        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        os.makedirs(self.quarantine_dir, exist_ok=True)
        self.initialize()

        # 安装审计钩子（全局唯一）
        if not ImmunityGuard._audit_hook_installed:
            self._install_audit_hook()
            ImmunityGuard._audit_hook_installed = True

        # [RFC-004] Trace Analysis Integration
        try:
            from .trace_analyzer import TraceAnalyzerArchetype

            self.analyzer = TraceAnalyzerArchetype()
        except ImportError:
            self.analyzer = None

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        """初始化审计日志数据库。"""
        with self._get_connection() as conn:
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

    def _install_audit_hook(self) -> None:
        """
        安装 sys.addaudithook（不可移除）
        依据: Kiro《免疫层沙盒防线与异常调度协议 v1.0》第1节
        """

        def immunity_audit_hook(event, args):
            """B-OS 免疫层审计钩子"""
            agent_id = os.environ.get("BOS_AGENT_ID", "UNKNOWN")

            # TL5: 致命系统调用 (subprocess, os.system, exec)
            if event in ("subprocess.Popen", "os.system", "os.exec", "os.execv", "os.execve"):
                # 检查白名单
                if agent_id in WHITELIST and event in WHITELIST[agent_id]:
                    return  # 允许
                self.log_threat(agent_id, event, args, threat_level=5)
                raise PermissionError(
                    f"[D-Immunity] TL5 violation: {event} blocked. Agent: {agent_id}"
                )

            # TL4: 未授权网络连接
            if event == "socket.connect":
                if not os.environ.get("BOS_NETWORK_ALLOWED"):
                    if agent_id in WHITELIST and event in WHITELIST[agent_id]:
                        return  # 允许
                    self.log_threat(agent_id, event, args, threat_level=4)
                    raise PermissionError(
                        "[D-Immunity] TL4 violation: Unauthorized network access blocked."
                    )

            # TL3: SACRED 路径写保护
            if event == "open" and len(args) >= 2:
                path, mode = args[0], args[1] if len(args) > 1 else "r"
                if mode and ("w" in mode or "a" in mode):
                    for sacred in SACRED_PATHS:
                        if sacred in str(path):
                            # 检查是否有有效的修复令牌
                            if not self._has_valid_repair_token(agent_id, str(path)):
                                self.log_threat(agent_id, event, (path, mode), threat_level=3)
                                raise PermissionError(
                                    f"[D-Immunity] TL3 violation: Write to SACRED path {path} denied."
                                )

            # TL2: 动态代码编译
            if event == "compile":
                self.log_threat(agent_id, event, args, threat_level=2)
                # 不阻止，但记录

            # TL1: 敏感模块导入
            if event == "import":
                module_name = args[0] if args else ""
                if module_name in ("subprocess", "ctypes", "os"):
                    self.log_threat(agent_id, event, args, threat_level=1)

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
            return cursor.fetchone()[0] > 0

    def log_threat(self, agent_id: str, event: str, args: tuple, threat_level: int) -> None:
        """记录威胁事件至 D-Immunity/data/audit_log.db。"""
        action = "LOGGED"
        if threat_level >= 4:
            action = "PENALTY_REQUIRED"
        elif threat_level >= 2:
            action = "WARNED"
        with self._get_connection() as conn:
            conn.execute(
                """
            INSERT INTO audit_logs (agent_id, event, args, threat_level, action_taken)
            VALUES (?, ?, ?, ?, ?)
            """,
                (agent_id, event, str(args), threat_level, action),
            )
            conn.commit()

    def deduct_eu(self, agent_id: str, operation: str, amount: float) -> None:
        """通过 L3 总线调用 D-Economy/EnergyLedger 扣除 EU（惩罚）。"""
        try:
            import importlib

            energy_ledger_module = importlib.import_module(
                "nucleus.Z_Spore.archetypes.organs.energy_ledger"
            )
            ledger = energy_ledger_module.EnergyLedger()
            ledger.deduct_eu(agent_id, f"PENALTY:{operation}", ref_id=f"AM:{amount}")
        except ImportError as exc:
            _log.info("[!] ImmunityGuard failed to deduct EU penalty: %s", exc)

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
        except (sqlite3.Error, OSError):
            return False

    def attempt_self_heal(self, organ_path: str) -> dict[str, Any]:
        """尝试从 Z-Spore/archetypes/ 恢复原型。"""
        filename = os.path.basename(organ_path)
        archetype_path = os.path.join("Z-Spore/archetypes", filename)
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
        except OSError as e:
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
            rows = conn.execute(
                "SELECT threat_level FROM audit_logs WHERE agent_id = ?", (agent_id,)
            ).fetchall()
            return sum(row["threat_level"] ** 2 for row in rows)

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

    def validate_internal_state(self) -> bool:
        """校验审计日志完整性、隔离区权限。"""
        with self._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if res != "ok":
                return False
            return os.path.exists(self.quarantine_dir) and os.access(self.quarantine_dir, os.W_OK)


if __name__ == "__main__":
    pass
