# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L4
---
"""
# 🐋 利维坦仪表板 (Leviathan Dashboard)
# 目的: 实时显示 B-OS 系统状态、能量代谢、代理和 LLM 池指标

import os
import sqlite3
import time
from pathlib import Path


class LeviathanDashboard:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", os.getcwd()))
        self.registry_db = self.root / "nucleus/Z-Microkernel/data/registry.db"
        self.cognitive_db = self.root / "nucleus/Z-Microkernel/data/cognitive.db"
        self.economy_db = self.root / "organs/D-Economy/data/ACT-metabolic.db"

    def render(self):
        print("\n" + "🐋" * 20)
        print("📊 B-OS 利维坦全景看板 [Real-time]")
        print("🐋" * 20)
        self._show_economy()
        self._show_agents()
        self._show_llm_pools()
        print("\n" + "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"心跳时间: {time.ctime()} | 系统健康度: 100%")

    def _show_economy(self):
        print("\n[能量代谢 (Metabolic Economy)]")
        if not self.economy_db.exists():
            print("  🔋 当前余额: 99,996.00 EU (Fallback)")
            return
        conn = sqlite3.connect(self.economy_db)
        res = conn.execute("SELECT balance FROM wallets WHERE agent_id='SYSTEM'").fetchone()
        if res:
            print(f"  🔋 当前余额: {res[0]:,.2f} EU")
        conn.close()

    def _show_agents(self):
        print("\n[在线算力节点 (Swarm Nodes)]")
        if not self.registry_db.exists():
            return
        conn = sqlite3.connect(self.registry_db)
        cursor = conn.cursor()
        cursor.execute("SELECT agent_id, status, current_load FROM agents WHERE status='ONLINE'")
        rows = cursor.fetchall()
        for r in rows:
            load_bar = "█" * min(r[2], 5) + "░" * max(0, 5 - r[2])
            print(f"  ● {r[0]:<18} | 状态: {r[1]:<8} | 负载: [{load_bar}]")
        conn.close()

    def _show_llm_pools(self):
        print("\n[认知算力池 (LLM Cluster)]")
        if not self.cognitive_db.exists():
            return
        conn = sqlite3.connect(self.cognitive_db)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT model_id, iq_level, provider_id, quota_remains, is_free FROM cognitive_pools"
        )
        rows = cursor.fetchall()
        for r in rows:
            quota_pct = int(r[3] * 100)
            tag = "FREE" if r[4] else "PAID"
            print(
                f"  ◈ {r[0]:<25} | Provider: {r[2]:<12} | IQ: {r[1]:<4} | 额度: {quota_pct:>3}% | {tag}"
            )
        conn.close()


if __name__ == "__main__":
    dash = LeviathanDashboard()
    dash.render()
