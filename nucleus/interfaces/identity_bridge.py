"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Layer: L1
Domain: nucleus.interfaces
Summary: "A1 Agent身份声明桥接 — 将 SharedBrain AgentRole/sovereignty 映射到统一 agent_identity 架构"
Authority: 宪法/constraints.md §A1
---
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


__all__ = [
    "AgentIdentity",
    "SovereigntyLevel",
    "map_role_to_identity",
    "validate_identity",
]


# ---------------------------------------------------------------------------
# A1 统一身份声明类型 (与 agentmesh IdentityManager/arcnode validate-A1 一致)
# ---------------------------------------------------------------------------

SovereigntyLevel = str  # "FULL" | "CONDITIONAL" | "OBSERVE"
SOVEREIGNTY_LEVELS = {"FULL", "CONDITIONAL", "OBSERVE"}


@dataclass
class AgentCapability:
    id: str
    description: str = ""


@dataclass
class AgentIdentity:
    """A1 agent_identity — 与 validate-A1-identity.py schema 一致."""

    id: str  # reverse-DNS: io.github.xiamingxing.my-agent
    name: str
    role: str
    sovereignty_level: SovereigntyLevel = ""
    capabilities: list[AgentCapability] = field(default_factory=list)


# ---------------------------------------------------------------------------
# 桥接函数
# ---------------------------------------------------------------------------


def map_role_to_identity(
    role_id: str,
    persona: str = "",
    capabilities: list[str] | None = None,
    sovereignty_level: str = "CONDITIONAL",
    **kwargs: Any,
) -> AgentIdentity:
    """将 SharedBrain AgentRole 字段映射到 A1 AgentIdentity.

    Args:
        role_id: AgentRole.role_id (kebab-case, e.g. 'engineer').
        persona: AgentRole.persona (one-line description).
        capabilities: AgentRole.capabilities (action identifiers).
        sovereignty_level: sovereignty 级别 (FULL/CONDITIONAL/OBSERVE).
        **kwargs: 任意额外字段 (被忽略或映射到扩展属性).

    Returns:
        符合 A1 schema 的 AgentIdentity.

    Example:
        >>> identity = map_role_to_identity(
        ...     "hermes-orchestrator",
        ...     persona="multi-agent orchestration runtime",
        ...     capabilities=["agent-lifecycle", "task-routing"],
        ...     sovereignty_level="FULL",
        ... )
        >>> identity.id
        'io.github.sharedbrain.hermes-orchestrator'
    """
    sanitized = role_id.replace("_", "-").lower()
    a_id = f"io.github.sharedbrain.{sanitized}"

    caps = []
    if capabilities:
        for c in capabilities:
            caps.append(
                AgentCapability(
                    id=c,
                    description=c.replace("-", " ").replace("_", " "),
                )
            )

    level = sovereignty_level.upper() if sovereignty_level.upper() in SOVEREIGNTY_LEVELS else "CONDITIONAL"

    return AgentIdentity(
        id=a_id,
        name=sanitized.replace("-", " ").title(),
        role=persona or sanitized,
        sovereignty_level=level,
        capabilities=caps,
    )


def validate_identity(identity: AgentIdentity) -> dict:
    """Validate an AgentIdentity against A1 constraints.

    与 arcnode validate-A1-identity.py 校验逻辑一致.

    Returns:
        {"valid": bool, "errors": list[str], "warnings": list[str]}
    """
    errors: list[str] = []
    warnings: list[str] = []

    if not identity.id:
        errors.append("A1.2: identity.id is required")

    if not identity.role:
        errors.append("A1.4: identity.role is required")

    if identity.sovereignty_level not in SOVEREIGNTY_LEVELS:
        errors.append(
            f"A1.5: sovereignty_level '{identity.sovereignty_level}' invalid; "
            f"must be one of {', '.join(sorted(SOVEREIGNTY_LEVELS))}"
        )

    if not identity.capabilities:
        errors.append("A1.6: capabilities list cannot be empty")
    else:
        for i, cap in enumerate(identity.capabilities):
            if not cap.id:
                errors.append(f"A1.6: capabilities[{i}] missing id")
            if not cap.description:
                warnings.append(f"A1.6: capabilities[{i}] missing description")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }


# =========================================================================
# 单元测试
# =========================================================================


def _run_self_test() -> None:
    """Quick self-test — 验证基本转换正确性."""
    identity = map_role_to_identity(
        "hermes-orchestrator",
        persona="multi-agent orchestration runtime",
        capabilities=["agent-lifecycle", "task-routing", "state-persistence"],
        sovereignty_level="FULL",
    )
    assert identity.id == "io.github.sharedbrain.hermes-orchestrator", identity.id
    assert identity.role == "multi-agent orchestration runtime"
    assert len(identity.capabilities) == 3
    assert identity.sovereignty_level == "FULL"
    assert validate_identity(identity)["valid"]

    # 缺失字段
    bad = AgentIdentity(id="", name="", role="", sovereignty_level="ULTIMATE", capabilities=[])
    result = validate_identity(bad)
    assert not result["valid"]
    assert len(result["errors"]) >= 3

    print("✅ identity_bridge self-test PASSED")


if __name__ == "__main__":
    _run_self_test()
