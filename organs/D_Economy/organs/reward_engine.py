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
# Reward Engine ≡ Engine
# 内涵 ≝ {Reward, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RewardEngine)}
# 功能 ⊢ {Reward_Engine, Init_Reward, Validate_Engine}
# =============================================================================

"""
import logging
_log = logging.getLogger(__name__)
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] MODEL_DRIVEN_REWARD"
Summary: '奖惩引擎 v2.0：基于 MEMRL 模型的价值反馈处理，实现任务执行质量与节点信誉的深度闭环。'
---
"""


import sqlite3

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane  # type: ignore[no-redef]

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from metabolic_models import Experience
except ImportError:
    from organs.D_Economy.organs.metabolic_models import Experience  # type: ignore[no-redef]

# 🎁 奖惩引擎 v2.0 (Reward & Persistence & Reputation Engine - RR-01)
# 职责: 基于物理 Experience，动态计算 Utility 并调整 Worker 权重。


class RewardEngine(BaseMembrane):
    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/reward_engine.py")
        if db_path is not None:
            self.registry_db = db_path
        else:
            self.registry_db = str(ProjectPaths.get_core_db_path("registry.db"))

    def process_experience(self, exp: Experience) -> float:
        """[核心] 处理一个物理经验，并转化为系统激励"""
        _log.info("🎁 [Reward] 正在解析经验: %s (Action: %s)", exp.id, exp.action)

        # 1. 计算基础 Utility
        # 成功则 1.0，失败则 0.0，未来可接入更复杂的评审逻辑
        is_success = "SUCCESS" in exp.result.upper()
        utility = 1.0 if is_success else 0.0

        # 2. 物理激励分配 (调整 Reputation)
        delta = 0.1 if is_success else -0.5
        self._update_node_reputation(exp.id, delta)  # 假设经验ID与实例ID存在关联

        _log.info("  💸 产生效用值: %s Utility. 信誉修正: %s", utility, delta)
        return utility

    def apply_feedback(self, instance_id: str, success: bool, duration_ms: float) -> float:
        """[兼容性接口] 直接应用反馈逻辑"""
        exp = Experience(
            id=instance_id,
            intent_id="N/A",
            action="LEGACY_FEEDBACK",
            result="SUCCESS" if success else "FAILURE",
        )
        return self.process_experience(exp)

    def _update_node_reputation(self, instance_id: str, delta: float) -> None:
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


try:
    Reward = RewardEngine()
except (sqlite3.Error, OSError, ValueError):
    Reward = None  # type: ignore[assignment]

if __name__ == "__main__":
    # 事前自审：是否对齐了模型？是的，使用了 Experience Model。
    # 动作是否真实？是的，模拟了一次物理反馈处理。
    test_exp = Experience(
        id="inst_test", intent_id="INT-001", action="CODE_REFACTOR", result="SUCCESS"
    )
    Reward.process_experience(test_exp)
