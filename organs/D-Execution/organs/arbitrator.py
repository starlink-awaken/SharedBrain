from __future__ import annotations

import logging
from typing import Any

from nucleus.Z_Microkernel.organs import BaseMembrane
from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Memory.organs.role_manager import RoleManager

"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] CONFLICT_ARBITRATION_SOVEREIGN"
Summary: '冲突仲裁器 (ConflictArbitrator)：负责解决多 Agent 协作中的并发锁定冲突或逻辑分歧。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Arbitrator ≡ Module
# 内涵 ≝ {Arbitrator}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Arbitrator)}
# 功能 ⊢ {Init_Arbitrator, Execute_Arbitrator, Validate_Arbitrator}
# =============================================================================


_log = logging.getLogger(__name__)

class ConflictArbitrator(BaseMembrane):
    """冲突仲裁引擎 - 系统的社会契约与主权决策中心"""

    def __init__(self, role_manager=None):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/arbitrator.py")
        self.role_manager = role_manager
        # Note: no auto-instantiation of RoleManager here since it requires
        # a db_path argument.  Callers that need RoleManager should pass a
        # configured instance explicitly; passing None triggers the
        # DELEGATE_TO_PRIME fallback path inside resolve().

    def resolve(self, uri: str, agent_ids: list[str]) -> tuple[str | None, str]:
        """
        仲裁资源冲突。

        Args:
            uri: 冲突资源的 URI
            agent_ids: 竞争该资源的 Agent ID 列表

        Returns:
            (winner_id, action)
            winner_id: 获胜者 ID (None 表示需要外部干预)
            action: 建议操作 (GRANT, DELEGATE_TO_PRIME, REJECT_ALL)
        """
        _log.info("⚖️ [Arbitrator] 正在仲裁资源冲突: {uri} (Agents: {agent_ids})")

        # 1. 核心保护公理: nucleus/ 资源的修改强制委派给造物主
        if "bos://nucleus/" in uri or "/nucleus/" in uri:
            _log.info("🚨 [Arbitrator] 检测到核心区域修改请求，强制委派至 @Prime")
            return None, "DELEGATE_TO_PRIME"

        if not self.role_manager:
            _log.info("⚠️ [Arbitrator] RoleManager 不可用，默认委派至 @Prime")
            return None, "DELEGATE_TO_PRIME"

        # 2. 获取所有竞争者的权限档案
        competitors = []
        for aid in agent_ids:
            role = self.role_manager.get_role(aid)
            if role:
                competitors.append((aid, role.permissions.access_level))

        if not competitors:
            return None, "REJECT_ALL"

        # 3. 排序竞争者 (按 access_level 降序)
        competitors.sort(key=lambda x: x[1], reverse=True)

        # 4. 判定胜出
        top_winner = competitors[0]

        # 检查是否存在同级竞争 (Tie)
        if len(competitors) > 1 and competitors[1][1] == top_winner[1]:
            _log.info("⚖️ [Arbitrator] 检测到同级别竞争 ({top_winner[1]} 级)，触发主权委派")
            return None, "DELEGATE_TO_PRIME"

        _log.info("✅ [Arbitrator] 仲裁完成: 胜出者 {top_winner[0]} (Level {top_winner[1]})")
        return top_winner[0], "GRANT"

    def create_arbitration_request(self, uri: str, agent_ids: list[str], reason: str) -> Any:
        """
        创建特殊的仲裁请求意图粒子，向上层委派决策。

        Args:
            uri: 冲突资源的 URI
            agent_ids: 相关 Agent ID 列表
            reason: 触发委派的原因

        Returns:
            IntentParticle 实例
        """
        try:
            intent_text = f"Arbitration Request: Resolve conflict for {uri}. Trigger: {reason}"
            particle = IntentParticle(
                intent=intent_text,
                priority=10,
                payload={"target_uri": uri, "competitors": agent_ids, "reason": reason},
            )
            _log.info("🔔 [Arbitrator] 已生成主权委派请求粒子: {particle.id}")
            return particle
        except ImportError:
            _log.info("⚠️ [Arbitrator] IntentParticle 模块不可用，无法生成请求")
            return None

    def validate_internal_state(self) -> bool:
        return True
