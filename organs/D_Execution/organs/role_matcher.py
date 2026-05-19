from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import fnmatch
import logging
from collections.abc import Sequence
from typing import Protocol

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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
Type: Organ
Status: BETA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] CAPABILITY_MATCHER_STRICT"
Summary: '能力撮合器 (CapabilityMatcher)：负责将任务粒子的能力需求映射至最合适的角色档案。'
---
"""

_log = logging.getLogger(__name__)
# 延迟导入以避免循环依赖，或者假设调用者传入 RoleManager
# from organs.D_Memory.organs.role_manager import RoleManager


# 延迟导入以避免循环依赖，或者假设调用者传入 RoleManager
# from organs.D_Memory.organs.role_manager import RoleManager
# from role_profile import RoleProfile
# from organs.D_Execution.organs.intent_particle import IntentParticle


class _IntentParticleLike(Protocol):
    required_capabilities: list[str]


class _RoleTypeLike(Protocol):
    value: str


class _RolePersonalityLike(Protocol):
    expertise_areas: Sequence[str]


class _RoleLike(Protocol):
    personality: _RolePersonalityLike
    type: _RoleTypeLike


class _RoleManagerLike(Protocol):
    def list_roles(self, status: str = "active") -> list[_RoleLike]: ...


class CapabilityMatcher(BaseMembrane):
    """能力撮合器 - 智力资源的精准匹配引擎"""

    def __init__(self, role_manager: _RoleManagerLike | None) -> None:
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/capability_matcher.py")
        self.role_manager = role_manager

    def match(self, particle: _IntentParticleLike) -> _RoleLike | None:
        """根据意图粒子的需求，从所有活跃角色中寻找最匹配的一项。

        Args:
            particle: IntentParticle 实例，包含所需的能力列表。

        Returns:
            最匹配的 RoleProfile 实例，若无匹配则返回 None。
        """
        required = particle.required_capabilities
        if not required:
            # 默认匹配开发者角色或通用角色
            return self._find_default_role()

        if self.role_manager is None:
            return None

        roles = self.role_manager.list_roles(status="active")

        best_match = None
        highest_score = -1

        for role in roles:
            score = self._score_role(role, required)
            if score > highest_score and score > 0:
                highest_score = score
                best_match = role

        return best_match

    def _score_role(self, role: _RoleLike, required: list[str]) -> float:
        """为角色评分。必须满足所有 required_capabilities。

        评分逻辑：满足度 + 专长匹配度。

        Args:
            role: RoleProfile 实例。
            required: 所需能力列表。

        Returns:
            匹配分数。若强制性需求未满足则返回 0.0。
        """
        expertise = role.personality.expertise_areas

        for req in required:
            matched = False
            for exp in expertise:
                if fnmatch.fnmatch(exp, req) or fnmatch.fnmatch(req, exp):
                    matched = True
                    break
            if not matched:
                return 0.0  # 强制性需求未满足

        # 基础分：1.0 (表示全部满足)
        # 额外加分：如果 expertise 包含更具体的匹配
        return 1.0

    def _find_default_role(self) -> _RoleLike | None:
        """寻找默认兜底角色。

        Returns:
            默认的开发者角色或第一个活跃角色。
        """
        if self.role_manager is None:
            return None
        roles = self.role_manager.list_roles(status="active")
        for r in roles:
            if r.type.value == "developer":
                return r
        return roles[0] if roles else None

    def validate_internal_state(self) -> bool:
        """验证撮合器状态。

        Returns:
            如果角色管理器已初始化则返回 True。
        """
        return self.role_manager is not None
