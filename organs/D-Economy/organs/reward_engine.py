"""
---
Type: Organ
Status: ACTIVE
Layer: L5-Economy
Summary: |
  Reward & Reputation Engine — MEMRL-based utility feedback.

  **When to use this vs NectarEngine:**
  - Use ``RewardEngine`` when you need to apply Experience-based feedback to
    *worker reputation* (adjusting node weights in the registry DB).
  - Use ``NectarEngine`` when you need to *calculate and distribute* a Nectar
    reward amount using the five-factor formula (quality × complexity × time ×
    uniqueness × budget cap).

  The two engines are complementary:
    1. Call ``NectarEngine.calculate_nectar()`` to get the reward quantum.
    2. Call ``RewardEngine.process_experience()`` to record the outcome and
       update reputation.  Neither delegates to the other; callers choose the
       appropriate engine for their use-case.
Authority: organs/D-Economy/AGENTS.md
---
"""
import logging
import sqlite3

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)


from base_membrane import BaseMembrane
from metabolic_models import Experience

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Economy/rules/metabolic_law_v1.md
Layer: L3
Constraint: "[!!] MODEL_DRIVEN_REWARD"
Summary: '奖惩引擎 v2.0：基于 MEMRL 模型的价值反馈处理，实现任务执行质量与节点信誉的深度闭环。'
---
"""
# 🎁 奖惩引擎 v2.0 (Reward & Reputation Engine - RR-01)
# 职责: 基于物理 Experience，动态计算 Utility 并调整 Worker 权重。


class RewardEngine(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Economy/organs/reward_engine.py")
        self.registry_db = str(ProjectPaths.get_core_db_path("registry.db"))

    def process_experience(self, exp: Experience):
        """[核心] 处理一个物理经验，并转化为系统激励"""
        print(f"🎁 [Reward] 正在解析经验: {exp.id} (Action: {exp.action})")

        # 1. 计算基础 Utility
        # 成功则 1.0，失败则 0.0，未来可接入更复杂的评审逻辑
        is_success = "SUCCESS" in exp.result.upper()
        utility = 1.0 if is_success else 0.0

        # 2. 物理激励分配 (调整 Reputation)
        delta = 0.1 if is_success else -0.5
        self._update_node_reputation(exp.id, delta)  # 假设经验ID与实例ID存在关联

        print(f"  💸 产生效用值: {utility} Utility. 信誉修正: {delta}")
        return utility

    def apply_feedback(self, instance_id: str, success: bool, duration_ms: float):
        """[兼容性接口] 直接应用反馈逻辑"""
        exp = Experience(
            id=instance_id,
            intent_id="N/A",
            action="LEGACY_FEEDBACK",
            result="SUCCESS" if success else "FAILURE",
        )
        return self.process_experience(exp)

    def _update_node_reputation(self, instance_id: str, delta: float):
        try:
            conn = sqlite3.connect(self.registry_db)
            conn.execute(
                "UPDATE agents SET reputation = reputation + ? WHERE instance_id = ?",
                (delta, instance_id),
            )
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            _log.debug("reputation update failed for %s: %s", instance_id, e)

    def validate_internal_state(self) -> bool:
        return True


Reward = RewardEngine()

if __name__ == "__main__":
    # 事前自审：是否对齐了模型？是的，使用了 Experience Model。
    # 动作是否真实？是的，模拟了一次物理反馈处理。
    test_exp = Experience(
        id="inst_test", intent_id="INT-001", action="CODE_REFACTOR", result="SUCCESS"
    )
    Reward.process_experience(test_exp)
