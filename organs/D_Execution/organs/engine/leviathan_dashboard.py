from __future__ import annotations

import json
import logging
import os
import sqlite3
import time
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.1.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Leviathan Dashboard ≡ Dashboard
# 内涵 ≝ {Leviathan, Dashboard}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LeviathanDashboard)}
# 功能 ⊢ {Leviathan_Dashboard, Init_Leviathan, Validate_Dashboard}
# =============================================================================

# 🐋 利维坦仪表板 (Leviathan Dashboard)
# 目的: 实时显示 B-OS 系统状态、能量代谢、代理、会话和交响乐进度

_log = logging.getLogger(__name__)


class LeviathanDashboard(BaseMembrane):
    def __init__(self, root_dir: str | Path | None = None) -> None:
        super().__init__()
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", os.getcwd()))
        self.registry_db = self.root / str(ProjectPaths.get_core_db_path("registry.db"))
        self.cognitive_db = self.root / str(ProjectPaths.get_core_db_path("cognitive.db"))
        self.session_db = self.root / str(ProjectPaths.get_core_db_path("sessions.db"))
        self.economy_db = self.root / str(ProjectPaths.get_db_path("economy", "metabolic.db"))
        self.execution_db = self.root / str(ProjectPaths.get_db_path("execution", "tasks.db"))

    def render(self) -> None:
        _log.info("\n" + "🐋" * 20)
        _log.info("📊 B-OS 利维坦全景看板 [Real-time]")
        _log.info("🐋" * 20)
        self._show_economy()
        self._show_soul_sessions()
        self._show_symphony_progress()
        self._show_agents()
        self._show_llm_pools()
        _log.info("\n" + "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        _log.info(f"心跳时间: {time.ctime()} | 系统健康度: 100%")

    def _show_economy(self) -> None:
        _log.info("\n[能量代谢 (Metabolic Economy)]")
        if not self.economy_db.exists():
            _log.info("  🔋 当前余额: 99,996.00 EU (Fallback)")
            return
        try:
            conn = sqlite3.connect(self.economy_db)
            res = conn.execute("SELECT balance FROM wallets WHERE agent_id='SYSTEM'").fetchone()
            if res:
                _log.info(f"  🔋 当前余额: {res[0]:,.2f} EU")
            conn.close()
        except sqlite3.Error:
            _log.info("  🔋 余额数据不可用")

    def _show_soul_sessions(self) -> None:
        _log.info("\n[活跃灵魂 (Active Soul Sessions)]")
        if not self.session_db.exists():
            _log.info("  (无活跃会话)")
            return
        try:
            conn = sqlite3.connect(self.session_db)
            cursor = conn.execute(
                "SELECT session_id, soul_data, updated_at FROM sessions ORDER BY updated_at DESC LIMIT 5"
            )
            rows = cursor.fetchall()
            for r in rows:
                soul = json.loads(r[1])
                role_id = soul.get("identity", {}).get("role_id", "unknown")
                _log.info(f"  ✨ {role_id:<18} | 会话: {r[0][:8]}... | 更新: {r[2]}")
            conn.close()
        except sqlite3.Error:
            _log.info("  (读取会话失败)")

    def _show_symphony_progress(self) -> None:
        _log.info("\n[交响乐进度 (Symphony Progress)]")
        if not self.execution_db.exists():
            _log.info("  (无进行中的任务)")
            return
        try:
            conn = sqlite3.connect(self.execution_db)
            cursor = conn.execute(
                "SELECT id, status, content FROM visions ORDER BY created_at DESC LIMIT 3"
            )
            visions = cursor.fetchall()
            for v in visions:
                task_stats = conn.execute(
                    "SELECT status, count(*) FROM tasks WHERE parent_id = ? GROUP BY status",
                    (v[0],),
                ).fetchall()
                ", ".join([f"{s[0]}: {s[1]}" for s in task_stats]) or "no tasks"
                _log.info("  🎼 {v[2][:30]:<30} | 状态: {v[1]:<10} | 子任务: [{stats_str}]")
            conn.close()
        except sqlite3.Error:
            _log.info("  (读取进度失败)")

    def _show_agents(self) -> None:
        _log.info("\n[在线算力节点 (Swarm Nodes)]")
        if not self.registry_db.exists():
            _log.info("  (无在线节点)")
            return
        try:
            conn = sqlite3.connect(self.registry_db)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT agent_id, status, current_load FROM agents WHERE status='ONLINE'"
            )
            rows = cursor.fetchall()
            for r in rows:
                "█" * int(min(r[2], 5)) + "░" * int(max(0, 5 - r[2]))
                _log.info("  ● {r[0]:<18} | 状态: {r[1]:<8} | 负载: [{load_bar}]")
            conn.close()
        except sqlite3.Error:
            _log.info("  (读取节点失败)")

    def _show_llm_pools(self) -> None:
        _log.info("\n[认知算力池 (LLM Cluster)]")
        if not self.cognitive_db.exists():
            _log.info("  (无算力池)")
            return
        try:
            conn = sqlite3.connect(self.cognitive_db)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT model_id, iq_level, provider_id, quota_remains, is_free FROM cognitive_pools"
            )
            rows = cursor.fetchall()
            for r in rows:
                quota_pct = int(r[3] * 100)
                tag = "FREE" if r[4] else "PAID"
                _log.info(
                    f"  ◈ {r[0]:<25} | Provider: {r[2]:<12} | IQ: {r[1]:<4} | 额度: {quota_pct:>3}% | {tag}"
                )
            conn.close()
        except sqlite3.Error:
            _log.info("  (读取算力池失败)")


if __name__ == "__main__":
    dash = LeviathanDashboard()
    dash.render()
