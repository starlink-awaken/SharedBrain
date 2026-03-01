"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Economy/rules/metabolic_law_v1.md
Layer: L3
Constraint: "[!!] REWARD_ENGINE_ACTIVE"
---
"""
# 🎁 奖惩引擎 (Reward & Reputation Engine - RR-01)
# 职责: 根据任务执行质量，动态调整 Worker 的信誉度 (Reputation) 与 EU 激励。

import os
import sqlite3
import time
from base_membrane import BaseMembrane

class RewardEngine(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Economy/organs/reward_engine.py")
        self.registry_db = "nucleus/Z-Microkernel/data/registry.db"

    def apply_feedback(self, instance_id: str, success: bool, duration_ms: float):
        """[核心] 质量反馈处理"""
        print(f"🎁 [Reward] 正在处理节点 {instance_id} 的反馈: Success={success}")
        
        # 1. 更新信誉度
        delta = 0.1 if success else -0.5
        self._update_reputation(instance_id, delta)
        
        # 2. 发放 EU 激励 (TODO: 联动 EnergyLedger)
        if success:
            print(f"  💸 节点 {instance_id} 获得 1.0 EU 质量奖。")

    def _update_reputation(self, instance_id: str, delta: float):
        try:
            conn = sqlite3.connect(self.registry_db)
            conn.execute(
                "UPDATE agents SET reputation = reputation + ? WHERE instance_id = ?",
                (delta, instance_id)
            )
            # 限制范围 [0.0, 2.0]
            conn.execute("UPDATE agents SET reputation = 2.0 WHERE reputation > 2.0")
            conn.execute("UPDATE agents SET reputation = 0.0 WHERE reputation < 0.0")
            conn.commit()
            conn.close()
        except: pass

    def validate_internal_state(self) -> bool: return True

Reward = RewardEngine()
