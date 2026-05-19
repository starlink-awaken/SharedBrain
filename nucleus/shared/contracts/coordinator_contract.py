"""
---
Type: Infrastructure
Status: ACTIVE
Layer: L2
Summary: Interface contracts to decouple Microkernel from D-Execution organs.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Coordinator Contract ≡ Module
# 内涵 ≝ {Coordinator, Contract}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CoordinatorContract)}
# 功能 ⊢ {Coordinator_Contract, Init_Coordinator, Validate_Contract}
# =============================================================================


from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class IExecutionCoordinator(Protocol):
    """
    [RFC-032] 协调器契约。
    定义了核心层（如 BaseMembrane）与执行层通信的边界。
    """

    def call(self, uri: str, params: dict[str, Any] | None = None) -> Any: ...


class CoordinatorLocator:
    """
    服务定位器模式：允许在上层（例如 bos_daemon）注入真实的 Coordinator 实例，
    从而避免下层（BaseMembrane）直接 import 上层包。
    """

    _instance: IExecutionCoordinator | None = None

    @classmethod
    def register(cls, coordinator: IExecutionCoordinator) -> None:
        cls._instance = coordinator

    @classmethod
    def get(cls) -> IExecutionCoordinator | None:
        return cls._instance
