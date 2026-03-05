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
Authority: D-Immunity/rules/immunity_protocol_v1.md
Layer: L3
Constraint: "[!!] IMMUNITY_AUDIT_HOOK"
---
"""
# 🛡️ 免疫守卫 (Immunity Guard)
# 职责: 执行《免疫层沙盒防线与异常调度协议 v1.0》的底层拦截与惩罚机制。

import os
import shutil
import sqlite3
import sys
import time
import uuid
import threading
from pathlib import Path
from typing import Any, Dict
from collections import deque

# Import Interface
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from nucleus.interfaces import ISecurity

# 必须继承基础物理沙盒膜
try:
    from base_membrane import BaseMembrane
except ImportError:
    sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
    from base_membrane import BaseMembrane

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


class ImmunityGuard(BaseMembrane, ISecurity):
    """B-OS 免疫层的物理执行器官 (性能增强版)"""

    # 类级别审计钩子状态
    _audit_hook_installed: bool = False
    
    # 内存级滑动窗口 (Performance Tuning)
    # 结构: { agent_id: deque([timestamp1, timestamp2, ...]) }
    _violation_windows: Dict[str, deque] = {}
    _window_lock = threading.Lock()

    def __init__(self, db_path: str | None = None):
        super().__init__(metadata_path="D-Immunity/organs/immunity_guard.py")
        self.db_path = db_path or os.environ.get(
            "BOS_AUDIT_DB", "organs/D-Immunity/data/audit_log.db"
        )
        self.quarantine_dir = os.environ.get(
            "BOS_QUARANTINE_DIR", "organs/D-Immunity/data/quarantine/"
        )

        if self.db_path != ":memory:":
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        os.makedirs(self.quarantine_dir, exist_ok=True)
        self.initialize()

        # 安装审计钩子（全局唯一）
        if not ImmunityGuard._audit_hook_installed:
            self._install_audit_hook()
            ImmunityGuard._audit_hook_installed = True

    def check_permission(self, subject: Any, action: str, resource: str) -> bool:
        """
        Implementation of ISecurity.check_permission.
        Checks if the subject (e.g., Role ID or Worker ID) has permission to perform action on resource.
        """
        # 1. System-level sacred paths check
        if action in ["write", "delete", "modify"]:
            for sacred in SACRED_PATHS:
                if sacred in resource:
                    self.log_threat(
                        subject, f"SACRED_VIOLATION:{action}", (resource,), threat_level=5
                    )
                    return False

        # 2. Role-based Access Control (RBAC)
        try:
            import sys
            import os
            _project_root = os.environ.get("BOS_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
            _memory_path = os.path.join(_project_root, "organs", "D-Memory", "organs")
            if _memory_path not in sys.path:
                sys.path.insert(0, _memory_path)
                
            from role_manager import RoleManager
            # Initialize RoleManager with default DB path if not provided
            db_path = os.path.join(_project_root, "organs", "D-Memory", "data", "roles.db")
            role_manager = RoleManager(db_path=db_path)
            
            # Assume subject is a role_id for now
            role_profile = role_manager.get_role(str(subject))
            if role_profile:
                permissions = role_profile.permissions
                
                # Check allowed operations
                if action not in permissions.allowed_operations and "*" not in permissions.allowed_operations:
                    self.log_threat(subject, f"RBAC_VIOLATION:UNAUTHORIZED_ACTION:{action}", (resource,), threat_level=3)
                    return False
                    
                # Check domain access (simple prefix matching for now)
                domain_allowed = False
                for domain in permissions.domain_access:
                    if domain == "*" or resource.startswith(domain):
                        domain_allowed = True
                        break
                
                if not domain_allowed:
                    self.log_threat(subject, f"RBAC_VIOLATION:UNAUTHORIZED_DOMAIN:{resource}", (action,), threat_level=3)
                    return False
                    
        except ImportError as e:
            # If RoleManager is not available, fallback to basic allow but log a warning
            print(f"⚠️ [D-Immunity] RoleManager not available for RBAC check: {e}")
        except Exception as e:
            print(f"⚠️ [D-Immunity] Error during RBAC check: {e}")

        # 3. Basic allow if no RBAC violations
        return True
    def _get_connection(self) -> sqlite3.Connection:
        should_init = not os.path.exists(self.db_path) or os.path.getsize(self.db_path) == 0
        
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = ""  # Restore autocommit
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        
        if should_init:
            self._init_tables(conn)
            
        return conn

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
        with self._get_connection() as conn:
            # Tables are initialized in _get_connection if needed
            pass

    def _install_audit_hook(self) -> None:
        """
        安装 sys.addaudithook（不可移除）
        依据: Kiro《免疫层沙盒防线与异常调度协议 v1.0》第1节
        """

        def immunity_audit_hook(event: str, args: tuple[Any, ...]) -> None:
            """B-OS 免疫层审计钩子"""
            agent_id = os.environ.get("BOS_AGENT_ID", "UNKNOWN")

            # TL5: 致命系统调用 (subprocess, os.system, exec)
            if event in ("subprocess.Popen", "os.system", "os.exec", "os.execv", "os.execve"):
                # 检查白名单
                if agent_id in WHITELIST and event in WHITELIST[agent_id]:
                    return  # 允许
                
                # 先记录并应用策略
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

            # TL3: SACRED 路径写保护 (仅保护项目根目录内的路径)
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
            return bool(cursor.fetchone()[0] > 0)

    def _get_agent_violation_count(self, agent_id: str, window_s: float) -> int:
        """(Performance Optimized) 获取特定 Agent 在时间窗口内的违规次数"""
        now = time.time()
        cutoff = now - window_s
        
        with ImmunityGuard._window_lock:
            if agent_id not in ImmunityGuard._violation_windows:
                return 0
            
            window = ImmunityGuard._violation_windows[agent_id]
            # 清理过期记录
            while window and window[0] < cutoff:
                window.popleft()
            
            return len(window)

    def _apply_dynamic_strategy(self, agent_id: str, last_event: str, last_args: Any):
        """根据违规频次执行动态惩罚策略"""
        count = self._get_agent_violation_count(agent_id, self._violation_window_s)
        
        if count >= self._auto_heal_threshold:
            # 策略 B: 全自动修正 (如果是代码相关错误)
            if any(kw in last_event.lower() for kw in ["open", "write", "compile", "dna"]):
                self._trigger_auto_heal(agent_id, last_event, last_args)
        
        if count >= self._freeze_threshold:
            # 策略 A: 阻断与冻结
            self._freeze_agent(agent_id, reason=f"High violation frequency: {count} events in 5m")

    def _freeze_agent(self, agent_id: str, duration: int = 600, reason: str = ""):
        """冻结 Agent 的执行权限"""
        frozen_file = os.path.abspath(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/frozen_agents.db"))
        # 确保目录存在
        os.makedirs(os.path.dirname(frozen_file), exist_ok=True)
        
        # 使用持久化提供者记录冻结状态
        from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider
        schema = "CREATE TABLE IF NOT EXISTS frozen_agents (agent_id TEXT PRIMARY KEY, expires_at REAL, reason TEXT)"
        PersistenceProvider.initialize_db(frozen_file, schema)
        
        # 冻结状态也使用异步写入
        queue = PersistenceProvider.get_async_queue(frozen_file)
        sql = "INSERT INTO frozen_agents (agent_id, expires_at, reason) VALUES (?, ?, ?) ON CONFLICT(agent_id) DO UPDATE SET expires_at=excluded.expires_at"
        queue.execute_async(sql, (agent_id, time.time() + duration, reason))
        
        print(f"❄️ [Immunity] Agent {agent_id} has been queued for FREEZING. Reason: {reason}")

    def _trigger_auto_heal(self, agent_id: str, event: str, args: Any):
        """触发 D-Genesis 的自愈演化回路"""
        print(f"🧬 [Immunity] High-frequency violations detected for {agent_id}. Triggering Auto-Evolution loop...")
        try:
            # 通过内部总线发起自愈请求 (注意: Coordinator.call 现在是异步的)
            from organs.D_Execution.organs.execution_coordinator import Coordinator
            uri = "bos://genesis/archetype/distill"
            params = {
                "component_name": f"auto_fix_{agent_id}_{int(time.time())}",
                "sample_codes": [str(args)],
                "metadata": {"reason": "Frequent security violation", "event": event}
            }
            # 此处我们在后台触发，不 await
            import asyncio
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(Coordinator.call(uri, params))
                else:
                    asyncio.run(Coordinator.call(uri, params))
            except Exception:
                # 降级处理
                pass
        except Exception as e:
            print(f"⚠️ [Immunity] Failed to trigger auto-heal: {e}")

    def log_threat(
        self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int
    ) -> None:
        """记录威胁事件并触发动态策略检查 (Performance Optimized)"""
        now = time.time()
        
        # 1. 更新内存滑动窗口 (仅针对 TL >= 3 的违规)
        if threat_level >= 3 and agent_id != "SYSTEM":
            with ImmunityGuard._window_lock:
                if agent_id not in ImmunityGuard._violation_windows:
                    ImmunityGuard._violation_windows[agent_id] = deque()
                ImmunityGuard._violation_windows[agent_id].append(now)

        # 2. 异步写入数据库
        action = "LOGGED"
        if threat_level >= 4:
            action = "PENALTY_REQUIRED"
        elif threat_level >= 2:
            action = "WARNED"
            
        from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider
        sql = """
            INSERT INTO audit_logs (agent_id, event, args, threat_level, action_taken, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (agent_id, event, str(args), threat_level, action, now)
        
        queue = PersistenceProvider.get_async_queue(self.db_path)
        queue.execute_async(sql, params)
            
        # 3. 触发动态惩罚逻辑
        if threat_level >= 3 and agent_id != "SYSTEM":
            self._apply_dynamic_strategy(agent_id, event, args)



    def get_audit_log(self, limit: int = 100) -> list[dict]:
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
                print("[!] ImmunityGuard: Could not load energy_ledger spec")
                return
            el_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(el_module)
            ledger = el_module.EnergyLedger()
            ledger.deduct_eu(agent_id, f"PENALTY:{operation}", ref_id=f"AM:{amount}")
        except Exception as e:
            print(f"[!] ImmunityGuard failed to deduct EU penalty: {e}")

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
        except Exception:
            return False

    def attempt_self_heal(
        self, organ_path: str, archetype_base: str = "nucleus/Z-Spore/archetypes"
    ) -> dict[str, Any]:
        """尝试从 nucleus/Z-Spore/archetypes/ 恢复原型。"""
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
        except Exception as e:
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
            return float(sum(row["threat_level"] ** 2 for row in rows))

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
    _tl_escalation_window_s: float = 300.0  # 5 分钟滑动窗口内累积判断
    _tl_escalation_threshold: dict[int, int] = {
        # TL -> 触发 Safe Mode 所需的该等级事件次数
        5: 1,  # 单次 TL5 立即触发
        4: 2,  # 2 次 TL4 触发
        3: 5,  # 5 次 TL3 触发
    }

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

        if threat_level >= 5:
            self._trigger_cognitive_shock(agent_id, event, "FATAL_VIOLATION")
            self.enter_safe_mode(reason=f"TL5 event: {event} by {agent_id}")
            raise PermissionError(
                f"[D-Immunity] TL5 KILL: {event} by {agent_id} — system entered Safe Mode."
            )
        elif threat_level >= 4:
            self._trigger_cognitive_shock(agent_id, event, "HIGH_RISK_BLOCK")
            self._check_escalation()
            raise PermissionError(
                f"[D-Immunity] TL4 BLOCK: {event} by {agent_id} — operation denied."
            )
        elif threat_level >= 3:
            self._check_escalation()
            print(f"⚠️ [D-Immunity] TL3 WARN: {event} by {agent_id}")
        elif threat_level >= 1:
            print(f"ℹ️ [D-Immunity] TL{threat_level} LOG: {event} by {agent_id}")

        return action

    def _trigger_cognitive_shock(self, agent_id: str, event: str, severity: str):
        """触发认知冲击与物理环境回档 (Cognitive Shock & Time-Travel)"""
        task_id = os.environ.get("BOS_CURRENT_TASK_ID")
        if task_id:
            try:
                # 物理回档 Worktree
                from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager
                print(f"⚡ [Immunity] High threat detected. Initiating physical rollback for task {task_id}...")
                ws_manager.rollback_workspace(task_id)
                
                # 注入认知冲击到 Trace 流中
                from nucleus.Z_Microkernel.engine.trace_provider import Tracer
                trace_id = os.environ.get("BOS_TRACE_ID", "UNKNOWN")
                
                shock_message = (
                    f"[COGNITIVE SHOCK] Your last action triggered a {severity} security protocol ({event}). "
                    "Your isolated workspace has been physically rolled back to the last safe state. "
                    "All changes made since the snapshot have been destroyed. "
                    "You MUST discard your previous assumptions and adopt a completely different approach."
                )
                
                Tracer.record_span(
                    trace_id=trace_id,
                    span_id="SHOCK_" + str(int(time.time())),
                    parent_span_id=None,
                    uri="bos://immunity/cognitive_shock",
                    status="error",
                    duration_ms=0,
                    agent_id=agent_id,
                    metadata={"shock_message": shock_message, "event": event}
                )
                print(f"🧠 [Immunity] Injected Cognitive Shock to trace stream.")
            except Exception as e:
                print(f"⚠️ [Immunity] Failed to apply cognitive shock: {e}")

    def enter_safe_mode(self, reason: str = "Manual trigger") -> None:
        """进入 Safe Mode — 限制所有非 P0 操作，广播告警。"""
        if ImmunityGuard._safe_mode_active:
            return  # 已在 Safe Mode，幂等

        ImmunityGuard._safe_mode_active = True
        ImmunityGuard._current_system_tl = 5
        print(f"🚨 [D-Immunity] SAFE MODE ACTIVATED: {reason}")

        # 持久化 Safe Mode 事件到审计日志
        self.log_threat(
            agent_id="SYSTEM",
            event="SAFE_MODE_ENTERED",
            args=(reason,),
            threat_level=5,
        )

        # 写入 Safe Mode 状态文件，供其他进程感知
        state_file = os.path.join(
            os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/safe_mode.flag"
        )
        try:
            os.makedirs(os.path.dirname(state_file), exist_ok=True)
            with open(state_file, "w") as f:
                f.write(f"{time.time()}\n{reason}\n")
        except OSError:
            pass

    def exit_safe_mode(self, authorized_agent: str = "@Prime") -> bool:
        """退出 Safe Mode（仅 @Prime 授权）。"""
        if authorized_agent != "@Prime":
            print(f"⛔ [D-Immunity] Safe Mode exit denied for {authorized_agent}: requires @Prime")
            return False

        ImmunityGuard._safe_mode_active = False
        ImmunityGuard._current_system_tl = 0
        print("✅ [D-Immunity] Safe Mode deactivated by @Prime")

        # 删除状态文件
        state_file = os.path.join(
            os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/safe_mode.flag"
        )
        try:
            os.remove(state_file)
        except OSError:
            pass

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
        """检查是否需要根据累积事件升级到 Safe Mode。"""
        assessed = self.assess_threat_level()
        threshold = self._tl_escalation_threshold.get(assessed)
        if threshold and assessed >= 4:
            self.enter_safe_mode(reason=f"Automatic escalation: assessed TL={assessed}")


if __name__ == "__main__":
    pass
